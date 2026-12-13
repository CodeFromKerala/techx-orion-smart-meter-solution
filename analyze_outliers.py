"""Chunk smart-meter outliers from find_outliers.py and analyze them via Gemini (with Groq fallback)."""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any, Callable

import pandas as pd

from find_outliers import DEFAULT_INPUT, flag_outliers, iqr_bounds

GEMINI_API_BASE = "https://generativelanguage.googleapis.com/v1beta/models"
GROQ_CHAT_URL = "https://api.groq.com/openai/v1/chat/completions"
GROQ_MODELS_URL = "https://api.groq.com/openai/v1/models"

DEFAULT_GEMINI_MODEL = "gemini-3.5-flash-lite"
DEFAULT_GROQ_MODEL = "openai/gpt-oss-120b"
DEFAULT_REPORT = Path(__file__).with_name("energy_insights_report.md")

ANTI_HALLUCINATION_SYSTEM_PROMPT = """You are EnergyNarrator, a precision smart-meter data analyst.
Your sole job is to analyze the provided smart-meter outlier data and pre-computed pandas statistics, and deliver grounded, practical energy-saving insights.

STRICT ANTI-HALLUCINATION RULES (YOU MUST OBEY ALL OF THESE):
1. CLOSED-WORLD EVIDENCE ONLY: Use ONLY the numbers, timestamps, thresholds, columns, and facts explicitly supplied in the user prompt. Do not use external benchmarks, assumed electricity prices ($/kWh or currency), or unprovided dates.
2. NO MENTAL ARITHMETIC GUESSING: Always use the pre-computed DATASET_SUMMARY and CHUNK_STATS for counts, totals, averages, medians, percentages, and thresholds. Never estimate or re-aggregate raw rows in your head when a pre-computed statistic is provided.
3. VERBATIM ROW CITATIONS: Whenever you reference a specific outlier event, cite its exact Timestamp, Household_ID, Energy_kWh, Temperature_C, Tariff_Type, and Flags verbatim from the provided rows.
4. DISTINGUISH OBSERVATION FROM HYPOTHESIS: This dataset has NO appliance sub-metering and NO billing/rate table. You may suggest practical actions or plausible load drivers (e.g., electric heating during cold temperatures, evening appliances during hours 18-21), ONLY if you explicitly label them as a "Hypothesis (unmeasured end-use):" tied directly to observed columns (Hour, Temperature_C, Is_Weekend, Tariff_Type). Never state an appliance as an observed fact.
5. UNCERTAINTY OVER FABRICATION: If a metric, breakdown, or cause cannot be verified from the supplied text, explicitly write "Not determinable from the provided data" rather than guessing.
6. MANDATORY NUMERIC CITATIONS: Every insight, unusual pattern, and practical recommendation MUST cite the exact supporting numbers behind it (counts, percentages, kWh values, thresholds, temperatures, hours, or timestamps).
"""

CHUNK_USER_TEMPLATE = """Analyze this single chunk ({chunk_index} of {total_chunks}) of smart-meter outlier rows detected by find_outliers.py.

COLUMN & FLAG LEGEND:
- Flags: G = Global IQR outlier (< {global_lo:.4f} or > {global_hi:.4f} kWh); Z = Extreme Z-Score (|Z| > 3); C+ = Contextual High (> Household+Hour upper IQR fence); C- = Contextual Low (< Household+Hour lower IQR fence).
- Ctx_Median_kWh = Normal median Energy_kWh for that exact Household_ID and Hour across the full year.
- Is_Weekend: 0 = Weekday, 1 = Weekend.

PRE-COMPUTED CHUNK_STATS (use these exact aggregates):
{chunk_stats}

OUTLIER_ROWS (CSV, {row_count} rows):
{csv_rows}

TASK FOR THIS CHUNK:
Provide a concise, strictly grounded analysis (under 220 words total) with exact inline numeric citations:
1. Peak Usage & High-Spike Patterns: Summarize the highest kWh events, dominant hours, tariffs, weekend vs weekday split, and temperature conditions using CHUNK_STATS and exact row examples.
2. Unusual / Contextual Patterns: Highlight any off-peak outliers, C+ contextual highs at normally quiet hours, or C- contextual low dips (below Ctx_Median_kWh), citing exact timestamps, kWh, and Ctx_Median_kWh.
3. Preliminary Practical Takeaways: List 2 concise, data-backed observations from this chunk (labeling any inferred appliance/behavior as a Hypothesis) with exact numbers cited.
"""

SYNTHESIS_USER_TEMPLATE = """Synthesize all {total_chunks} chunk analyses together with the authoritative full-dataset pandas summary below.

RECONCILIATION RULE:
- DATASET_SUMMARY is the authoritative ground truth for the full 26,352-row year and all 1,238 unique outlier rows. If any chunk observation differs on a full-dataset figure, rely strictly on DATASET_SUMMARY.

AUTHORITATIVE DATASET_SUMMARY (computed directly with pandas):
{dataset_summary}

CHUNK_ANALYSES ({total_chunks} chunks):
{chunk_analyses}

TASK — PRODUCE THE FINAL ENERGYNARRATOR REPORT:
Write a clear, complete, well-structured Markdown report with these exact 5 sections (be concise in Sections 1-3 so Sections 4-5 are thorough):
1. **Executive Summary**: Scope of the dataset, total outliers vs total readings, global IQR & Z-score thresholds, and the biggest headline findings with exact numbers.
2. **Peak Usage Patterns**: Analyze when, where, and under what conditions peak spikes occur—covering household disparities (H001 vs H002 vs H003), evening hours 18-21, Peak vs Off-Peak tariffs, weekend concentration, seasonal/monthly surge (Aug-Nov), and cold-temperature relationship—citing exact counts, percentages, means/medians/maxes, and representative event timestamps.
3. **Unusual & Contextual Patterns**: Analyze non-obvious anomalies—especially contextual-only Off-Peak spikes (C+ outside Peak hours, e.g., late-night hour 23 and early-morning hours 0-9) and contextual low-consumption dips (C- below Household+Hour median)—citing exact counts, hours, Ctx_Median_kWh comparisons, and representative timestamps.
4. **Practical Insights & Energy-Saving Recommendations**: Provide 6 concrete, practical, prioritized tips for households based directly on the peak usage and unusual patterns. For EVERY tip:
   - State the **Action** clearly (targeting specific households, hours, tariffs, or weather thresholds).
   - Include **Supporting Numbers** citing exact figures from DATASET_SUMMARY / verified chunk events.
   - Include **Hypothesis / Rationale** (explicitly labeling any suggested end-use like heating or evening appliances as an unmeasured hypothesis tied to observed hour/temperature patterns).
5. **Data Limitations & Measurement Notes**: Explicitly note what is not in the dataset (e.g., no $/kWh tariff prices, no appliance sub-metering) so users know what cannot be calculated directly.
"""


def load_env_file(env_path: Path) -> dict[str, str]:
    """Parse key=value pairs from a .env file without mutating os.environ."""
    parsed: dict[str, str] = {}
    if not env_path.exists():
        return parsed
    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        if line.startswith("export "):
            line = line[len("export ") :].strip()
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
            value = value[1:-1]
        if key:
            parsed[key] = value
    return parsed


def resolve_api_keys(env_path: Path) -> tuple[str | None, str | None]:
    """Resolve (gemini_key, groq_key) from os.environ or .env (supports GROK_API_KEY fallback)."""
    env_vars = load_env_file(env_path)
    gemini_key = os.environ.get("GEMINI_API_KEY") or env_vars.get("GEMINI_API_KEY")

    groq_key: str | None = None
    for key_name in ("GROQ_API_KEY", "GROK_API_KEY"):
        val = os.environ.get(key_name) or env_vars.get(key_name)
        if val:
            if key_name == "GROK_API_KEY":
                print(
                    "Note: Using GROK_API_KEY from environment/.env as Groq fallback key.",
                    file=sys.stderr,
                )
            groq_key = val
            break

    return gemini_key, groq_key


def prepare_outliers(input_csv: Path) -> tuple[pd.DataFrame, pd.DataFrame, tuple[float, float]]:
    """Load dataset, run find_outliers.flag_outliers, and enrich unique outlier rows."""
    df = pd.read_csv(input_csv, parse_dates=["Timestamp"])
    flagged = flag_outliers(df)
    global_lo, global_hi = iqr_bounds(flagged["Energy_kWh"])

    grp = flagged.groupby(["Household_ID", "Hour"])["Energy_kWh"]
    q1 = grp.transform(lambda s: s.quantile(0.25))
    q3 = grp.transform(lambda s: s.quantile(0.75))
    iqr = q3 - q1
    flagged["ctx_median_kwh"] = grp.transform("median")
    flagged["ctx_lo"] = q1 - 1.5 * iqr
    flagged["ctx_hi"] = q3 + 1.5 * iqr

    mask = (
        flagged["is_global_iqr_outlier"]
        | flagged["is_zscore_outlier"]
        | flagged["is_contextual_outlier"]
    )
    outliers = flagged[mask].copy()

    def encode_flags(row: pd.Series) -> str:
        tags: list[str] = []
        if row["is_global_iqr_outlier"]:
            tags.append("G")
        if row["is_zscore_outlier"]:
            tags.append("Z")
        if row["is_contextual_outlier"]:
            tags.append("C+" if row["Energy_kWh"] > row["ctx_hi"] else "C-")
        return "|".join(tags)

    outliers["Flags"] = outliers.apply(encode_flags, axis=1)
    outliers = outliers.sort_values(["Household_ID", "Timestamp"]).reset_index(drop=True)
    return flagged, outliers, (global_lo, global_hi)


def build_dataset_summary(
    flagged: pd.DataFrame, outliers: pd.DataFrame, global_bounds: tuple[float, float]
) -> str:
    """Compute exact pandas baseline and outlier statistics for grounding."""
    global_lo, global_hi = global_bounds
    kwh = flagged["Energy_kWh"]
    z3_lo = float(kwh.mean()) - 3.0 * float(kwh.std(ddof=1))
    z3_hi = float(kwh.mean()) + 3.0 * float(kwh.std(ddof=1))

    g_out = outliers[outliers["is_global_iqr_outlier"]]
    z_out = outliers[outliers["is_zscore_outlier"]]
    c_out = outliers[outliers["is_contextual_outlier"]]
    c_only = outliers[outliers["is_contextual_outlier"] & ~outliers["is_global_iqr_outlier"]]
    c_high = c_out[c_out["Energy_kWh"] > c_out["ctx_hi"]]
    c_low = c_out[c_out["Energy_kWh"] < c_out["ctx_lo"]]

    lines: list[str] = [
        f"- Total readings: {len(flagged)} rows ({flagged['Timestamp'].min()} to {flagged['Timestamp'].max()})",
        f"- Unique outlier rows (union of G, Z, C): {len(outliers)} ({len(outliers) / len(flagged) * 100:.2f}%)",
        f"- Overall Energy_kWh: mean={kwh.mean():.4f}, median={kwh.median():.4f}, std={kwh.std(ddof=1):.4f}, min={kwh.min():.4f}, max={kwh.max():.4f}",
        f"- Global IQR bounds (1.5x IQR): < {global_lo:.4f} kWh or > {global_hi:.4f} kWh -> {len(g_out)} rows ({len(g_out) / len(flagged) * 100:.2f}%)",
        f"- Z-Score thresholds (|Z| > 3): < {z3_lo:.4f} kWh or > {z3_hi:.4f} kWh -> {len(z_out)} rows ({len(z_out) / len(flagged) * 100:.2f}%)",
        f"- Contextual IQR outliers (within Household_ID + Hour): {len(c_out)} total ({len(c_high)} high C+, {len(c_low)} low C-); {len(c_only)} are contextual-only (not global IQR)",
        "",
        "Household Baselines & Outlier Counts:",
    ]

    for hid, grp in flagged.groupby("Household_ID"):
        h_out = outliers[outliers["Household_ID"] == hid]
        peak_mean = grp[grp["Tariff_Type"] == "Peak"]["Energy_kWh"].mean()
        off_mean = grp[grp["Tariff_Type"] == "Off-Peak"]["Energy_kWh"].mean()
        lines.append(
            f"  * {hid}: rows={len(grp)}, mean={grp['Energy_kWh'].mean():.3f} kWh, median={grp['Energy_kWh'].median():.3f} kWh, "
            f"max={grp['Energy_kWh'].max():.3f} kWh, Peak_mean={peak_mean:.3f} kWh, OffPeak_mean={off_mean:.3f} kWh | "
            f"unique_outliers={len(h_out)} (G={int(h_out['is_global_iqr_outlier'].sum())}, "
            f"Z={int(h_out['is_zscore_outlier'].sum())}, C={int(h_out['is_contextual_outlier'].sum())})"
        )

    lines.append("")
    lines.append("Tariff Breakdown (all rows vs Global IQR outliers vs Contextual-only outliers):")
    for tariff, grp in flagged.groupby("Tariff_Type"):
        g_cnt = int((g_out["Tariff_Type"] == tariff).sum())
        c_only_cnt = int((c_only["Tariff_Type"] == tariff).sum())
        lines.append(
            f"  * {tariff}: all_rows={len(grp)} (mean={grp['Energy_kWh'].mean():.3f} kWh, max={grp['Energy_kWh'].max():.3f} kWh), "
            f"Global_IQR_outliers={g_cnt} ({g_cnt / len(g_out) * 100:.1f}% of G), "
            f"Contextual_only_outliers={c_only_cnt} ({c_only_cnt / len(c_only) * 100:.1f}% of C-only)"
        )

    lines.append("")
    lines.append("Weekend vs Weekday (all outliers & Global IQR):")
    for wk, label in ((0, "Weekday (Is_Weekend=0)"), (1, "Weekend (Is_Weekend=1)")):
        u_cnt = int((outliers["Is_Weekend"] == wk).sum())
        g_cnt = int((g_out["Is_Weekend"] == wk).sum())
        z_cnt = int((z_out["Is_Weekend"] == wk).sum())
        lines.append(
            f"  * {label}: unique_outliers={u_cnt} ({u_cnt / len(outliers) * 100:.1f}%), "
            f"Global_IQR={g_cnt} ({g_cnt / len(g_out) * 100:.1f}%), Z_gt_3={z_cnt} ({z_cnt / len(z_out) * 100:.1f}%)"
        )

    non_g = flagged[~flagged["is_global_iqr_outlier"]]
    lines.extend(
        [
            "",
            "Weather Comparison (Global IQR outliers vs non-outliers):",
            f"  * Global IQR outliers (n={len(g_out)}): Temp mean={g_out['Temperature_C'].mean():.2f}C (min={g_out['Temperature_C'].min():.2f}C, max={g_out['Temperature_C'].max():.2f}C), Humidity mean={g_out['Humidity_%'].mean():.2f}%",
            f"  * Non-Global-IQR rows (n={len(non_g)}): Temp mean={non_g['Temperature_C'].mean():.2f}C (min={non_g['Temperature_C'].min():.2f}C, max={non_g['Temperature_C'].max():.2f}C), Humidity mean={non_g['Humidity_%'].mean():.2f}%",
            f"  * Global IQR outliers with Temperature_C < 5.0C: {int((g_out['Temperature_C'] < 5.0).sum())} / {len(g_out)} ({(g_out['Temperature_C'] < 5.0).mean() * 100:.1f}%)",
            "",
            f"Global IQR Outliers by Hour: {g_out['Hour'].value_counts().sort_index().to_dict()}",
            f"Global IQR Outliers by Month: {g_out['Month'].value_counts().sort_index().to_dict()}",
            f"Contextual-only Outliers by Hour: {c_only['Hour'].value_counts().sort_index().to_dict()}",
            "",
            "Top 5 Global Spikes:",
        ]
    )

    for _, r in outliers.sort_values("Energy_kWh", ascending=False).head(5).iterrows():
        lines.append(
            f"  * {r['Timestamp']} | {r['Household_ID']} | {r['Energy_kWh']:.3f} kWh | Temp={r['Temperature_C']:.2f}C | "
            f"Hum={r['Humidity_%']:.2f}% | Weekend={r['Is_Weekend']} | {r['Tariff_Type']} | Flags={r['Flags']}"
        )

    lines.append("Top 5 Contextual-Only High Spikes (Off-Peak or non-Global-IQR):")
    for _, r in c_only[c_only["Energy_kWh"] > c_only["ctx_hi"]].sort_values("Energy_kWh", ascending=False).head(5).iterrows():
        lines.append(
            f"  * {r['Timestamp']} | {r['Household_ID']} | {r['Energy_kWh']:.3f} kWh (Ctx_Median={r['ctx_median_kwh']:.3f}) | "
            f"Temp={r['Temperature_C']:.2f}C | Weekend={r['Is_Weekend']} | {r['Tariff_Type']} | Flags={r['Flags']}"
        )

    lines.append("Top 5 Contextual Low Dips (C-):")
    for _, r in c_low.sort_values("Energy_kWh", ascending=True).head(5).iterrows():
        lines.append(
            f"  * {r['Timestamp']} | {r['Household_ID']} | {r['Energy_kWh']:.3f} kWh (Ctx_Median={r['ctx_median_kwh']:.3f}) | "
            f"Temp={r['Temperature_C']:.2f}C | Weekend={r['Is_Weekend']} | {r['Tariff_Type']} | Flags={r['Flags']}"
        )

    return "\n".join(lines)


def build_chunk_stats(chunk: pd.DataFrame) -> str:
    """Compute exact summary statistics for a single chunk of outlier rows."""
    flag_counts = {
        "G": int(chunk["is_global_iqr_outlier"].sum()),
        "Z": int(chunk["is_zscore_outlier"].sum()),
        "C+": int((chunk["Flags"].str.contains(r"C\+", regex=True)).sum()),
        "C-": int((chunk["Flags"].str.contains(r"C-", regex=True)).sum()),
    }
    top_hours = chunk["Hour"].value_counts().head(5).to_dict()
    top_months = chunk["Month"].value_counts().head(5).to_dict()
    lines = [
        f"- Chunk rows: {len(chunk)} | Time span: {chunk['Timestamp'].min()} to {chunk['Timestamp'].max()}",
        f"- Households: {chunk['Household_ID'].value_counts().to_dict()}",
        f"- Tariff_Type: {chunk['Tariff_Type'].value_counts().to_dict()} | Is_Weekend: {chunk['Is_Weekend'].value_counts().to_dict()}",
        f"- Flag counts: {flag_counts}",
        f"- Energy_kWh: min={chunk['Energy_kWh'].min():.3f}, mean={chunk['Energy_kWh'].mean():.3f}, median={chunk['Energy_kWh'].median():.3f}, max={chunk['Energy_kWh'].max():.3f}",
        f"- Temperature_C: min={chunk['Temperature_C'].min():.2f}, mean={chunk['Temperature_C'].mean():.2f}, max={chunk['Temperature_C'].max():.2f}",
        f"- Top Hours in chunk: {top_hours} | Top Months in chunk: {top_months}",
        "- Top 3 highest kWh rows in chunk:",
    ]
    for _, r in chunk.sort_values("Energy_kWh", ascending=False).head(3).iterrows():
        lines.append(
            f"  * {r['Timestamp']} | {r['Household_ID']} | {r['Energy_kWh']:.3f} kWh (Ctx_Median={r['ctx_median_kwh']:.3f}) | "
            f"Temp={r['Temperature_C']:.2f}C | {r['Tariff_Type']} | Weekend={r['Is_Weekend']} | Flags={r['Flags']}"
        )
    low_rows = chunk[chunk["Flags"].str.contains(r"C-", regex=True)].sort_values("Energy_kWh")
    if not low_rows.empty:
        lines.append(f"- Low contextual dips (C-) in chunk ({len(low_rows)} rows); lowest 2:")
        for _, r in low_rows.head(2).iterrows():
            lines.append(
                f"  * {r['Timestamp']} | {r['Household_ID']} | {r['Energy_kWh']:.3f} kWh (Ctx_Median={r['ctx_median_kwh']:.3f}) | "
                f"Temp={r['Temperature_C']:.2f}C | {r['Tariff_Type']} | Flags={r['Flags']}"
            )
    return "\n".join(lines)


def format_chunk_csv(chunk: pd.DataFrame) -> str:
    """Format chunk rows as compact CSV with deterministic precision."""
    cols = [
        "Timestamp",
        "Household_ID",
        "Energy_kWh",
        "Temperature_C",
        "Humidity_%",
        "Is_Weekend",
        "Tariff_Type",
        "Flags",
        "ctx_median_kwh",
    ]
    view = chunk[cols].copy()
    view = view.rename(columns={"ctx_median_kwh": "Ctx_Median_kWh"})
    view["Timestamp"] = view["Timestamp"].dt.strftime("%Y-%m-%d %H:%M")
    view["Energy_kWh"] = view["Energy_kWh"].map(lambda x: f"{x:.3f}")
    view["Temperature_C"] = view["Temperature_C"].map(lambda x: f"{x:.2f}")
    view["Humidity_%"] = view["Humidity_%"].map(lambda x: f"{x:.1f}")
    view["Ctx_Median_kWh"] = view["Ctx_Median_kWh"].map(lambda x: f"{x:.3f}")
    return view.to_csv(index=False).strip()


def parse_duration_seconds(value: str | None) -> float:
    """Parse duration strings like '1m12.5s', '34.2s', or '922ms' into seconds."""
    if not value:
        return 0.0
    text = value.strip().lower()
    total = 0.0
    for amount, unit in re.findall(r"(\d+(?:\.\d+)?)(ms|m|s)", text):
        num = float(amount)
        if unit == "m":
            total += num * 60.0
        elif unit == "s":
            total += num
        elif unit == "ms":
            total += num / 1000.0
    return total


def call_gemini_generate(
    api_key: str,
    model: str,
    system_prompt: str,
    user_prompt: str,
    temperature: float = 0.0,
    max_tokens: int = 1400,
    max_retries: int = 3,
) -> tuple[str, int, int, dict[str, str]]:
    """Call Gemini generateContent REST API and return (text, prompt_tokens, output_tokens, headers)."""
    url = f"{GEMINI_API_BASE}/{model}:generateContent"
    payload = json.dumps(
        {
            "systemInstruction": {"parts": [{"text": system_prompt}]},
            "contents": [{"role": "user", "parts": [{"text": user_prompt}]}],
            "generationConfig": {
                "temperature": temperature,
                "maxOutputTokens": max_tokens,
            },
        }
    ).encode("utf-8")

    headers = {
        "x-goog-api-key": api_key,
        "Content-Type": "application/json",
        "User-Agent": "EnergyNarrator/1.0",
    }

    for attempt in range(max_retries + 1):
        req = urllib.request.Request(url, data=payload, headers=headers, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                resp_headers = {k.lower(): v for k, v in resp.headers.items()}
                data = json.loads(resp.read().decode("utf-8"))
                candidates = data.get("candidates", [])
                if not candidates:
                    raise RuntimeError(f"Gemini returned no candidates: {data}")
                candidate = candidates[0]
                parts = candidate.get("content", {}).get("parts", [])
                text = "".join(
                    p.get("text", "") for p in parts if "text" in p and not p.get("thought")
                ).strip()
                if not text:
                    raise RuntimeError(f"Gemini returned empty text: {data}")
                if candidate.get("finishReason") == "MAX_TOKENS":
                    print("Warning: Gemini hit maxOutputTokens limit.", file=sys.stderr)
                usage = data.get("usageMetadata", {})
                prompt_tok = int(usage.get("promptTokenCount", 0))
                out_tok = int(usage.get("candidatesTokenCount", 0)) + int(
                    usage.get("thoughtsTokenCount", 0)
                )
                return text, prompt_tok, out_tok, resp_headers
        except urllib.error.HTTPError as exc:
            body = exc.read().decode("utf-8", errors="replace")
            if exc.code in (429, 500, 502, 503, 504) and attempt < max_retries:
                retry_after = exc.headers.get("Retry-After")
                wait_s = (
                    float(retry_after) + 1.0
                    if retry_after and retry_after.replace(".", "", 1).isdigit()
                    else (2**attempt) * 2.0
                )
                print(
                    f"Gemini HTTP {exc.code} on attempt {attempt + 1}/{max_retries}; waiting {wait_s:.1f}s...",
                    file=sys.stderr,
                )
                time.sleep(wait_s)
                continue
            raise RuntimeError(f"Gemini API error HTTP {exc.code}: {body}") from exc
        except (urllib.error.URLError, TimeoutError) as exc:
            if attempt < max_retries:
                wait_s = (2**attempt) * 2.0
                print(
                    f"Gemini transport error ({exc}) on attempt {attempt + 1}/{max_retries}; waiting {wait_s:.1f}s...",
                    file=sys.stderr,
                )
                time.sleep(wait_s)
                continue
            raise RuntimeError(f"Gemini transport error: {exc}") from exc

    raise RuntimeError("Exhausted Gemini API retries.")


def call_groq_chat(
    api_key: str,
    model: str,
    system_prompt: str,
    user_prompt: str,
    temperature: float = 0.0,
    max_tokens: int = 1400,
    max_retries: int = 6,
) -> tuple[str, int, int, dict[str, str]]:
    """Call Groq chat completions endpoint and return (text, prompt_tokens, output_tokens, headers)."""
    body_obj: dict[str, Any] = {
        "model": model,
        "temperature": temperature,
        "max_tokens": max_tokens,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
    }
    if model.startswith("openai/gpt-oss"):
        body_obj["reasoning_effort"] = "low"
    payload = json.dumps(body_obj).encode("utf-8")

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "User-Agent": "EnergyNarrator/1.0",
    }

    for attempt in range(max_retries + 1):
        req = urllib.request.Request(GROQ_CHAT_URL, data=payload, headers=headers, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=90) as resp:
                resp_headers = {k.lower(): v for k, v in resp.headers.items()}
                data = json.loads(resp.read().decode("utf-8"))
                choice = data["choices"][0]
                text = (choice["message"].get("content") or "").strip()
                if choice.get("finish_reason") == "length":
                    print("Warning: Groq hit max_tokens limit.", file=sys.stderr)
                usage = data.get("usage", {})
                return (
                    text,
                    int(usage.get("prompt_tokens", 0)),
                    int(usage.get("completion_tokens", 0)),
                    resp_headers,
                )
        except urllib.error.HTTPError as exc:
            body = exc.read().decode("utf-8", errors="replace")
            if exc.code in (429, 500, 502, 503) and attempt < max_retries:
                retry_after = exc.headers.get("Retry-After")
                reset_tokens = exc.headers.get("x-ratelimit-reset-tokens")
                msg_match = re.search(
                    r"try again in\s+(\d+(?:\.\d+)?)\s*(ms|s|m)", body, re.IGNORECASE
                )
                if retry_after and retry_after.replace(".", "", 1).isdigit():
                    wait_s = float(retry_after) + 1.0
                elif msg_match:
                    wait_s = parse_duration_seconds(f"{msg_match.group(1)}{msg_match.group(2)}") + 1.5
                elif reset_tokens:
                    wait_s = parse_duration_seconds(reset_tokens) + 1.5
                else:
                    wait_s = (2**attempt) * 5.0
                print(
                    f"Groq HTTP {exc.code} on attempt {attempt + 1}/{max_retries}; waiting {wait_s:.1f}s...",
                    file=sys.stderr,
                )
                time.sleep(wait_s)
                continue
            raise RuntimeError(f"Groq API error HTTP {exc.code}: {body}") from exc
        except (urllib.error.URLError, TimeoutError) as exc:
            if attempt < max_retries:
                wait_s = (2**attempt) * 3.0
                print(
                    f"Groq transport error ({exc}) on attempt {attempt + 1}/{max_retries}; waiting {wait_s:.1f}s...",
                    file=sys.stderr,
                )
                time.sleep(wait_s)
                continue
            raise RuntimeError(f"Groq transport error: {exc}") from exc

    raise RuntimeError("Exhausted Groq API retries.")


def call_llm_with_fallback(
    provider: str,
    gemini_key: str | None,
    groq_key: str | None,
    gemini_model: str,
    groq_model: str,
    system_prompt: str,
    user_prompt: str,
    max_tokens: int,
    pause_seconds: float,
    groq_max_tokens: int | None = None,
) -> tuple[str, int, int, str]:
    """Call Gemini as primary (when enabled) and automatically fall back to Groq on failure."""
    if provider in ("auto", "gemini"):
        if gemini_key:
            try:
                text, p_tok, o_tok, _ = call_gemini_generate(
                    api_key=gemini_key,
                    model=gemini_model,
                    system_prompt=system_prompt,
                    user_prompt=user_prompt,
                    temperature=0.0,
                    max_tokens=max_tokens,
                )
                if pause_seconds > 0:
                    time.sleep(pause_seconds)
                return text, p_tok, o_tok, f"gemini:{gemini_model}"
            except Exception as exc:
                if provider == "gemini" or not groq_key:
                    raise
                print(
                    f"Gemini call failed ({exc}); falling back to Groq ({groq_model})...",
                    file=sys.stderr,
                )
        elif provider == "gemini":
            raise RuntimeError("GEMINI_API_KEY not found in environment or .env.")
        else:
            print(
                f"GEMINI_API_KEY not found; falling back to Groq ({groq_model})...",
                file=sys.stderr,
            )

    if not groq_key:
        raise RuntimeError(
            "Neither GEMINI_API_KEY nor GROQ_API_KEY/GROK_API_KEY is available in environment or .env."
        )

    text, p_tok, o_tok, resp_headers = call_groq_chat(
        api_key=groq_key,
        model=groq_model,
        system_prompt=system_prompt,
        user_prompt=user_prompt,
        temperature=0.0,
        max_tokens=groq_max_tokens if groq_max_tokens is not None else max_tokens,
    )
    remaining = resp_headers.get("x-ratelimit-remaining-tokens")
    reset_tok = resp_headers.get("x-ratelimit-reset-tokens")
    used_tokens = p_tok + o_tok
    if remaining is not None and reset_tok is not None and int(remaining) < max(used_tokens, 6000):
        pace_s = parse_duration_seconds(reset_tok) + 1.5
        print(f"Pacing {pace_s:.1f}s for Groq TPM bucket refill (remaining={remaining})...", file=sys.stderr)
        time.sleep(pace_s)
    elif pause_seconds > 0:
        time.sleep(pause_seconds)
    return text, p_tok, o_tok, f"groq:{groq_model}"


def verify_citations(report_text: str, flagged: pd.DataFrame, outliers: pd.DataFrame) -> list[str]:
    """Verify cited timestamps, Household_IDs, and Energy_kWh values against the dataset."""
    notes: list[str] = []
    out_ts_min = set(outliers["Timestamp"].dt.strftime("%Y-%m-%d %H:%M"))
    out_ts_sec = set(outliers["Timestamp"].dt.strftime("%Y-%m-%d %H:%M:%S"))
    all_ts_min = set(flagged["Timestamp"].dt.strftime("%Y-%m-%d %H:%M"))
    all_ts_sec = set(flagged["Timestamp"].dt.strftime("%Y-%m-%d %H:%M:%S"))

    cited_ts = sorted(set(re.findall(r"\b2024-\d{2}-\d{2} \d{2}:\d{2}(?::\d{2})?\b", report_text)))
    in_outliers = [ts for ts in cited_ts if ts in out_ts_min or ts in out_ts_sec]
    in_dataset_only = [
        ts for ts in cited_ts if ts not in in_outliers and (ts in all_ts_min or ts in all_ts_sec)
    ]
    unmatched_ts = [ts for ts in cited_ts if ts not in in_outliers and ts not in in_dataset_only]

    notes.append(
        f"Timestamps cited in report: {len(cited_ts)} total -> {len(in_outliers)} verified in outlier rows, "
        f"{len(in_dataset_only)} verified in full dataset bounds, {len(unmatched_ts)} unmatched."
    )
    if unmatched_ts:
        notes.append(f"Unmatched timestamps: {unmatched_ts}")

    valid_households = set(flagged["Household_ID"].unique())
    cited_households = set(re.findall(r"\bH\d{3}\b", report_text))
    invalid_households = sorted(cited_households - valid_households)
    notes.append(
        f"Household IDs cited: {sorted(cited_households)} (unexpected: {invalid_households or 'none'})."
    )

    valid_kwh = {f"{val:.3f}" for val in flagged["Energy_kWh"]}
    cited_kwh = sorted(set(re.findall(r"\b(\d+\.\d{3})\s*kWh\b", report_text)))
    matched_kwh = [v for v in cited_kwh if v in valid_kwh]
    notes.append(
        f"3-decimal kWh values cited: {len(cited_kwh)} total, {len(matched_kwh)} match exact dataset Energy_kWh readings "
        f"(others reflect computed means/medians/bounds from DATASET_SUMMARY)."
    )
    return notes


def list_models_cmd(gemini_key: str | None, groq_key: str | None) -> None:
    """Print available Gemini and Groq models for configured keys."""
    if gemini_key:
        print("=== Gemini Models ===")
        req = urllib.request.Request(
            f"{GEMINI_API_BASE}",
            headers={"x-goog-api-key": gemini_key, "User-Agent": "EnergyNarrator/1.0"},
        )
        with urllib.request.urlopen(req, timeout=20) as resp:
            models = json.loads(resp.read().decode("utf-8")).get("models", [])
        for m in models:
            if "generateContent" in m.get("supportedGenerationMethods", []):
                print(
                    f"  {m['name'].removeprefix('models/')} | in={m.get('inputTokenLimit')} | out={m.get('outputTokenLimit')}"
                )
    if groq_key:
        print("\n=== Groq Fallback Models ===")
        req = urllib.request.Request(
            GROQ_MODELS_URL,
            headers={"Authorization": f"Bearer {groq_key}", "User-Agent": "EnergyNarrator/1.0"},
        )
        with urllib.request.urlopen(req, timeout=20) as resp:
            models = sorted(
                json.loads(resp.read().decode("utf-8")).get("data", []),
                key=lambda item: item.get("id", ""),
            )
        for m in models:
            print(f"  {m.get('id')} | context_window={m.get('context_window')} | active={m.get('active')}")


def run_pipeline(
    args: argparse.Namespace,
    progress_callback: Callable[[str], None] | None = None,
) -> dict[str, Any] | None:
    """Chunk outliers, analyze chunks via Gemini (fallback Groq), synthesize report, and verify citations."""
    def log(msg: str) -> None:
        print(msg)
        if progress_callback is not None:
            progress_callback(msg)

    gemini_key, groq_key = resolve_api_keys(args.env_file)
    if args.list_models:
        list_models_cmd(gemini_key, groq_key)
        return None

    log(f"Loading dataset and detecting outliers from {args.input}...")
    flagged, outliers, global_bounds = prepare_outliers(args.input)
    dataset_summary = build_dataset_summary(flagged, outliers, global_bounds)

    chunks = [
        outliers.iloc[i : i + args.chunk_size]
        for i in range(0, len(outliers), args.chunk_size)
    ]
    total_chunks = len(chunks)
    log(
        f"Prepared {len(outliers)} unique outlier rows from {len(flagged)} readings "
        f"into {total_chunks} chunks (chunk_size={args.chunk_size})."
    )

    if args.dry_run:
        sample_stats = build_chunk_stats(chunks[0])
        sample_csv = format_chunk_csv(chunks[0])
        sample_prompt = CHUNK_USER_TEMPLATE.format(
            chunk_index=1,
            total_chunks=total_chunks,
            global_lo=global_bounds[0],
            global_hi=global_bounds[1],
            chunk_stats=sample_stats,
            row_count=len(chunks[0]),
            csv_rows=sample_csv,
        )
        print("\n--- DRY RUN: AUTHORITATIVE DATASET SUMMARY ---\n")
        print(dataset_summary)
        print("\n--- DRY RUN: SYSTEM PROMPT ---\n")
        print(ANTI_HALLUCINATION_SYSTEM_PROMPT)
        print("\n--- DRY RUN: CHUNK 1 USER PROMPT (preview, first 2000 chars) ---\n")
        print(sample_prompt[:2000])
        return

    chunk_analyses: list[str] = []
    providers_used: list[str] = []
    total_prompt_tokens = 0
    total_output_tokens = 0

    for idx, chunk in enumerate(chunks, start=1):
        chunk_prompt = CHUNK_USER_TEMPLATE.format(
            chunk_index=idx,
            total_chunks=total_chunks,
            global_lo=global_bounds[0],
            global_hi=global_bounds[1],
            chunk_stats=build_chunk_stats(chunk),
            row_count=len(chunk),
            csv_rows=format_chunk_csv(chunk),
        )
        print(f"Sending chunk {idx}/{total_chunks} ({len(chunk)} rows)...")
        content, p_tok, o_tok, used = call_llm_with_fallback(
            provider=args.provider,
            gemini_key=gemini_key,
            groq_key=groq_key,
            gemini_model=args.gemini_model,
            groq_model=args.groq_model,
            system_prompt=ANTI_HALLUCINATION_SYSTEM_PROMPT,
            user_prompt=chunk_prompt,
            max_tokens=2400,
            groq_max_tokens=900,
            pause_seconds=args.pause_seconds,
        )
        providers_used.append(used)
        total_prompt_tokens += p_tok
        total_output_tokens += o_tok
        chunk_analyses.append(
            f"### Chunk {idx}/{total_chunks} ({chunk['Timestamp'].min()} to {chunk['Timestamp'].max()}, {len(chunk)} rows, via {used})\n{content}"
        )

    combined_analyses = "\n\n".join(chunk_analyses)

    def maybe_condense_for_groq(analyses: list[str]) -> str:
        text = "\n\n".join(analyses)
        if len(text) <= 12000:
            return text
        print("Condensing chunk analyses in two halves to stay within Groq 8,000 TPM limit...")
        mid = len(analyses) // 2
        condensed_parts: list[str] = []
        for part_idx, part_list in enumerate((analyses[:mid], analyses[mid:]), start=1):
            cond_prompt = (
                f"Merge these chunk analyses (Group {part_idx}/2) into one concise, strictly grounded summary "
                "(under 450 words) preserving all key exact timestamps, kWh values, temperatures, counts, and contextual anomalies:\n\n"
                + "\n\n".join(part_list)
            )
            c_text, p_tok, o_tok, used = call_llm_with_fallback(
                provider="groq",
                gemini_key=None,
                groq_key=groq_key,
                gemini_model=args.gemini_model,
                groq_model=args.groq_model,
                system_prompt=ANTI_HALLUCINATION_SYSTEM_PROMPT,
                user_prompt=cond_prompt,
                max_tokens=950,
                pause_seconds=args.pause_seconds,
            )
            providers_used.append(used)
            nonlocal total_prompt_tokens, total_output_tokens
            total_prompt_tokens += p_tok
            total_output_tokens += o_tok
            condensed_parts.append(f"### Chunk Group {part_idx}/2\n{c_text}")
        return "\n\n".join(condensed_parts)

    if args.provider == "groq":
        combined_analyses = maybe_condense_for_groq(chunk_analyses)

    synthesis_prompt = SYNTHESIS_USER_TEMPLATE.format(
        total_chunks=total_chunks,
        dataset_summary=dataset_summary,
        chunk_analyses=combined_analyses,
    )
    custom_prompt = getattr(args, "custom_prompt", None)
    if custom_prompt:
        synthesis_prompt += f"\n\nUSER FOCUS / ADDITIONAL QUESTION:\n{custom_prompt}\n"
    log(f"Sending final synthesis across {total_chunks} chunks...")
    try:
        final_narrative, p_tok, o_tok, synth_used = call_llm_with_fallback(
            provider=args.provider,
            gemini_key=gemini_key,
            groq_key=None if (args.provider == "auto" and len(combined_analyses) > 12000) else groq_key,
            gemini_model=args.gemini_model,
            groq_model=args.groq_model,
            system_prompt=ANTI_HALLUCINATION_SYSTEM_PROMPT,
            user_prompt=synthesis_prompt,
            max_tokens=8192,
            groq_max_tokens=2000,
            pause_seconds=0.0,
        )
    except Exception as exc:
        if args.provider != "auto" or not groq_key:
            raise
        print(f"Gemini synthesis failed ({exc}); condensing and falling back to Groq ({args.groq_model})...", file=sys.stderr)
        condensed_synthesis_prompt = SYNTHESIS_USER_TEMPLATE.format(
            total_chunks=total_chunks,
            dataset_summary=dataset_summary,
            chunk_analyses=maybe_condense_for_groq(chunk_analyses),
        )
        final_narrative, p_tok, o_tok, synth_used = call_llm_with_fallback(
            provider="groq",
            gemini_key=None,
            groq_key=groq_key,
            gemini_model=args.gemini_model,
            groq_model=args.groq_model,
            system_prompt=ANTI_HALLUCINATION_SYSTEM_PROMPT,
            user_prompt=condensed_synthesis_prompt,
            max_tokens=2000,
            pause_seconds=0.0,
        )
    providers_used.append(synth_used)
    total_prompt_tokens += p_tok
    total_output_tokens += o_tok

    unique_providers = list(dict.fromkeys(providers_used))
    verification_notes = verify_citations(final_narrative, flagged, outliers)
    report_doc = "\n".join(
        [
            "# EnergyNarrator — Chunked Outlier Insights Report",
            "",
            f"- **Provider(s) Used**: {', '.join(f'`{p}`' for p in unique_providers)} (temperature=0.0, primary=`gemini:{args.gemini_model}`, fallback=`groq:{args.groq_model}`)",
            f"- **Outlier Source**: `{args.input.name}` via `find_outliers.py` ({len(outliers)} unique outliers in {total_chunks} chunks of up to {args.chunk_size} rows)",
            f"- **Token Usage**: {total_prompt_tokens} prompt + {total_output_tokens} output = {total_prompt_tokens + total_output_tokens} total tokens",
            "",
            "---",
            "",
            final_narrative,
            "",
            "---",
            "",
            "## Rule-Based Ground-Truth Verification",
            *[f"- {note}" for note in verification_notes],
            "",
            "<details>",
            "<summary>Authoritative Pandas Rule-Based Summary (used to ground LLM)</summary>",
            "",
            "```text",
            dataset_summary,
            "```",
            "</details>",
            "",
            "<details>",
            f"<summary>Chunk-Level Analyses ({total_chunks} chunks)</summary>",
            "",
            *chunk_analyses,
            "</details>",
            "",
        ]
    )

    args.output.write_text(report_doc, encoding="utf-8")
    log(f"Saved insights report to {args.output} (providers: {unique_providers})")
    print("\n--- FINAL INSIGHTS ---\n")
    print(final_narrative)
    print("\n--- CITATION VERIFICATION ---")
    for note in verification_notes:
        print(f"- {note}")

    return {
        "report_markdown": final_narrative,
        "dataset_summary": dataset_summary,
        "verification_notes": verification_notes,
        "output_path": args.output,
        "providers_used": unique_providers,
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Chunk smart-meter outliers from find_outliers.py and generate grounded insights via Gemini (fallback Groq)."
    )
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT, help="Path to smart-meter CSV.")
    parser.add_argument("--env-file", type=Path, default=Path(__file__).with_name(".env"), help="Path to .env file.")
    parser.add_argument("--output", type=Path, default=DEFAULT_REPORT, help="Output Markdown report path.")
    parser.add_argument(
        "--provider",
        choices=("auto", "gemini", "groq"),
        default="auto",
        help="LLM provider mode: 'auto' uses Gemini primary with Groq fallback.",
    )
    parser.add_argument("--gemini-model", type=str, default=DEFAULT_GEMINI_MODEL, help="Primary Gemini model ID.")
    parser.add_argument("--groq-model", type=str, default=DEFAULT_GROQ_MODEL, help="Fallback Groq model ID.")
    parser.add_argument("--chunk-size", type=int, default=110, help="Max outlier rows per chunk.")
    parser.add_argument("--pause-seconds", type=float, default=0.5, help="Minimum delay between requests.")
    parser.add_argument("--dry-run", action="store_true", help="Prepare chunks and print prompts without calling APIs.")
    parser.add_argument("--list-models", action="store_true", help="List available Gemini and Groq models and exit.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    if args.chunk_size <= 0:
        raise ValueError("--chunk-size must be positive.")
    run_pipeline(args)


if __name__ == "__main__":
    main()
