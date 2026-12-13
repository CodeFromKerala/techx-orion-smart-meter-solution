# Orion Smart Meter Solutions

Orion is a smart-meter analytics prototype that combines **pandas-based outlier detection**, **household and hour-specific baselines**, and **LLM-generated explanations** to turn hourly smart-meter readings into practical energy-saving insights.

The project uses a synthetic, year-long dataset for three households and provides both a command-line analysis pipeline and a PyQt6 desktop interface prototype.

## What Has Been Built

### 1. Smart-meter dataset

`synthetic_smart_energy_dataset.csv` contains one year of hourly readings:

- **26,352 readings**: 8,784 readings for each household
- **Period**: January 1, 2024 through December 31, 2024
- **Households**: `H001`, `H002`, and `H003`
- **Energy**: `Energy_kWh`
- **Context**: temperature, humidity, hour, day of week, weekend flag, month, and tariff type
- **Tariffs**: 20,862 Off-Peak readings and 5,490 Peak readings

### 2. Outlier detection pipeline

`find_outliers.py` loads the CSV and identifies three kinds of anomalies:

- **Global IQR outliers** — readings below or above Tukey IQR fences calculated across the complete dataset
- **Extreme Z-score outliers** — readings with an absolute Z-score greater than 3
- **Contextual outliers** — readings outside the IQR fence for the matching `Household_ID` and `Hour` combination

It also adds an energy median and local IQR bounds for each household/hour context. The script can print breakdowns in the terminal or export every flagged row to a CSV file.

### 3. Grounded LLM insight generation

`analyze_outliers.py` prepares the detected outliers for a two-stage analysis:

1. Outlier rows are divided into chunks and summarized with exact pandas statistics.
2. Gemini or Groq narrates the patterns and synthesizes a complete Markdown report.

The analysis is explicitly grounded by:

- Pre-computed dataset and chunk statistics
- Exact timestamps and meter readings
- Household/hour median baselines
- Global IQR, Z-score, and contextual flags
- Anti-hallucination instructions
- Automatic verification of timestamps and kWh values against the source dataset

Gemini is the primary provider, with Groq as the fallback. API keys can be supplied through environment variables or a local `.env` file.

### 4. Generated insights report

`energy_insights_report.md` contains a generated analysis of 1,238 unique outlier readings, including:

- Executive summary
- Peak usage patterns
- Contextual anomalies
- Practical energy-saving actions
- Data limitations
- Rule-based citation verification
- Authoritative pandas statistics
- Chunk-level LLM analyses

### 5. PyQt6 desktop interface

`src/main.py` and `src/window.py` implement a bilingual desktop application connected to `find_outliers.py` and `analyze_outliers.py`, featuring:

- English and Malayalam interface labels and report translation (via `googletrans`)
- A dynamic multi-line prompt/search bar
- CSV file selection and in-app pipeline execution
- Global, `H001`, `H002`, and `H003` household scope filtering
- Two resizable/dockable panels: **Actionable Insights** (Top 3 Actionable Points card + expandable full report) and **Rule-Based Summary & Logs**
- Dark desktop styling and status feedback for prompts, file selection, and active scope

## Main Findings

The existing rule-based analysis found:

- **1,238 unique outlier readings**: 4.70% of the 26,352 readings
- **1,083 Global IQR outliers**: 4.11% of all readings
- **280 extreme Z-score outliers**: 1.06% of all readings
- **193 contextual IQR outliers**: 169 high and 24 low readings
- A global IQR upper threshold of **3.1645 kWh**
- An absolute Z-score threshold corresponding to **3.6860 kWh**
- **H003** as the highest-use and most anomalous household, with 670 unique outlier readings and a maximum of 4.728 kWh
- Strong concentration between **18:00 and 21:00**, especially in Peak tariff periods
- **62.6%** of unique outliers occurring on weekends
- **149 of 155 contextual-only outliers** occurring during Off-Peak tariffs
- Global IQR outlier readings averaging 8.83°C, compared with 15.26°C for non-outlier readings
- Late-night, early-morning, and unusual daytime spikes that are not extreme globally but are unusual for a household at that hour

A representative spike occurred at `2024-10-05 19:00:00`, when `H003` consumed **4.728 kWh** at **3.80°C** during a weekend Peak period.

## Intended RAG and Monitoring Design

The next stage is to add retrieval-augmented generation to connect global trends with local household behavior:

1. **Household baselines** will detect readings that are unusual for a particular household and hour.
2. **Global aggregates** will provide peer and seasonal context for that anomaly.
3. **Retrieved evidence** will include historical readings, summaries, outlier records, weather context, tariff periods, and similar past incidents.
4. **RAG-generated explanations** will distinguish observations from hypotheses and cite the values supporting each conclusion.
5. **Actionable output** will identify the household, timeframe, likely need for investigation, and a practical monitoring or load-shifting recommendation.

The architecture should keep causal claims cautious because the dataset does not identify individual appliances or occupants.

## Project Structure

```text
.
├── README.md
├── requirements.txt
├── synthetic_smart_energy_dataset.csv
├── find_outliers.py
├── analyze_outliers.py
├── energy_insights_report.md
├── src/
│   ├── main.py
│   └── window.py
└── .venv/
```

## Setup

Create and activate a virtual environment in `.venv/`, then install dependencies from `requirements.txt`:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Or invoke `.venv/bin/python` directly without activating.

For LLM report generation, create a `.env` file in the project directory:

```dotenv
GEMINI_API_KEY=your_gemini_key
GROQ_API_KEY=your_groq_key
```

`GROK_API_KEY` is also accepted as a fallback alias for `GROQ_API_KEY`.

## Usage

### Detect and summarize outliers

```bash
.venv/bin/python find_outliers.py
```

Export the union of flagged rows:

```bash
.venv/bin/python find_outliers.py --output flagged_outliers.csv
```

Analyze a custom CSV:

```bash
.venv/bin/python find_outliers.py --input path/to/data.csv
```

### Preview the LLM pipeline without API calls

```bash
.venv/bin/python analyze_outliers.py --dry-run
```

### Generate the insights report

```bash
.venv/bin/python analyze_outliers.py --provider auto
```

Optional parameters include `--provider gemini`, `--provider groq`, `--chunk-size`, `--pause-seconds`, and `--output`.

To list available Gemini and Groq models:

```bash
.venv/bin/python analyze_outliers.py --list-models
```

### Launch the desktop interface

```bash
.venv/bin/python src/main.py
```

## Grounding and Data Limitations

The current dataset and report cannot establish:

- The appliance responsible for a spike
- Household occupancy or behavioral intent
- The exact end use of electricity
- Electricity prices or financial savings
- Utility-specific tariff schedules
- The root cause of a contextual low or high reading

Heating, appliance use, idle load, and schedule changes are therefore presented only as explicitly labeled hypotheses. Recommendations are tied to observed counts, temperatures, hours, tariffs, weekends, and kWh values rather than unverified assumptions.