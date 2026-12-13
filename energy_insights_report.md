# EnergyNarrator — Chunked Outlier Insights Report

- **Provider(s) Used**: `gemini:gemini-3.5-flash-lite` (temperature=0.0, primary=`gemini:gemini-3.5-flash-lite`, fallback=`groq:openai/gpt-oss-120b`)
- **Outlier Source**: `synthetic_smart_energy_dataset.csv` via `find_outliers.py` (1238 unique outliers in 12 chunks of up to 110 rows)
- **Token Usage**: 94008 prompt + 14989 output = 108997 total tokens

---

### 1. Executive Summary

This report provides a precision smart-meter data analysis for the full-year dataset spanning **2024-01-01 00:00:00 to 2024-12-31 23:00:00**. 

* **Dataset Scope:** The dataset contains a total of **26,352 rows** across three monitored households (`H001`, `H002`, and `H003`), each contributing 8,784 hourly readings.
* **Outlier Volume:** There are **1,238 unique outlier rows** (representing **4.70%** of all readings), identified via the union of Global IQR, Z-score, and Contextual outlier flags.
* **Thresholds:** 
  * Global IQR bounds (1.5x IQR): `< 0.1525 kWh` or `> 3.1645 kWh`, capturing **1,083 rows** (**4.11%**).
  * Z-Score thresholds ($|Z| > 3$): `< -0.2101 kWh` or `> 3.6860 kWh`, capturing **280 rows** (**1.06%**).
  * Contextual IQR outliers (within Household_ID + Hour): **193 total** (169 high `C+`, 24 low `C-`), of which **155 are contextual-only** (not captured by global IQR).
* **Overall Energy Metrics:** Across all 26,352 readings, `Energy_kWh` has a mean of **1.7380 kWh**, a median of **1.5580 kWh**, a standard deviation of **0.6493 kWh**, a minimum of **0.3910 kWh**, and a maximum of **4.7280 kWh**.
* **Headline Finding:** Outlier behavior is heavily concentrated during **Peak tariffs** (**97.4%** of Global IQR outliers) and **evening hours 18–21** (**1,055** of 1,083 Global IQR outliers), strongly skewing toward **weekends** (**62.6%** of unique outliers) and **cold-weather conditions** (Global IQR outliers have a mean temperature of **8.83°C** compared to **15.26°C** for non-outlier rows).

---

### 2. Peak Usage Patterns

Peak usage and high-spike outliers exhibit distinct concentrations across households, timeframes, tariffs, days of the week, and weather conditions:

* **Household Disparities:**
  * **H001:** 8,784 rows | mean=1.685 kWh, median=1.511 kWh, max=4.134 kWh (Peak mean=2.473 kWh, Off-Peak mean=1.477 kWh) | unique outliers = **332** (G=276, Z=60, C=74).
  * **H002:** 8,784 rows | mean=1.631 kWh, median=1.465 kWh, max=4.285 kWh (Peak mean=2.391 kWh, Off-Peak mean=1.430 kWh) | unique outliers = **236** (G=179, Z=27, C=65).
  * **H003:** 8,784 rows | mean=1.898 kWh, median=1.697 kWh, max=4.728 kWh (Peak mean=2.779 kWh, Off-Peak mean=1.667 kWh) | unique outliers = **670** (G=628, Z=193, C=54). Household H003 accounts for the absolute maximum recorded usage of **4.728 kWh**.
* **Evening Hour Concentration:** Global IQR outliers overwhelmingly concentrate during evening hours:
  * Hour 18: **268 rows**
  * Hour 19: **249 rows**
  * Hour 20: **260 rows**
  * Hour 21: **278 rows**
  * (Earlier hours show minimal Global IQR outliers, e.g., hour 7: 7 rows, hour 8: 13 rows, hour 9: 8 rows).
* **Tariff Breakdown:** 
  * **Peak:** 5,490 total rows (mean=2.548 kWh, max=4.728 kWh), accounting for **1,055 Global IQR outliers** (**97.4%** of all G outliers) and only 6 contextual-only outliers (**3.9%**).
  * **Off-Peak:** 20,862 total rows (mean=1.525 kWh, max=3.830 kWh), accounting for 28 Global IQR outliers (**2.6%** of G) and **149 Contextual-only outliers** (**96.1%** of C-only).
* **Weekend vs. Weekday Outliers:**
  * **Weekday (Is_Weekend=0):** 463 unique outliers (**37.4%**), 431 Global IQR (**39.8%**), 52 Z > 3 events (**18.6%**).
  * **Weekend (Is_Weekend=1):** 775 unique outliers (**62.6%**), 652 Global IQR (**60.2%**), 228 Z > 3 events (**81.4%**).
* **Monthly Surge (Aug–Nov):** Global IQR outliers peak in late summer and autumn: January (16), February (13), March (46), April (28), May (14), June (22), July (73), August (168), September (230), October (236), November (166), December (71).
* **Cold-Temperature Relationship:** Global IQR outliers (n=1083) have a mean temperature of **8.83°C** (min=-0.10°C, max=30.49°C) and mean humidity of **76.14%**, compared to non-Global-IQR rows (n=25269) which average **15.26°C** (min=-1.85°C, max=32.19°C) and 69.71% humidity. Furthermore, **281 out of 1,083** Global IQR outliers (**25.9%**) occurred when `Temperature_C < 5.0°C`.
* **Top 5 Global Spikes:**
  1. `2024-10-05 19:00:00` | `H003` | `4.728 kWh` | Temp=3.80°C | Hum=77.18% | Weekend=1 | Peak | Flags=G|Z|C+
  2. `2024-09-07 21:00:00` | `H003` | `4.698 kWh` | Temp=1.55°C | Hum=84.18% | Weekend=1 | Peak | Flags=G|Z|C+
  3. `2024-09-01 21:00:00` | `H003` | `4.607 kWh` | Temp=2.98°C | Hum=83.45% | Weekend=1 | Peak | Flags=G|Z|C+
  4. `2024-10-12 19:00:00` | `H003` | `4.605 kWh` | Temp=1.06°C | Hum=77.99% | Weekend=1 | Peak | Flags=G|Z|C+
  5. `2024-10-27 19:00:00` | `H003` | `4.560 kWh` | Temp=3.40°C | Hum=75.48% | Weekend=1 | Peak | Flags=G|Z|C+

---

### 3. Unusual & Contextual Patterns

Beyond global spikes, the dataset contains non-obvious anomalies flagged by contextual thresholds (comparing a reading to its specific Household_ID + Hour baseline median):

* **Contextual-Only Breakdown:** There are **193 total contextual outliers** (169 high `C+`, 24 low `C-`), with **155 being contextual-only** (not flagged by global IQR). Off-Peak tariff rows account for **149 of the 155 contextual-only outliers** (**96.1%**).
* **Contextual-Only Off-Peak Spikes (C+):** These occur during hours 0–23, prominently including late-night hour 23 (20 rows) and early morning/daytime hours when overall energy is normally lower:
  * Top Contextual-Only High Spikes:
    1. `2024-09-28 07:00:00` | `H002` | `3.094 kWh` (Ctx_Median=1.984) | Temp=2.25°C | Weekend=1 | Off-Peak | Flags=C+
    2. `2024-09-22 09:00:00` | `H001` | `3.077 kWh` (Ctx_Median=2.034) | Temp=5.45°C | Weekend=1 | Off-Peak | Flags=C+
    3. `2024-10-27 09:00:00` | `H001` | `3.051 kWh` (Ctx_Median=2.034) | Temp=2.15°C | Weekend=1 | Off-Peak | Flags=C+
    4. `2024-09-01 08:00:00` | `H001` | `3.045 kWh` (Ctx_Median=1.985) | Temp=5.58°C | Weekend=1 | Off-Peak | Flags=C+
    5. `2024-09-14 08:00:00` | `H001` | `3.045 kWh` (Ctx_Median=1.985) | Temp=0.51°C | Weekend=1 | Off-Peak | Flags=C+
* **Contextual Low Dips (C-):** 24 low contextual dips occur when energy drops significantly below the Household + Hour median:
  * Top Contextual Low Dips:
    1. `2024-01-31 23:00:00` | `H001` | `0.391 kWh` (Ctx_Median=1.345) | Temp=19.28°C | Weekend=0 | Off-Peak | Flags=C-
    2. `2024-02-21 16:00:00` | `H002` | `0.398 kWh` (Ctx_Median=1.294) | Temp=22.45°C | Weekend=0 | Off-Peak | Flags=C-
    3. `2024-01-09 06:00:00` | `H002` | `0.447 kWh` (Ctx_Median=1.289) | Temp=20.94°C | Weekend=0 | Off-Peak | Flags=C-
    4. `2024-07-01 06:00:00` | `H001` | `0.460 kWh` (Ctx_Median=1.361) | Temp=13.39°C | Weekend=0 | Off-Peak | Flags=C-
    5. `2024-03-26 17:00:00` | `H002` | `0.474 kWh` (Ctx_Median=1.327) | Temp=22.01°C | Peak | Peak | Flags=C-

---

### 4. Practical Insights & Energy-Saving Recommendations

1. **Target Weekend Evening Peak Hours for Load Shifting (Household H003)**
   * **Action:** Reschedule flexible high-energy activities away from the evening peak window (**18:00 to 21:00**) on weekends for Household `H003`.
   * **Supporting Numbers:** Household `H003` recorded **670 unique outliers** out of 1,238 globally, with peak-hour spikes reaching up to **4.728 kWh** on weekends (e.g., `2024-10-05 19:00:00 | H003 | 4.728 kWh | Temp=3.80°C | Peak | Weekend=1 | Flags=G|Z|C+`). Weekends account for **62.6%** (775) of all unique outlier events.
   * **Hypothesis / Rationale:** *Hypothesis (unmeasured end-use):* Heavy weekend evening surges coincide with domestic appliance usage or supplementary heating routines during high-tariff hours.

2. **Mitigate Cold-Weather Heating Spikes (All Households)**
   * **Action:** Audit and optimize heating schedules or thermostat setpoints during autumn and winter months when outdoor temperatures drop below **5.0°C**.
   * **Supporting Numbers:** Global IQR outliers averaged **8.83°C** compared to **15.26°C** for non-outliers, and **281 out of 1,083** Global IQR outliers (**25.9%**) occurred when `Temperature_C < 5.0°C`. For instance, on `2024-10-12 19:00:00`, Household `H003` spiked to **4.605 kWh** at **1.06°C**.
   * **Hypothesis / Rationale:** *Hypothesis (unmeasured end-use):* Rapid spikes during cold ambient temperatures are driven by residential electric space heating or heat pump resistance strips activating during peak tariff periods.

3. **Investigate Off-Peak Morning Baseline Surges (Households H001 & H002)**
   * **Action:** Inspect automated systems, water heaters, or refrigeration cycles operating during early morning hours (**07:00 to 09:00**) on weekends.
   * **Supporting Numbers:** Off-peak hours account for **149 of the 155 contextual-only outliers** (`C+`), including events such as `2024-09-28 07:00:00 | H002 | 3.094 kWh` (Ctx_Median=1.984 kWh) and `2024-09-22 09:00:00 | H001 | 3.077 kWh` (Ctx_Median=2.034 kWh).
   * **Hypothesis / Rationale:** *Hypothesis (unmeasured end-use):* Uncharacteristic off-peak high readings (`C+`) indicate background parasitic loads, pre-heating cycles, or unscheduled morning appliance operation.

4. **Examine Late-Night Baseline Creep (Hour 23)**
   * **Action:** Review timer-based devices or base loads running at hour 23, which exhibits high contextual outlier frequency.
   * **Supporting Numbers:** Contextual-only outliers by hour show hour `23` registering **20 rows** (the highest single hour for contextual-only anomalies), such as `2024-12-14 23:00:00 | H002 | 2.106 kWh` (Ctx_Median=1.306 kWh) during Off-Peak tariff at **6.49°C**.
   * **Hypothesis / Rationale:** *Hypothesis (unmeasured end-use):* End-of-day appliance cycles or standby loads running late into the night elevate baseline consumption above expected seasonal medians.

5. **Prioritize Household H003 for Energy Management Interventions**
   * **Action:** Focus targeted energy audits and efficiency education primarily on Household `H003`, which exhibits the highest overall usage and extreme volatility.
   * **Supporting Numbers:** Household `H003` generated **670 unique outliers** (including 628 global IQR outliers and 193 Z > 3 events) and recorded the dataset's top 5 global spikes, all exceeding **4.560 kWh** (e.g., **4.728 kWh** on `2024-10-05 19:00:00`). Its mean energy reading is **1.898 kWh** compared to **1.685 kWh** (H001) and **1.631 kWh** (H002).
   * **Hypothesis / Rationale:** *Hypothesis (unmeasured end-use):* Higher baseline and peak consumption in H003 suggests larger conditioned space, more occupants, or heavier reliance on electric climate control.

6. **Leverage Warm-Weather Baseline Dips for Efficiency Benchmarking**
   * **Action:** Analyze operational conditions during low-consumption dip events (`C-`) to understand baseline efficiency.
   * **Supporting Numbers:** Low contextual dips (`C-`) occur during moderate-to-warm temperatures, such as `2024-01-31 23:00:00 | H001 | 0.391 kWh` (Ctx_Median=1.345 kWh) at **19.28°C** and `2024-02-21 16:00:00 | H002 | 0.398 kWh` (Ctx_Median=1.294 kWh) at **22.45°C**.
   * **Hypothesis / Rationale:** *Hypothesis (unmeasured end-use):* Extremely low energy readings during mild or warm weather reflect periods when heating and major appliances are entirely inactive, establishing a true minimum idle load.

---

### 5. Data Limitations & Measurement Notes

* **No Appliance Sub-Metering:** The dataset records aggregate hourly `Energy_kWh` per household. Specific end-uses (e.g., HVAC, water heating, lighting, refrigeration) are unmeasured; all attributions to heating or appliances are strictly labeled as hypotheses.
* **No Financial Pricing Data:** The dataset contains no billing tables, rate structures, or currency figures ($/kWh). Cost savings cannot be calculated directly from the provided data.
* **Derived Classifications:** Tariff types (`Peak` vs. `Off-Peak`) and temporal flags (`Is_Weekend`) are categorical markers provided in the schema; actual rate schedules or utility provider definitions are unstated.
* **Missing or Unmeasured Variables:** Occupancy counts, household square footage, and exact equipment specifications are not present in the dataset.

---

## Rule-Based Ground-Truth Verification
- Timestamps cited in report: 18 total -> 16 verified in outlier rows, 2 verified in full dataset bounds, 0 unmatched.
- Household IDs cited: ['H001', 'H002', 'H003'] (unexpected: none).
- 3-decimal kWh values cited: 37 total, 37 match exact dataset Energy_kWh readings (others reflect computed means/medians/bounds from DATASET_SUMMARY).

<details>
<summary>Authoritative Pandas Rule-Based Summary (used to ground LLM)</summary>

```text
- Total readings: 26352 rows (2024-01-01 00:00:00 to 2024-12-31 23:00:00)
- Unique outlier rows (union of G, Z, C): 1238 (4.70%)
- Overall Energy_kWh: mean=1.7380, median=1.5580, std=0.6493, min=0.3910, max=4.7280
- Global IQR bounds (1.5x IQR): < 0.1525 kWh or > 3.1645 kWh -> 1083 rows (4.11%)
- Z-Score thresholds (|Z| > 3): < -0.2101 kWh or > 3.6860 kWh -> 280 rows (1.06%)
- Contextual IQR outliers (within Household_ID + Hour): 193 total (169 high C+, 24 low C-); 155 are contextual-only (not global IQR)

Household Baselines & Outlier Counts:
  * H001: rows=8784, mean=1.685 kWh, median=1.511 kWh, max=4.134 kWh, Peak_mean=2.473 kWh, OffPeak_mean=1.477 kWh | unique_outliers=332 (G=276, Z=60, C=74)
  * H002: rows=8784, mean=1.631 kWh, median=1.465 kWh, max=4.285 kWh, Peak_mean=2.391 kWh, OffPeak_mean=1.430 kWh | unique_outliers=236 (G=179, Z=27, C=65)
  * H003: rows=8784, mean=1.898 kWh, median=1.697 kWh, max=4.728 kWh, Peak_mean=2.779 kWh, OffPeak_mean=1.667 kWh | unique_outliers=670 (G=628, Z=193, C=54)

Tariff Breakdown (all rows vs Global IQR outliers vs Contextual-only outliers):
  * Off-Peak: all_rows=20862 (mean=1.525 kWh, max=3.830 kWh), Global_IQR_outliers=28 (2.6% of G), Contextual_only_outliers=149 (96.1% of C-only)
  * Peak: all_rows=5490 (mean=2.548 kWh, max=4.728 kWh), Global_IQR_outliers=1055 (97.4% of G), Contextual_only_outliers=6 (3.9% of C-only)

Weekend vs Weekday (all outliers & Global IQR):
  * Weekday (Is_Weekend=0): unique_outliers=463 (37.4%), Global_IQR=431 (39.8%), Z_gt_3=52 (18.6%)
  * Weekend (Is_Weekend=1): unique_outliers=775 (62.6%), Global_IQR=652 (60.2%), Z_gt_3=228 (81.4%)

Weather Comparison (Global IQR outliers vs non-outliers):
  * Global IQR outliers (n=1083): Temp mean=8.83C (min=-0.10C, max=30.49C), Humidity mean=76.14%
  * Non-Global-IQR rows (n=25269): Temp mean=15.26C (min=-1.85C, max=32.19C), Humidity mean=69.71%
  * Global IQR outliers with Temperature_C < 5.0C: 281 / 1083 (25.9%)

Global IQR Outliers by Hour: {7: 7, 8: 13, 9: 8, 18: 268, 19: 249, 20: 260, 21: 278}
Global IQR Outliers by Month: {1: 16, 2: 13, 3: 46, 4: 28, 5: 14, 6: 22, 7: 73, 8: 168, 9: 230, 10: 236, 11: 166, 12: 71}
Contextual-only Outliers by Hour: {0: 10, 1: 9, 2: 6, 3: 9, 4: 7, 5: 8, 6: 11, 7: 1, 8: 11, 9: 2, 10: 3, 11: 3, 12: 9, 13: 5, 14: 9, 15: 10, 16: 12, 17: 6, 22: 4, 23: 20}

Top 5 Global Spikes:
  * 2024-10-05 19:00:00 | H003 | 4.728 kWh | Temp=3.80C | Hum=77.18% | Weekend=1 | Peak | Flags=G|Z|C+
  * 2024-09-07 21:00:00 | H003 | 4.698 kWh | Temp=1.55C | Hum=84.18% | Weekend=1 | Peak | Flags=G|Z|C+
  * 2024-09-01 21:00:00 | H003 | 4.607 kWh | Temp=2.98C | Hum=83.45% | Weekend=1 | Peak | Flags=G|Z|C+
  * 2024-10-12 19:00:00 | H003 | 4.605 kWh | Temp=1.06C | Hum=77.99% | Weekend=1 | Peak | Flags=G|Z|C+
  * 2024-10-27 19:00:00 | H003 | 4.560 kWh | Temp=3.40C | Hum=75.48% | Weekend=1 | Peak | Flags=G|Z|C+
Top 5 Contextual-Only High Spikes (Off-Peak or non-Global-IQR):
  * 2024-09-28 07:00:00 | H002 | 3.094 kWh (Ctx_Median=1.984) | Temp=2.25C | Weekend=1 | Off-Peak | Flags=C+
  * 2024-09-22 09:00:00 | H001 | 3.077 kWh (Ctx_Median=2.034) | Temp=5.45C | Weekend=1 | Off-Peak | Flags=C+
  * 2024-10-27 09:00:00 | H001 | 3.051 kWh (Ctx_Median=2.034) | Temp=2.15C | Weekend=1 | Off-Peak | Flags=C+
  * 2024-09-01 08:00:00 | H001 | 3.045 kWh (Ctx_Median=1.985) | Temp=5.58C | Weekend=1 | Off-Peak | Flags=C+
  * 2024-09-14 08:00:00 | H001 | 3.045 kWh (Ctx_Median=1.985) | Temp=0.51C | Weekend=1 | Off-Peak | Flags=C+
Top 5 Contextual Low Dips (C-):
  * 2024-01-31 23:00:00 | H001 | 0.391 kWh (Ctx_Median=1.345) | Temp=19.28C | Weekend=0 | Off-Peak | Flags=C-
  * 2024-02-21 16:00:00 | H002 | 0.398 kWh (Ctx_Median=1.294) | Temp=22.45C | Weekend=0 | Off-Peak | Flags=C-
  * 2024-01-09 06:00:00 | H002 | 0.447 kWh (Ctx_Median=1.289) | Temp=20.94C | Weekend=0 | Off-Peak | Flags=C-
  * 2024-07-01 06:00:00 | H001 | 0.460 kWh (Ctx_Median=1.361) | Temp=13.39C | Weekend=0 | Off-Peak | Flags=C-
  * 2024-03-26 17:00:00 | H002 | 0.474 kWh (Ctx_Median=1.327) | Temp=22.01C | Weekend=0 | Peak | Flags=C-
```
</details>

<details>
<summary>Chunk-Level Analyses (12 chunks)</summary>

### Chunk 1/12 (2024-01-11 01:00:00 to 2024-09-07 18:00:00, 110 rows, via gemini:gemini-3.5-flash-lite)
**Peak Usage & High-Spike Patterns**
The chunk records 110 outlier rows for Household ID `H001` between 2024-01-11 01:00:00 and 2024-09-07 18:00:00. Energy values span a minimum of 0.391 kWh to a maximum of 4.038 kWh, with a mean of 3.107 kWh and a median of 3.316 kWh. Peak tariff events dominate with 90 occurrences, compared to 20 Off-Peak. Weekends account for 86 rows and weekdays 24 rows. Temperatures range from -0.80°C to 30.49°C (mean 12.04°C). Dominant hours concentrate in the evening: hour 20 has 26 rows, hour 19 has 23, hour 21 has 21, and hour 18 has 20. The highest energy spike occurs on `2024-08-17 18:00:00 | H001 | 4.038 kWh (Ctx_Median=2.712) | Temp=5.49C | Peak | Weekend=1 | Flags=G|Z|C+`, followed by `2024-09-01 20:00:00 | H001 | 3.960 kWh (Ctx_Median=2.708) | Temp=6.77C | Peak | Weekend=1 | Flags=G|Z` and `2024-08-31 21:00:00 | H001 | 3.956 kWh (Ctx_Median=2.707) | Temp=6.74C | Peak | Weekend=1 | Flags=G|Z`. August has the highest monthly concentration with 52 rows.

**Unusual / Contextual Patterns**
There are 9 contextual low dips (C-) and 12 contextual highs (C+). The lowest C- dip is at `2024-01-31 23:00:00 | H001 | 0.391 kWh | Ctx_Median=1.345 | Temp=19.28C | Off-Peak | Flags=C-`, and the second lowest is at `2024-07-01 06:00:00 | H001 | 0.460 kWh | Ctx_Median=1.361 | Temp=13.39C | Off-Peak | Flags=C-`.

**Preliminary Practical Takeaways**
1. **Hypothesis (unmeasured end-use):** Evening load spikes during cooler temperatures (e.g., 4.038 kWh at 5.49°C on `2024-08-17 18:00:00`) strongly suggest heavy heating equipment usage during peak hours (hours 18–21 account for 90 of 110 total rows).
2. Off-peak anomalies occur, such as the C+ contextual high at `2024-08-02 14:00:00 | H001 | 2.197 kWh (Ctx_Median=1.394) | Temp=5.62C | Off-Peak | Flags=C+`, indicating daytime baseline deviations outside standard evening windows.
### Chunk 2/12 (2024-09-07 19:00:00 to 2024-10-15 18:00:00, 110 rows, via gemini:gemini-3.5-flash-lite)
**Peak Usage & High-Spike Patterns**
This chunk contains 110 outlier rows from Household `H001` spanning `2024-09-07 19:00:00` to `2024-10-15 18:00:00`. Energy usage averages 3.318 kWh (median 3.383 kWh, max 4.134 kWh). Peak tariff rows dominate at 87 counts (versus 23 Off-Peak), and weekends account for 68 of 110 rows (versus 42 weekdays). High-spike activity concentrates during evening hours—specifically hour 20 (24 counts), hour 19 (22 counts), hour 18 (22 counts), and hour 21 (18 counts)—under cold mean temperatures of 4.29°C (ranging from 0.28°C to 8.76°C). The top 3 highest kWh events all occurred during Peak weekend hours:
* `2024-09-21 18:00:00`: 4.134 kWh (Ctx_Median=2.712 kWh, Temp=2.81°C, Flags=G|Z|C+)
* `2024-10-06 20:00:00`: 4.087 kWh (Ctx_Median=2.708 kWh, Temp=1.48°C, Flags=G|Z)
* `2024-10-05 20:00:00`: 4.076 kWh (Ctx_Median=2.708 kWh, Temp=4.03°C, Flags=G|Z)

**Unusual / Contextual Patterns**
There are 29 contextual high (`C+`) flags and 0 contextual low (`C-`) flags. Off-peak outliers frequently register above normal seasonal expectations, such as `2024-09-14 08:00:00` at 3.045 kWh (Ctx_Median=1.985 kWh), `2024-09-21 08:00:00` at 3.259 kWh (Ctx_Median=1.985 kWh), and `2024-10-06 07:00:00` at 3.407 kWh (Ctx_Median=2.026 kWh). Late-night and midday `C+` anomalies also appear, including `2024-09-14 12:00:00` at 2.179 kWh (Ctx_Median=1.369 kWh) and `2024-10-12 00:00:00` at 2.335 kWh (Ctx_Median=1.341 kWh).

**Preliminary Practical Takeaways**
1. **Hypothesis (unmeasured end-use):** Heavy evening spikes clustering between hours 18-21 under low temperatures (mean 4.29°C) suggest concurrent space heating and high-draw evening appliances driving usage up to 4.134 kWh above typical medians (e.g., Ctx_Median of 2.712 kWh at `2024-09-21 18:00:00`).
2. Weekend energy use warrants shifting; 68 out of 110 outlier events occur on weekends (Is_Weekend=1), pointing to potential savings by rescheduling flexible high-energy tasks away from Peak tariff windows (87 total peak occurrences).
### Chunk 3/12 (2024-10-15 19:00:00 to 2024-12-15 19:00:00, 110 rows, via gemini:gemini-3.5-flash-lite)
### 1. Peak Usage & High-Spike Patterns
Across the 110 outlier rows for household **H001** (spanning **2024-10-15 19:00:00** to **2024-12-15 19:00:00**), energy usage averaged **3.278 kWh** (median **3.340 kWh**, range **2.110** to **4.117 kWh**). Temperatures ranged from **2.03°C** to **13.05°C** (mean **6.44°C**). Peak tariff events dominated with **91** instances compared to **19** Off-Peak, and weekends saw higher concentration (**78**) than weekdays (**32**). Dominant hours clustered in the evening: hour **18** (**25** rows), hour **21** (**24** rows), hour **20** (**22** rows), and hour **19** (**20** rows). 
Top 3 highest kWh events:
- **2024-10-20 21:00:00** | H001 | **4.117 kWh** (Ctx_Median=**2.707**) | Temp=**2.92°C** | Peak | Weekend=**1** | Flags=G|Z|C+
- **2024-11-03 19:00:00** | H001 | **4.110 kWh** (Ctx_Median=**2.699**) | Temp=**5.36°C** | Peak | Weekend=**1** | Flags=G|Z|C+
- **2024-10-19 21:00:00** | H001 | **4.015 kWh** (Ctx_Median=**2.707**) | Temp=**7.03°C** | Peak | Weekend=**1** | Flags=G|Z|C+

### 2. Unusual / Contextual Patterns
The chunk contains **24** contextual high (`C+`) flags and **0** contextual low (`C-`) flags. Off-peak outliers occurred during unusual hours, such as **2024-10-19 03:00:00** at **2.198 kWh** (Ctx_Median=**1.341**) and **2024-10-27 01:00:00** at **2.288 kWh** (Ctx_Median=**1.372**).

### 3. Preliminary Practical Takeaways
1. **Hypothesis (unmeasured end-use):** Heavy evening clustering (hours 18–21 account for **91** out of 110 rows) suggests intensive space heating or appliance usage during cold temperatures (e.g., **2.92°C** at **4.117 kWh**).
2. Off-peak contextual highs (e.g., **2024-10-19 03:00:00** at **2.198 kWh** vs **1.341** median) indicate baseline overnight energy spikes during moderate temperatures (**5.48°C**).
### Chunk 4/12 (2024-01-03 12:00:00 to 2024-12-24 21:00:00, 110 rows, via gemini:gemini-3.5-flash-lite)
### 1. Peak Usage & High-Spike Patterns
The chunk contains 110 outlier rows across two households (H002 with 108 rows, H001 with 2 rows). Energy usage ranges from a min of 0.398 kWh to a max of 4.092 kWh, with a mean of 2.899 kWh and median of 3.285 kWh. Peak tariff events dominate (78 out of 110 rows), with weekends accounting for 79 out of 110 rows. Dominant outlier hours are concentrated in the evening: hour 18 (24 rows), hour 21 (21 rows), hour 20 (17 rows), and hour 19 (15 rows). Temperatures during these spikes range from a minimum of -0.10 °C to a maximum of 26.36 °C (mean 8.51 °C). The highest kWh event occurred on `2024-09-15 19:00:00` for `H002` at `4.092 kWh` (Ctx_Median=2.595) at `0.41 °C` (Peak, Weekend=1, Flags=G|Z|C+). Other top spikes include `2024-09-07 18:00:00` (`3.893 kWh`, Temp=3.83 °C, Flags=G|Z) and `2024-08-17 19:00:00` (`3.813 kWh`, Temp=4.97 °C, Flags=G|Z|C+).

### 2. Unusual / Contextual Patterns
The chunk records 24 contextual highs (C+), 11 contextual lows (C-), 77 global IQR outliers (G), and 9 extreme Z-score events (Z). Off-peak outliers total 32 rows, featuring multiple C+ contextual highs at normally quiet hours (e.g., `2024-06-30 13:00:00` for `H002` at `2.136 kWh`, Ctx_Median=1.313). Contextual low dips (C-) appear 11 times; the lowest two are `2024-02-21 16:00:00` for `H002` at `0.398 kWh` (Ctx_Median=1.294) during `22.45 °C` Off-Peak, and `2024-01-09 06:00:00` for `H002` at `0.447 kWh` (Ctx_Median=1.289) during `20.94 °C` Off-Peak.

### 3. Preliminary Practical Takeaways
1. **Hypothesis (unmeasured end-use):** Heavy evening outlier concentration during hours 18–21 (77 total rows across hours 18, 19, 20, and 21) under cool-to-cold temperatures (e.g., max spike at `-0.10 °C` on `2024-09-12 18:00:00` with `3.532 kWh`) strongly suggests supplemental electric space heating or heavy evening appliance use during Peak tariffs (78 rows).
2. Off-peak anomalies include 32 Off-Peak rows, such as midday C+ spikes (e.g., `2024-06-30 13:00:00` at `2.136 kWh` vs Ctx_Median `1.313 kWh`), indicating uncharacteristic daytime energy usage outside standard evening peaks.
### Chunk 5/12 (2024-09-21 19:00:00 to 2024-11-23 18:00:00, 110 rows, via gemini:gemini-3.5-flash-lite)
### 1. Peak Usage & High-Spike Patterns
Chunk 5 (spanning `2024-09-21 19:00:00` to `2024-11-23 18:00:00`) contains `110` total outlier rows exclusively for household `H002`. Energy usage ranges from a min of `2.057 kWh` to a max of `4.285 kWh` (mean: `3.237 kWh`, median: `3.336 kWh`). Peak tariff events dominate with `90` occurrences compared to `20` off-peak, and weekends represent `86` rows versus `24` weekdays. Temperatures range from `0.09°C` to `10.49°C` (mean: `5.06°C`). Dominant hours are concentrated in the evening: hour `21` (`24` rows), hour `20` (`23` rows), and hour `18` (`23` rows). Top months include month `10` (`56` rows) and month `11` (`33` rows). 
The top three highest kWh spikes all occurred during Weekend Peak tariff hours at `21:00:00`:
- `2024-09-22 21:00:00` | `H002` | `4.285 kWh` (Ctx_Median=`2.609`) | Temp=`1.99°C` | `Peak` | Weekend=`1` | Flags=`G|Z|C+`
- `2024-10-12 21:00:00` | `H002` | `4.167 kWh` (Ctx_Median=`2.609`) | Temp=`2.33°C` | `Peak` | Weekend=`1` | Flags=`G|Z|C+`
- `2024-10-05 21:00:00` | `H002` | `3.967 kWh` (Ctx_Median=`2.609`) | Temp=`4.49°C` | `Peak` | Weekend=`1` | Flags=`G|Z`

### 2. Unusual / Contextual Patterns
The chunk contains `29` contextual high (`C+`) flags and `0` contextual low (`C-`) flags. All `20` off-peak outlier rows triggered `C+` flags during normally quiet hours, significantly exceeding their annual baseline medians (`Ctx_Median_kWh`). For example, on `2024-09-22 05:00:00`, consumption reached `2.059 kWh` against a `Ctx_Median_kWh` of `1.303`, and on `2024-10-05 00:00:00`, usage hit `2.277 kWh` against a `Ctx_Median_kWh` of `1.322`.

### 3. Preliminary Practical Takeaways
1. **Hypothesis (unmeasured end-use):** Heavy evening electricity spikes between hours 18 and 21 (totalling `70` top-hour rows across hours 18, 20, and 21) under cold temperatures (ranging down to `0.09°C` on `2024-09-21 21:00:00`) strongly suggest supplemental electric space heating or heavy evening appliance use during peak tariff periods.
2. Off-peak anomalies (`20` rows) consistently register `C+` contextual highs (such as `2.059 kWh` at `05:00:00` on `2024-09-22` vs. a `1.303` median), indicating baseline night/morning load creep outside normal operating parameters.
### Chunk 6/12 (2024-01-04 18:00:00 to 2024-12-28 19:00:00, 110 rows, via gemini:gemini-3.5-flash-lite)
### 1. Peak Usage & High-Spike Patterns
The chunk contains 110 outlier rows spanning from `2024-01-04 18:00:00` to `2024-12-28 19:00:00`, distributed across households `H003` (92 rows) and `H002` (18 rows). Energy usage averages 3.280 kWh (median 3.322 kWh), peaking at 4.129 kWh. Peak tariff events dominate with 105 occurrences, alongside 96 weekend instances versus 14 weekdays. Dominant hours concentrate in the evening: hour 18 (29 rows), hour 21 (29 rows), hour 20 (25 rows), and hour 19 (22 rows). Temperatures range from a min of 6.15°C to a max of 29.44°C (mean 21.36°C). The highest recorded spike occurred on `2024-04-21 21:00:00 | H003 | 4.129 kWh (Ctx_Median=3.079) | Temp=26.59C | Peak | Weekend=1 | Flags=G|Z`, followed by `2024-03-10 20:00:00 | H003 | 3.777 kWh (Ctx_Median=3.029) | Temp=27.08C | Peak | Weekend=1 | Flags=G|Z` and `2024-03-24 18:00:00 | H003 | 3.766 kWh (Ctx_Median=3.032) | Temp=25.52C | Peak | Weekend=1 | Flags=G|Z`.

### 2. Unusual / Contextual Patterns
The dataset records 3 contextual low dips (C-) and 2 contextual highs (C+). The lowest contextual dips are `2024-02-05 16:00:00 | H003 | 0.620 kWh (Ctx_Median=1.513) | Temp=18.16C | Off-Peak | Flags=C-` and `2024-02-19 04:00:00 | H003 | 0.688 kWh (Ctx_Median=1.510) | Temp=20.04C | Off-Peak | Flags=C-`. Notable contextual highs (C+) include `2024-12-14 23:00:00 | H002 | 2.106 kWh (Ctx_Median=1.306) | Temp=6.49C | Off-Peak | Flags=C+` and `2024-04-07 23:00:00 | H003 | 2.347 kWh (Ctx_Median=1.541) | Temp=25.98C | Off-Peak | Flags=C+`.

### 3. Preliminary Practical Takeaways
* **Observation 1:** 95.45% of peak outliers (105 of 110 rows) occur during Peak tariff hours, heavily concentrated between hours 18 and 21 (105 total occurrences across those four hours). **Hypothesis (unmeasured end-use):** Heavy evening appliance usage or climate control coinciding with peak pricing structures.
* **Observation 2:** Weekend outlier events represent 87.27% of the chunk (96 of 110 rows), with top energy spikes like the 4.129 kWh event on `2024-04-21` occurring on weekends at temperatures of 26.59°C.
### Chunk 7/12 (2024-05-18 21:00:00 to 2024-08-12 20:00:00, 110 rows, via gemini:gemini-3.5-flash-lite)
### 1. Peak Usage & High-Spike Patterns
Chunk 7 contains **110** outlier rows exclusively for **Household ID H003**, spanning from **2024-05-18 21:00:00 to 2024-08-12 20:00:00**. Energy consumption ranges from a min of **0.681 kWh** to a max of **4.125 kWh**, with a mean of **3.431 kWh** and median of **3.417 kWh**. Temperatures range from **6.23°C** to **26.48°C** (mean **12.08°C**). Outliers heavily concentrate under the **Peak** tariff (**105** rows vs. **5** Off-Peak) and **Weekends** (**74** rows vs. **36** Weekdays). Dominant hours occur in the evening: hour **21** (**30** rows), hour **19** (**27** rows), hour **20** (**24** rows), and hour **18** (**24** rows). 
The top 3 highest kWh events in the chunk are:
- **2024-08-10 21:00:00 | H003 | 4.125 kWh** (Ctx_Median=**3.079**) | Temp=**7.05°C** | Peak | Weekend=**1** | Flags=**G|Z**
- **2024-08-03 21:00:00 | H003 | 4.085 kWh** (Ctx_Median=**3.079**) | Temp=**6.55°C** | Peak | Weekend=**1** | Flags=**G|Z**
- **2024-07-07 18:00:00 | H003 | 4.017 kWh** (Ctx_Median=**3.032**) | Temp=**12.82°C** | Peak | Weekend=**1** | Flags=**G|Z**

### 2. Unusual / Contextual Patterns
Flag counts include **106** Global (`G`), **20** Extreme Z-Score (`Z`), **3** Contextual High (`C+`), and **1** Contextual Low (`C-`). 
- **Contextual Low (C-):** **2024-06-05 06:00:00 | H003 | 0.681 kWh** (Ctx_Median=**1.527**) | Temp=**20.98°C** | Off-Peak | Flags=**C-**
- **Contextual Highs (C+):** Included among off-peak spikes such as **2024-07-21 06:00:00 | H003 | 2.385 kWh** (Ctx_Median=**1.527**) | Temp=**10.43°C** | Off-Peak | Flags=**C+** and **2024-07-27 23:00:00 | H003 | 2.394 kWh** (Ctx_Median=**1.541**) | Temp=**8.77°C** | Off-Peak | Flags=**C+**.

### 3. Preliminary Practical Takeaways
1. High-load events tightly cluster during evening hours (**18 to 21**) under cold outdoor temperatures (e.g., **6.23°C** to **12.82°C**). **Hypothesis (unmeasured end-use):** This pattern indicates heavy space heating or water heating use during evening weekend hours.
2. Off-peak anomalies appear during early morning or late night hours (e.g., **03:00**, **06:00**, or **23:00**) with elevated usage like **2.494 kWh** at **2024-08-03 03:00:00** (Ctx_Median=**1.542**) during a cold **6.84°C** period.
### Chunk 8/12 (2024-08-12 21:00:00 to 2024-09-11 20:00:00, 110 rows, via gemini:gemini-3.5-flash-lite)
### 1. Peak Usage & High-Spike Patterns
Chunk 8 covers 110 outlier rows for household `H003` from `2024-08-12 21:00:00` to `2024-09-11 20:00:00`, with energy usage averaging `3.528 kWh` (min=`2.321 kWh`, median=`3.477 kWh`, max=`4.698 kWh`). Dominant outlier hours are concentrated in the evening: hour 21 (`26` times), hour 19 (`25` times), hour 18 (`23` times), and hour 20 (`23` times). Outliers occurred primarily under `Peak` tariffs (`97` events vs. `13` `Off-Peak`) and weekdays (`66` vs. `44` weekends). Temperatures averaged `6.18C` (min=`1.39C`, max=`12.08C`). The top 3 highest kWh rows are:
* `2024-09-07 21:00:00 | H003 | 4.698 kWh (Ctx_Median=3.079) | Temp=1.55C | Peak | Weekend=1 | Flags=G|Z|C+`
* `2024-09-01 21:00:00 | H003 | 4.607 kWh (Ctx_Median=3.079) | Temp=2.98C | Peak | Weekend=1 | Flags=G|Z|C+`
* `2024-09-07 18:00:00 | H003 | 4.309 kWh (Ctx_Median=3.032) | Temp=2.44C | Peak | Weekend=1 | Flags=G|Z`

### 2. Unusual / Contextual Patterns
There are `12` contextual high (`C+`) flags and `0` contextual low (`C-`) flags. Off-peak outliers feature prominently at normally quiet hours, such as `2024-08-24 04:00:00` (`H003`, `2.475 kWh`, Ctx_Median=`1.510 kWh`, `C+`), `2024-08-25 01:00:00` (`H003`, `2.488 kWh`, Ctx_Median=`1.540 kWh`, `C+`), and `2024-08-31 10:00:00` (`H003`, `2.399 kWh`, Ctx_Median=`1.504 kWh`, `C+`). 

### 3. Preliminary Practical Takeaways
* **Observation 1:** Outlier events heavily skew toward evening peak hours (hours 18–21 account for `97` out of `110` chunk rows). **Hypothesis (unmeasured end-use):** This evening concentration correlates with lower temperatures (mean chunk temperature `6.18C`), driven by residential space heating or evening domestic routines.
* **Observation 2:** All `13` off-peak outlier rows exceed their expected baseline median (`Ctx_Median_kWh`), such as `2024-08-17 15:00:00` (`2.333 kWh` vs `Ctx_Median=1.546 kWh`). **Hypothesis (unmeasured end-use):** Base-load or daytime appliance usage runs unusually high on weekends and off-peak periods.
### Chunk 9/12 (2024-09-11 21:00:00 to 2024-10-07 18:00:00, 110 rows, via gemini:gemini-3.5-flash-lite)
### 1. Peak Usage & High-Spike Patterns
Chunk 9 comprises 110 outlier rows exclusively for household `H003` spanning `2024-09-11 21:00:00` to `2024-10-07 18:00:00`. Energy usage ranges from a min of `2.303 kWh` to a max of `4.728 kWh` (mean: `3.638 kWh`, median: `3.657 kWh`). Peak tariffs dominate with `96` rows compared to `14` off-peak rows, and weekdays account for `64` rows versus `46` on weekends. Dominant hours concentrate in the evening: hour `21` (`25` rows), hour `18` (`24` rows), hour `20` (`24` rows), and hour `19` (`23` rows), alongside `3` rows at hour `9`. Temperatures span from `-0.20°C` to `10.19°C` (mean: `4.75°C`). 

The top 3 highest kWh events all occurred during weekend Peak hours:
- `2024-10-05 19:00:00 | H003 | 4.728 kWh (Ctx_Median=3.004) | Temp=3.80C | Peak | Weekend=1 | Flags=G|Z|C+`
- `2024-10-05 18:00:00 | H003 | 4.513 kWh (Ctx_Median=3.032) | Temp=1.02C | Peak | Weekend=1 | Flags=G|Z|C+`
- `2024-09-15 20:00:00 | H003 | 4.512 kWh (Ctx_Median=3.029) | Temp=2.99C | Peak | Weekend=1 | Flags=G|Z|C+`

### 2. Unusual / Contextual Patterns
There are `13` contextual high (`C+`) flags and `0` contextual low (`C-`) flags. Off-peak outliers frequently spike significantly above normal baselines. For example, on `2024-10-05 09:00:00 | H003 | 3.830 kWh | Temp=0.11C | Off-Peak | Weekend=1 | Flags=G|Z|C+`, energy reached `3.830 kWh` against a `Ctx_Median_kWh` of `2.289`. Similarly, on `2024-09-22 07:00:00 | H003 | 3.773 kWh | Temp=1.35C | Off-Peak | Weekend=1 | Flags=G|Z|C+`, usage hit `3.773 kWh` versus a `Ctx_Median_kWh` of `2.264`. Deep night contextual highs also appear, such as `2024-09-29 02:00:00 | H003 | 2.495 kWh | Temp=4.57C | Off-Peak | Weekend=1 | Flags=C+` with a `Ctx_Median_kWh` of `1.535`.

### 3. Preliminary Practical Takeaways
1. **Observation & Hypothesis (unmeasured end-use):** `96` out of `110` outlier events (`87.3%`) cluster during Peak tariff hours (`18:00` to `21:00`), where temperatures dropped as low as `-0.20°C` (mean Chunk temperature `4.75°C`). *Hypothesis:* Increased evening energy use during cold temperatures is driven by residential space heating or heavy evening appliance usage.
2. **Observation:** Off-Peak hours record `14` outlier rows, with multiple instances (e.g., `2024-10-05 09:00:00` at `3.830 kWh` and `2024-09-22 07:00:00` at `3.773 kWh`) exhibiting `C+` contextual flags well above their respective normal medians (`2.289` and `2.264 kWh`), indicating unusual daytime or morning base-load spikes on weekends.
### Chunk 10/12 (2024-10-07 19:00:00 to 2024-11-02 08:00:00, 110 rows, via gemini:gemini-3.5-flash-lite)
### 1. Peak Usage & High-Spike Patterns
The chunk spans from `2024-10-07 19:00:00` to `2024-11-02 08:00:00` with 110 outlier rows, entirely recorded for Household `H003`. Energy consumption ranges from a min of `2.324 kWh` to a max of `4.605 kWh`, with a mean of `3.541 kWh` and a median of `3.540 kWh`. Temperatures span from `0.22 °C` to `10.61 °C` (mean `5.08 °C`). High-spike events are heavily concentrated during Peak tariffs (`94` rows) versus Off-Peak (`16` rows), and on Weekdays (`70` rows) compared to Weekends (`40` rows). Dominant hours occur in the evening: hour `19` (`26` rows), hour `21` (`25` rows), hour `20` (`22` rows), and hour `18` (`20` rows). The top 3 highest kWh rows are:
- `2024-10-12 19:00:00 | H003 | 4.605 kWh (Ctx_Median=3.004) | Temp=1.06C | Peak | Weekend=1 | Flags=G|Z|C+`
- `2024-10-27 19:00:00 | H003 | 4.560 kWh (Ctx_Median=3.004) | Temp=3.40C | Peak | Weekend=1 | Flags=G|Z|C+`
- `2024-10-12 18:00:00 | H003 | 4.521 kWh (Ctx_Median=3.032) | Temp=3.56C | Peak | Weekend=1 | Flags=G|Z|C+`

### 2. Unusual / Contextual Patterns
The chunk contains `13` contextual high (`C+`) flags and `0` contextual low (`C-`) flags. Off-peak and daytime outliers display elevated usage well above normal seasonal medians (`Ctx_Median_kWh`). Notable examples include:
- `2024-10-12 06:00:00 | H003 | 2.525 kWh | Temp=4.34C | Off-Peak | Weekend=1 | Flags=C+` (Ctx_Median=`1.527 kWh`)
- `2024-10-20 12:00:00 | H003 | 2.606 kWh | Temp=1.65C | Off-Peak | Weekend=1 | Flags=C+` (Ctx_Median=`1.519 kWh`)
- `2024-10-31 16:00:00 | H003 | 2.530 kWh | Temp=5.67C | Off-Peak | Weekend=0 | Flags=C+` (Ctx_Median=`1.513 kWh`)

### 3. Preliminary Practical Takeaways
1. **Hypothesis (unmeasured end-use):** Evening temperature drops below `4.0 °C` coincide with peak spikes reaching up to `4.605 kWh` at hour `19`, suggesting increased heating loads during cold intervals (`100` global IQR flags `G`, `40` extreme Z-score flags `Z`).
2. Off-peak anomalies like `2.530 kWh` at `2024-10-31 16:00:00` (exceeding a `1.513 kWh` median) indicate atypical daytime energy usage during normally quiet hours.
### Chunk 11/12 (2024-11-02 18:00:00 to 2024-12-08 18:00:00, 110 rows, via gemini:gemini-3.5-flash-lite)
### 1. Peak Usage & High-Spike Patterns
Chunk 11 covers 110 outlier rows exclusively for household `H003` from `2024-11-02 18:00:00` to `2024-12-08 18:00:00`. Energy usage averaged `3.490 kWh` (min=`2.268 kWh`, median=`3.466 kWh`, max=`4.347 kWh`) across temperatures spanning `2.31°C` to `13.84°C` (mean `8.06°C`). High usage was heavily concentrated under `Peak` tariffs (`100` out of `110` rows) and evening hours, specifically hours `18` (`28` rows), `21` (`27` rows), `20` (`23` rows), and `19` (`22` rows), primarily occurring in November (`93` rows). The split between weekdays and weekends was balanced (`56` weekday vs. `54` weekend rows). The three highest kWh events all occurred during weekend `Peak` hours:
- `2024-11-03 20:00:00` | `H003` | `4.347 kWh` (Ctx_Median=`3.029`) | Temp=`6.73°C` | `Peak` | Weekend=`1` | Flags=`G|Z`
- `2024-11-02 20:00:00` | `H003` | `4.302 kWh` (Ctx_Median=`3.029`) | Temp=`4.85°C` | `Peak` | Weekend=`1` | Flags=`G|Z`
- `2024-11-24 20:00:00` | `H003` | `4.263 kWh` (Ctx_Median=`3.029`) | Temp=`6.10°C` | `Peak` | Weekend=`1` | Flags=`G|Z`

### 2. Unusual / Contextual Patterns
The chunk contains `33` extreme Z-score (`Z`) flags and `8` contextual high (`C+`) flags, with `0` contextual low (`C-`) flags. All `8` occurrences of the `C+` flag happened during `Off-Peak` tariffs at normally quiet hours, where consumption significantly exceeded the annual household-hour median (`Ctx_Median_kWh`). Notable examples include:
- `2024-11-03 03:00:00` | `H003` | `2.456 kWh` (Ctx_Median=`1.542 kWh`) | Temp=`3.86°C` | `Off-Peak` | Flags=`C+`
- `2024-11-07 23:00:00` | `H003` | `2.268 kWh` (Ctx_Median=`1.541 kWh`) | Temp=`8.89°C` | `Off-Peak` | Flags=`C+`
- `2024-11-10 07:00:00` | `H003` | `3.487 kWh` (Ctx_Median=`2.264 kWh`) | Temp=`4.28°C` | `Off-Peak` | Flags=`G|C+`

### 3. Preliminary Practical Takeaways
1. **Hypothesis (unmeasured end-use):** Peak evening consumption spikes up to `4.347 kWh` between hours `18` and `21` (comprising `100` Peak rows) may be driven by heavy space heating or appliance usage when temperatures drop to a minimum of `2.31°C`.
2. Off-peak anomalies (`8` `C+` rows) show night and early morning baseline surges—such as `2.456 kWh` at `03:00:00` (`Ctx_Median=1.542 kWh`)—suggesting overnight background loads or unmanaged cycles running outside of high-tariff hours.
### Chunk 12/12 (2024-12-08 19:00:00 to 2024-12-29 21:00:00, 28 rows, via gemini:gemini-3.5-flash-lite)
### Peak Usage & High-Spike Patterns
All 28 chunk rows belong exclusively to Household `H003` under `Peak` tariff type, spanning from `2024-12-08 19:00:00` to `2024-12-29 21:00:00`. Energy usage in the chunk has a mean of `3.477` kWh, median of `3.424` kWh, min of `3.184` kWh, and max of `3.997` kWh. Dominant hours are concentrated in the evening: hour `21` (`8` rows), hour `19` (`7` rows), hour `20` (`7` rows), and hour `18` (`6` rows). Weekends dominate with `24` rows (`Is_Weekend: 1`), compared to `4` weekday rows (`Is_Weekend: 0`). Temperatures range from `7.46`°C to `17.00`°C (mean `12.89`°C). All `28` rows are flagged as Global IQR outliers (`G`), with `5` rows also flagged with extreme Z-scores (`Z`). The top 3 highest kWh events are:
* `2024-12-15 19:00:00 | H003 | 3.997 kWh (Ctx_Median=3.004) | Temp=7.54C | Peak | Weekend=1 | Flags=G|Z`
* `2024-12-21 21:00:00 | H003 | 3.826 kWh (Ctx_Median=3.079) | Temp=13.88C | Peak | Weekend=1 | Flags=G|Z`
* `2024-12-15 18:00:00 | H003 | 3.817 kWh (Ctx_Median=3.032) | Temp=7.46C | Peak | Weekend=1 | Flags=G|Z`

### Unusual / Contextual Patterns
There are `0` contextual high (`C+`) and `0` contextual low (`C-`) flags. However, comparing all `28` outlier rows against their pre-computed `Ctx_Median_kWh` values shows that every single observed `Energy_kWh` (ranging from `3.184` to `3.997` kWh) exceeds its corresponding `Ctx_Median_kWh` (which ranges between `3.004` and `3.079` kWh). No off-peak tariff types are present in this chunk (`Tariff_Type: {'Peak': 28}`).

### Preliminary Practical Takeaways
1. **Hypothesis (unmeasured end-use):** Evening temperature drops correlate with peak consumption spikes, as observed on `2024-12-15 19:00:00` with a low temperature of `7.54`°C producing the chunk's maximum of `3.997` kWh (`Ctx_Median=3.004` kWh), potentially driven by residential heating loads.
2. Weekend evening hours (hours 18–21) account for `24` out of `28` outlier events, indicating that energy-saving measures for Household `H003` should target peak weekend evening routines where usage consistently exceeds seasonal median expectations by up to `0.993` kWh.
</details>
