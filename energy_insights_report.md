# EnergyNarrator — Chunked Outlier Insights Report

- **Provider(s) Used**: `gemini:gemini-3.5-flash-lite` (temperature=0.0, primary=`gemini:gemini-3.5-flash-lite`, fallback=`groq:openai/gpt-oss-120b`)
- **Outlier Source**: `synthetic_smart_energy_dataset.csv` via `find_outliers.py` (1238 unique outliers in 12 chunks of up to 110 rows)
- **Token Usage**: 94169 prompt + 14535 output = 108704 total tokens

---

## 1. Executive Summary
This report analyzes a smart-meter dataset comprising **26,352 total readings** captured hourly from **2024-01-01 00:00:00** to **2024-12-31 23:00:00**. Across the entire dataset, **1,238 unique outlier rows (4.70%)** were identified using a union of Global IQR, Z-Score, and Contextual detection methods. 

Key statistical boundaries and thresholds defining the dataset include:
* **Overall Energy Metrics:** Mean of **1.7380 kWh**, median of **1.5580 kWh**, standard deviation of **0.6493 kWh**, minimum of **0.3910 kWh**, and maximum of **4.7280 kWh**.
* **Global IQR Fences (1.5x IQR):** Values $< 0.1525 \text{ kWh}$ or $> 3.1645 \text{ kWh}$ captured **1,083 rows (4.11%)**.
* **Z-Score Thresholds ($|Z| > 3$):** Values $< -0.2101 \text{ kWh}$ or $> 3.6860 \text{ kWh}$ captured **280 rows (1.06%)**.
* **Contextual IQR Outliers:** **193 total rows (169 high C+, 24 low C-)** evaluated within specific Household ID + Hour pairs, of which **155 are contextual-only** (not captured by Global IQR).

Headline findings show that extreme high-energy consumption heavily concentrates in evening hours during Peak tariffs, particularly for Household `H003`, which accounts for **670 unique outliers** out of the 1,238 global total. Conversely, Global IQR outliers skew toward significantly colder weather (mean temperature of **8.83°C**) compared to non-outlier rows (mean temperature of **15.26°C**).

---

## 2. Peak Usage Patterns
Outlier events exhibit distinct temporal, tariff, and meteorological concentrations across the three monitored households:

* **Household Disparities:** 
  * **H001:** 8,784 rows, mean=1.685 kWh, median=1.511 kWh, max=4.134 kWh, Peak_mean=2.473 kWh, OffPeak_mean=1.477 kWh | **332 unique outliers** (G=276, Z=60, C=74).
  * **H002:** 8,784 rows, mean=1.631 kWh, median=1.465 kWh, max=4.285 kWh, Peak_mean=2.391 kWh, OffPeak_mean=1.430 kWh | **236 unique outliers** (G=179, Z=27, C=65).
  * **H003:** 8,784 rows, mean=1.898 kWh, median=1.697 kWh, max=4.728 kWh, Peak_mean=2.779 kWh, OffPeak_mean=1.667 kWh | **670 unique outliers** (G=628, Z=193, C=54).
* **Evening Hour Concentration:** Global IQR outliers are heavily concentrated in late-afternoon and evening hours: hour 7 (7 rows), hour 8 (13 rows), hour 9 (8 rows), hour 18 (268 rows), hour 19 (249 rows), hour 20 (260 rows), and hour 21 (278 rows).
* **Tariff Breakdown:** Out of 5,490 total Peak rows (mean=2.548 kWh, max=4.728 kWh), **1,055 rows** triggered Global IQR outliers (**97.4%** of all Global IQR outliers). Off-Peak rows totaled 20,862 (mean=1.525 kWh, max=3.830 kWh), contributing only **28 Global IQR outliers (2.6%)**.
* **Weekend vs. Weekday:** Weekdays (Is_Weekend=0) accounted for **463 unique outliers (37.4%)** and 431 Global IQR rows (39.8%). Weekends (Is_Weekend=1) accounted for **775 unique outliers (62.6%)** and 652 Global IQR rows (60.2%), with Z-scores $>3$ heavily skewed to weekends (**228 rows, 81.4%**).
* **Seasonal & Monthly Surges:** Global IQR outliers peaked during late summer and autumn months: January (16), February (13), March (46), April (28), May (14), June (22), July (73), August (168), September (230), October (236), November (166), and December (71).
* **Cold Temperature Relationship:** Global IQR outliers (n=1,083) experienced a mean temperature of **8.83°C** (min -0.10°C, max 30.49°C), whereas non-outlier rows (n=25,269) averaged **15.26°C**. Furthermore, **281 out of 1,083 Global IQR outliers (25.9%)** occurred when Temperature_C was $< 5.0^\circ\text{C}$.
* **Top Global Spikes:**
  * `2024-10-05 19:00:00` | H003 | **4.728 kWh** | Temp=3.80°C | Hum=77.18% | Weekend=1 | Peak | Flags=G|Z|C+
  * `2024-09-07 21:00:00` | H003 | **4.698 kWh** | Temp=1.55°C | Hum=84.18% | Weekend=1 | Peak | Flags=G|Z|C+
  * `2024-09-01 21:00:00` | H003 | **4.607 kWh** | Temp=2.98°C | Hum=83.45% | Weekend=1 | Peak | Flags=G|Z|C+
  * `2024-10-12 19:00:00` | H003 | **4.605 kWh** | Temp=1.06°C | Hum=77.99% | Weekend=1 | Peak | Flags=G|Z|C+
  * `2024-10-27 19:00:00` | H003 | **4.560 kWh** | Temp=3.40°C | Hum=75.48% | Weekend=1 | Peak | Flags=G|Z|C+

---

## 3. Unusual & Contextual Patterns
Contextual anomalies highlight unexpected deviations from baseline behavior within specific household-hour pairs:
* **Contextual-Only High Spikes (C+):** **149 out of 149 Off-Peak contextual outliers (96.1% of C-only)** occurred during Off-Peak hours, while only **6** occurred during Peak tariffs (3.9%). Contextual-only outliers span all hours, including late-night hour 23 (20 rows) and early-morning hours 0–9 (totaling 57 rows across hours 0 through 9).
* **Top Contextual-Only High Spikes (Off-Peak):**
  * `2024-09-28 07:00:00` | H002 | **3.094 kWh** (Ctx_Median=1.984) | Temp=2.25°C | Weekend=1 | Off-Peak | Flags=C+
  * `2024-09-22 09:00:00` | H001 | **3.077 kWh** (Ctx_Median=2.034) | Temp=5.45°C | Weekend=1 | Off-Peak | Flags=C+
  * `2024-10-27 09:00:00` | H001 | **3.051 kWh** (Ctx_Median=2.034) | Temp=2.15°C | Weekend=1 | Off-Peak | Flags=C+
  * `2024-09-01 08:00:00` | H001 | **3.045 kWh** (Ctx_Median=1.985) | Temp=5.58°C | Weekend=1 | Off-Peak | Flags=C+
  * `2024-09-14 08:00:00` | H001 | **3.045 kWh** (Ctx_Median=1.985) | Temp=0.51°C | Weekend=1 | Off-Peak | Flags=C+
* **Contextual Low Dips (C-):** **24 total low contextual dips** occurred when usage dropped significantly below the household's typical hourly median during mild or warm weather conditions.
* **Top Contextual Low Dips (C-):**
  * `2024-01-31 23:00:00` | H001 | **0.391 kWh** (Ctx_Median=1.345) | Temp=19.28°C | Weekend=0 | Off-Peak | Flags=C-
  * `2024-02-21 16:00:00` | H002 | **0.398 kWh** (Ctx_Median=1.294) | Temp=22.45°C | Weekend=0 | Off-Peak | Flags=C-
  * `2024-01-09 06:00:00` | H002 | **0.447 kWh** (Ctx_Median=1.289) | Temp=20.94°C | Weekend=0 | Off-Peak | Flags=C-
  * `2024-07-01 06:00:00` | H001 | **0.460 kWh** (Ctx_Median=1.361) | Temp=13.39°C | Weekend=0 | Off-Peak | Flags=C-
  * `2024-03-26 17:00:00` | H002 | **0.474 kWh** (Ctx_Median=1.327) | Temp=22.01°C | Weekend=0 | Peak | Flags=C+ / C- (Logged as C-) | Tariff=Peak

---

## 4. Practical Insights & Energy-Saving Recommendations
1. **Target Weekend Evening Peak Loads for H003**
   - **Action:** Implement load-shifting or timer controls for heavy appliances and heating equipment during weekend evenings for Household `H003`.
   - **Supporting Numbers:** Household `H003` generated **670 unique outliers**, with weekend spikes reaching a maximum of **4.728 kWh** on `2024-10-05 19:00:00` (`Temp=3.80°C`, Peak tariff).
   - **Hypothesis / Rationale:** **Hypothesis (unmeasured end-use):** Heavy residential occupancy and simultaneous appliance or space-heating use during cold weekend evenings drive these extreme spikes between hours 18 and 21.

2. **Mitigate Cold-Weather Heating Spikes Across All Households**
   - **Action:** Pre-heat living spaces earlier in the day or adjust thermostat setpoints downward during Peak hours (18:00–21:00) when outdoor temperatures drop below **5.0°C**.
   - **Supporting Numbers:** **281 out of 1,083 Global IQR outliers (25.9%)** occurred when temperature was $< 5.0^\circ\text{C}$, and Global IQR outliers averaged **8.83°C** compared to **15.26°C** for non-outliers. A representative event is `2024-09-07 21:00:00` at **4.698 kWh** and **1.55°C** for `H003`.
   - **Hypothesis / Rationale:** **Hypothesis (unmeasured end-use):** Resistance electric space heating systems activate heavily during cold evening hours, coinciding with high-tariff windows.

3. **Audit Off-Peak Morning and Nighttime Anomalies (C+ Highs)**
   - **Action:** Investigate automated appliances, thermal storage units, or standby equipment operating during early morning (hours 0–9) and late night (hour 23) in Off-Peak tariff windows.
   - **Supporting Numbers:** Off-peak hours recorded **149 contextual-only high outliers (96.1% of C-only)**, such as `2024-09-28 07:00:00` for `H002` reaching **3.094 kWh** (Ctx_Median=1.984 kWh) at **2.25°C**.
   - **Hypothesis / Rationale:** **Hypothesis (unmeasured end-use):** Unmanaged water heating cycles, EV charging, or continuous base-load equipment running outside standard peak hours elevate baseline consumption.

4. **Address Household `H001` Evening Load Clustering**
   - **Action:** Establish energy reduction protocols for `H001` during the 18:00–21:00 window, particularly on weekends.
   - **Supporting Numbers:** `H001` registered **332 unique outliers**, with top spikes reaching **4.134 kWh** on `2024-09-21 18:00:00` (`Temp=2.81°C`, Peak tariff).
   - **Hypothesis / Rationale:** **Hypothesis (unmeasured end-use):** Evening domestic cooking and climate control routines overlap during high-tariff periods.

5. **Examine Household `H002` Seasonal Surge Patterns**
   - **Action:** Review heating and appliance schedules for `H002` during autumn transition months (September through November).
   - **Supporting Numbers:** `H002` recorded **236 unique outliers**, including high spikes such as `2024-09-15 19:00:00` at **4.092 kWh** (`Temp=0.41°C`, Peak Weekend).
   - **Hypothesis / Rationale:** **Hypothesis (unmeasured end-use):** Early autumn temperature drops trigger premature or aggressive use of auxiliary electric heating.

6. **Investigate Unexpected Low Dips (C-) for Baseline Verification**
   - **Action:** Inspect smart meter logging integrity or holiday vacancy power draws during anomalous low-consumption dips.
   - **Supporting Numbers:** **24 contextual low dips (C-)** were identified, such as `2024-01-31 23:00:00` for `H001` dropping to **0.391 kWh** (Ctx_Median=1.345 kWh) during **19.28°C** weather.
   - **Hypothesis / Rationale:** **Hypothesis (unmeasured end-use):** Extended property vacancies or temporary shutdowns of base-load appliances result in unusually low baseline energy use.

---

## 5. Data Limitations & Measurement Notes
* **No Appliance Sub-Metering:** The dataset records whole-house aggregate energy consumption (`Energy_kWh`). Specific appliance contributions (e.g., HVAC, water heaters, kitchen appliances) are unmeasured; all end-use attributions are strictly labeled as hypotheses.
* **No Billing or Rate Tables:** The dataset specifies tariff categories (`Peak` and `Off-Peak`) but contains no monetary currency values, electricity pricing ($/kWh), or tariff rate structures. Financial cost impacts cannot be calculated directly.
* **Contextual Outlier Dependency:** Contextual outliers rely entirely on pre-computed hourly medians (`Ctx_Median_kWh`) grouped by `Household_ID` and `Hour`. Variations outside these grouped baselines define the contextual thresholds.

---

## Rule-Based Ground-Truth Verification
- Timestamps cited in report: 19 total -> 17 verified in outlier rows, 2 verified in full dataset bounds, 0 unmatched.
- Household IDs cited: ['H001', 'H002', 'H003'] (unexpected: none).
- 3-decimal kWh values cited: 34 total, 34 match exact dataset Energy_kWh readings (others reflect computed means/medians/bounds from DATASET_SUMMARY).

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
The chunk contains 110 outlier rows for Household ID `H001` spanning from `2024-01-11 01:00:00` to `2024-09-07 18:00:00`. Energy usage averages 3.107 kWh (min 0.391 kWh, max 4.038 kWh, median 3.316 kWh). Peak tariff events dominate with 90 occurrences alongside 20 Off-Peak, and 86 weekend records versus 24 weekdays. Dominant hours concentrate in the evening: hour 20 has 26 rows, hour 19 has 23, hour 21 has 21, and hour 18 has 20. Temperatures range from -0.80°C to 30.49°C (mean 12.04°C). The highest kWh event occurred on `2024-08-17 18:00:00` at `4.038 kWh` (Ctx_Median=2.712) during a Peak tariff on a Weekend (1) at Temp=5.49°C with Flags=G|Z|C+. Other top spikes include `2024-09-01 20:00:00` (`3.960 kWh`, Ctx_Median=2.708, Temp=6.77°C) and `2024-08-31 21:00:00` (`3.956 kWh`, Ctx_Median=2.707, Temp=6.74°C).

**Unusual / Contextual Patterns**
The chunk records 9 contextual low dips (C-) and 12 contextual highs (C+). The lowest C- dip occurred on `2024-01-31 23:00:00` at `0.391 kWh` (Ctx_Median=1.345, Temp=19.28°C, Off-Peak). Another low dip is `2024-07-01 06:00:00` at `0.460 kWh` (Ctx_Median=1.361, Temp=13.39°C, Off-Peak). Notable C+ highs at unusual hours include `2024-08-02 14:00:00` (`2.197 kWh`, Ctx_Median=1.394, Temp=5.62°C) and `2024-08-31 00:00:00` (`2.066 kWh`, Ctx_Median=1.341, Temp=-0.80°C).

**Preliminary Practical Takeaways**
1. **Hypothesis (unmeasured end-use):** Heavy evening heating or appliance loads drive Peak usage, as evidenced by 90 Peak outlier rows peaking heavily between hours 18 (20 rows) and 21 (21 rows) during cold temperatures (e.g., `2024-08-17 18:00:00` at `4.038 kWh` and Temp=5.49°C).
2. Off-peak anomalies show unexpected baseline variations, such as early morning C+ spikes on weekends (e.g., `2024-08-03 05:00:00` at `2.410 kWh` vs Ctx_Median=1.373).
### Chunk 2/12 (2024-09-07 19:00:00 to 2024-10-15 18:00:00, 110 rows, via gemini:gemini-3.5-flash-lite)
### 1. Peak Usage & High-Spike Patterns
The chunk contains **110** total outlier rows for household **H001** between **2024-09-07 19:00:00** and **2024-10-15 18:00:00**. Energy consumption ranges from a min of **2.090 kWh** to a max of **4.134 kWh** (mean **3.318 kWh**, median **3.383 kWh**). Temperatures span from **0.28°C** to **8.76°C** (mean **4.29°C**). Dominant outlier hours are concentrated in the evening: **20** (**24** rows), **19** (**22** rows), **18** (**22** rows), and **21** (**18** rows). Peak tariffs account for **87** rows and Off-Peak for **23**, while **68** rows occurred on weekends (`Is_Weekend: 1`) and **42** on weekdays (`Is_Weekend: 0`). Flag counts show **90** Global (`G`), **31** Z-Score (`Z`), and **29** Contextual High (`C+`) flags. 

The top 3 highest kWh events all occurred during **Peak** tariff and **Weekend=1** conditions:
* **2024-09-21 18:00:00** | **4.134 kWh** (Ctx_Median=2.712) | Temp=2.81°C | Flags=G|Z|C+
* **2024-10-06 20:00:00** | **4.087 kWh** (Ctx_Median=2.708) | Temp=1.48°C | Flags=G|Z
* **2024-10-05 20:00:00** | **4.076 kWh** (Ctx_Median=2.708) | Temp=4.03°C | Flags=G|Z

### 2. Unusual / Contextual Patterns
There are **0** contextual low (`C-`) dips and **29** contextual high (`C+`) flags, frequently appearing during Off-Peak hours or low-baseline times when consumption significantly exceeded the normal median (`Ctx_Median_kWh`). Notable examples include:
* **2024-09-07 23:00:00**: **2.219 kWh** (Ctx_Median=1.345) | Off-Peak | Flags=C+
* **2024-09-14 08:00:00**: **3.045 kWh** (Ctx_Median=1.985) | Off-Peak | Flags=C+
* **2024-09-14 12:00:00**: **2.179 kWh** (Ctx_Median=1.369) | Off-Peak | Flags=C+
* **2024-09-21 17:00:00**: **2.349 kWh** (Ctx_Median=1.369) | Peak | Flags=C+

### 3. Preliminary Practical Takeaways
1. **Hypothesis (unmeasured end-use):** Heavy evening spikes between hours 18 and 21 (totalling **86** of the **110** chunk rows) during low outdoor temperatures (mean **4.29°C**, down to **0.28°C**) strongly suggest supplemental electric space heating or intensive cooking loads overlapping during Peak tariffs (**87** rows).
2. Off-peak anomalies like **2024-09-07 23:00:00** (**2.219 kWh** vs **1.345 kWh** Ctx_Median) indicate that off-peak baseline usage occasionally runs elevated by up to **0.874 kWh**, pointing to unmeasured overnight or midday appliance cycles.
### Chunk 3/12 (2024-10-15 19:00:00 to 2024-12-15 19:00:00, 110 rows, via gemini:gemini-3.5-flash-lite)
### 1. Peak Usage & High-Spike Patterns
Chunk 3 spans from `2024-10-15 19:00:00` to `2024-12-15 19:00:00` for household `H001` (110 rows total). Energy usage ranges from a minimum of `2.110 kWh` to a maximum of `4.117 kWh`, with a mean of `3.278 kWh` and a median of `3.340 kWh`. The top 3 highest kWh events all occurred during `Peak` tariff weekends (`Is_Weekend: 1`):
* `2024-10-20 21:00:00 | H001 | 4.117 kWh (Ctx_Median=2.707) | Temp=2.92C | Peak | Weekend=1 | Flags=G|Z|C+`
* `2024-11-03 19:00:00 | H001 | 4.110 kWh (Ctx_Median=2.699) | Temp=5.36C | Peak | Weekend=1 | Flags=G|Z|C+`
* `2024-10-19 21:00:00 | H001 | 4.015 kWh (Ctx_Median=2.707) | Temp=7.03C | Peak | Weekend=1 | Flags=G|Z|C+`

Dominant hours are concentrated in the evening (`18:00` to `21:00` account for 91 events), driven by `91` Peak tariff records and `78` weekend records. Temperatures across the chunk range from `2.03C` to `13.05C` (mean `6.44C`).

### 2. Unusual / Contextual Patterns
The chunk contains `19` `Off-Peak` rows flagged as contextual highs (`C+`), where consumption significantly exceeds normal hourly medians (`Ctx_Median_kWh`). For example, on `2024-10-19 03:00:00`, energy spiked to `2.198 kWh` compared to a normal median of `1.341 kWh` (`Flags=C+`, `Temp=5.48C`, `Off-Peak`, `Weekend=1`). Similarly, on `2024-10-26 03:00:00`, consumption reached `2.110 kWh` against a median of `1.341 kWh` (`Flags=C+`, `Temp=4.85C`, `Off-Peak`, `Weekend=1`). There are `0` contextual low (`C-`) flags.

### 3. Practical Takeaways
1. **Evening Peak Concentration:** `82.7%` of peak events (`91` out of `110` total rows) occur under `Peak` tariffs between hours `18` and `21`. **Hypothesis (unmeasured end-use):** Heavy space-heating or simultaneous evening cooking/appliances during cooler temperatures (mean `6.44C`) drives these spikes.
2. **Off-Peak Baseline Anomalies:** There are `19` Off-Peak outlier rows (all flagged `C+`), such as `2024-10-27 01:00:00` at `2.288 kWh` (median `1.372 kWh`). **Hypothesis (unmeasured end-use):** Overnight thermal storage heating or unmanaged nighttime appliance cycles are elevating baselines during low-tariff hours.
### Chunk 4/12 (2024-01-03 12:00:00 to 2024-12-24 21:00:00, 110 rows, via gemini:gemini-3.5-flash-lite)
### 1. Peak Usage & High-Spike Patterns
The chunk contains **110 total rows**, spanning from **2024-01-03 12:00:00 to 2024-12-24 21:00:00** across households **{'H002': 108, 'H001': 2}**. High-energy spikes are heavily concentrated during **Peak** tariffs (**78** out of 110 rows) and **Weekends** (**79** out of 110 rows). Dominant hours occur during the evening, led by hour **18** (**24** rows), **21** (**21** rows), and **20** (**17** rows), with temperatures ranging from a min of **-0.10°C** to a max of **26.36°C** (mean **8.51°C**). Energy values range from a min of **0.398 kWh** to a max of **4.092 kWh** (mean **2.899 kWh**, median **3.285 kWh**). The highest recorded event is **2024-09-15 19:00:00 | H002 | 4.092 kWh** (Ctx_Median=2.595) at **0.41°C** on a Peak Weekend (`Flags=G|Z|C+`), followed by **2024-09-07 18:00:00 | H002 | 3.893 kWh** (Ctx_Median=2.635) at **3.83°C** (`Flags=G|Z`), and **2024-08-17 19:00:00 | H002 | 3.813 kWh** (Ctx_Median=2.595) at **4.97°C** (`Flags=G|Z|C+`).

### 2. Unusual / Contextual Patterns
The dataset logs **32 Off-Peak** rows, featuring **24** contextual high flags (**C+**) and **11** contextual low flags (**C-**). Notable low dips include **2024-02-21 16:00:00 | H002 | 0.398 kWh** (Ctx_Median=1.294) at **22.45°C** under an Off-Peak tariff (`Flags=C-`), and **2024-01-09 06:00:00 | H002 | 0.447 kWh** (Ctx_Median=1.289) at **20.94°C** (`Flags=C-`). Conversely, off-peak hours experience elevated consumption anomalies, such as **2024-09-01 08:00:00 | H002 | 2.853 kWh** (Ctx_Median=1.956) at **4.66°C** (`Flags=C+`).

### 3. Preliminary Practical Takeaways
1. **Hypothesis (unmeasured end-use):** Peak evening spikes (hours 18–21) coinciding with cold temperatures (e.g., **-0.10°C** on **2024-09-12 18:00:00** with **3.532 kWh**) strongly suggest heavy electric space heating usage during high-tariff windows.
2. Weekend usage represents **71.8%** of all chunk outliers (**79/110** rows), indicating that household energy mitigation strategies should prioritize weekend load-shifting away from Peak tariff hours.
### Chunk 5/12 (2024-09-21 19:00:00 to 2024-11-23 18:00:00, 110 rows, via gemini:gemini-3.5-flash-lite)
**1. Peak Usage & High-Spike Patterns**
The chunk spans 2024-09-21 to 2024-11-23 for Household H002, recording 110 outlier rows with a mean of 3.237 kWh, median of 3.336 kWh, and maximum of 4.285 kWh. Peak tariffs dominate with 90 events, while weekends account for 86 out of 110 rows. Dominant hours are concentrated in the evening: hour 21 (24 events), hour 20 (23 events), and hour 18 (23 events). Temperatures range from 0.09°C to 10.49°C (mean 5.06°C). The highest spike occurs on `2024-09-22 21:00:00 | H002 | 4.285 kWh | Temp=1.99C | Peak | Weekend=1 | Flags=G|Z|C+` (Ctx_Median=2.609), followed by `2024-10-12 21:00:00 | H002 | 4.167 kWh | Temp=2.33C | Peak | Weekend=1 | Flags=G|Z|C+` (Ctx_Median=2.609) and `2024-10-05 21:00:00 | H002 | 3.967 kWh | Temp=4.49C | Peak | Weekend=1 | Flags=G|Z` (Ctx_Median=2.609).

**2. Unusual / Contextual Patterns**
There are 29 contextual high (`C+`) events and 0 contextual low (`C-`) events. Off-peak outliers total 20 events, featuring unusual daytime and early morning spikes. For example, `2024-09-22 05:00:00 | H002 | 2.059 kWh | Temp=4.62C | Off-Peak | Flags=C+` exceeds its Ctx_Median of 1.303 kWh, and `2024-11-03 11:00:00 | H002 | 2.174 kWh | Temp=6.35C | Off-Peak | Flags=C+` exceeds its Ctx_Median of 1.319 kWh.

**3. Preliminary Practical Takeaways**
* **Hypothesis (unmeasured end-use):** Evening spikes during hours 18–21 under low temperatures (e.g., 0.09°C at 2024-09-21 21:00:00) suggest heavy heating or appliance loads driving consumption above normal seasonal baselines.
* Off-peak high flags (e.g., 20 events) indicate unexpected baseline activity during lower-cost hours, such as `2024-10-05 00:00:00 | H002 | 2.277 kWh` (Ctx_Median=1.322 kWh).
### Chunk 6/12 (2024-01-04 18:00:00 to 2024-12-28 19:00:00, 110 rows, via gemini:gemini-3.5-flash-lite)
### 1. Peak Usage & High-Spike Patterns
The chunk contains 110 outlier rows across households H003 (92 rows) and H002 (18 rows), spanning from 2024-01-04 18:00:00 to 2024-12-28 19:00:00. Energy usage averaged 3.280 kWh (median 3.322 kWh, max 4.129 kWh). Peak tariff events dominated with 105 occurrences, alongside 96 weekend instances versus 14 weekdays. Dominant hours were concentrated in the evening: hour 18 (29 rows), hour 21 (29 rows), hour 20 (25 rows), and hour 19 (22 rows). Temperatures ranged from 6.15°C to 29.44°C (mean 21.36°C). The highest recorded spike was row `2024-04-21 21:00:00 | H003 | 4.129 kWh (Ctx_Median=3.079) | Temp=26.59C | Peak | Weekend=1 | Flags=G|Z`, followed by `2024-03-10 20:00:00 | H003 | 3.777 kWh (Ctx_Median=3.029) | Temp=27.08C | Peak | Weekend=1 | Flags=G|Z` and `2024-03-24 18:00:00 | H003 | 3.766 kWh (Ctx_Median=3.032) | Temp=25.52C | Peak | Weekend=1 | Flags=G|Z`.

### 2. Unusual / Contextual Patterns
The chunk captured 5 Off-Peak occurrences, including 2 contextual highs (C+) and 3 contextual low dips (C-). Contextual highs included `2024-12-14 23:00:00 | H002 | 2.106 kWh | Ctx_Median=1.306` and `2024-04-07 23:00:00 | H003 | 2.347 kWh | Ctx_Median=1.541`. The lowest C- dips were `2024-02-05 16:00:00 | H003 | 0.620 kWh | Ctx_Median=1.513` at 18.16°C and `2024-02-19 04:00:00 | H003 | 0.688 kWh | Ctx_Median=1.510` at 20.04°C.

### 3. Preliminary Practical Takeaways
1. **Weekend Evening Load Concentration:** 87.27% of outlier events (96 out of 110) occurred on weekends, heavily clustered between hours 18 and 21. *Hypothesis (unmeasured end-use):* This pattern suggests heavy weekend residential activity or climate control usage during early evening hours.
2. **Off-Peak Behavioral Anomalies:** While 95.45% of rows (105 of 110) occurred under Peak tariffs, off-peak hours exhibited notable variance, such as unexpected high usage reaching 2.347 kWh on `2024-04-07 23:00:00` (exceeding its 1.541 kWh Ctx_Median) and severe drops down to 0.620 kWh on `2024-02-05 16:00:00`.
### Chunk 7/12 (2024-05-18 21:00:00 to 2024-08-12 20:00:00, 110 rows, via gemini:gemini-3.5-flash-lite)
### 1. Peak Usage & High-Spike Patterns
Chunk 7 contains 110 outlier rows for household **H003** spanning **2024-05-18 21:00:00 to 2024-08-12 20:00:00**. Energy consumption averages **3.431 kWh** (median **3.417 kWh**, ranging from **0.681 to 4.125 kWh**). Temperatures span **6.23°C to 26.48°C** (mean **12.08°C**). Outliers concentrate heavily during **Peak** tariff (105 events) versus **Off-Peak** (5 events), and on **Weekends** (74 events) versus **Weekdays** (36 events). Dominant hours occur in the evening: hour 21 (30 events), hour 19 (27 events), hour 20 (24 events), and hour 18 (24 events). The top 3 highest kWh rows are:
- `2024-08-10 21:00:00` | H003 | **4.125 kWh** (Ctx_Median=**3.079**) | Temp=**7.05°C** | Peak | Weekend=1 | Flags=G|Z
- `2024-08-03 21:00:00` | H003 | **4.085 kWh** (Ctx_Median=**3.079**) | Temp=**6.55°C** | Peak | Weekend=1 | Flags=G|Z
- `2024-07-07 18:00:00` | H003 | **4.017 kWh** (Ctx_Median=**3.032**) | Temp=**12.82°C** | Peak | Weekend=1 | Flags=G|Z

### 2. Unusual / Contextual Patterns
Flag distributions show 106 Global (G), 20 Extreme Z-Score (Z), 3 Contextual High (C+), and 1 Contextual Low (C-). The single contextual low dip (`C-`) occurred at `2024-06-05 06:00:00` with **0.681 kWh** against a Ctx_Median of **1.527 kWh** at **20.98°C** (Off-Peak). Contextual high (`C+`) events occurred during off-peak hours, such as `2024-07-21 06:00:00` (**2.385 kWh**, Ctx_Median=**1.527 kWh**), `2024-07-27 23:00:00` (**2.394 kWh**, Ctx_Median=**1.541 kWh**), and `2024-08-03 03:00:00` (**2.494 kWh**, Ctx_Median=**1.542 kWh**).

### 3. Preliminary Practical Takeaways
- **Observation:** Peak evening usage (hours 18–21) drives 105 out of 110 outlier events, frequently exceeding contextual baselines (e.g., `2024-08-10 21:00:00` at **4.125 kWh** vs **3.079 kWh** median). **Hypothesis (unmeasured end-use):** Heavy space-heating or high-draw appliance use during cold evening temperatures (down to **6.23°C** on `2024-08-03`).
- **Observation:** Off-peak hours occasionally register significant spikes flagged as `C+` (e.g., **2.494 kWh** at 03:00 on `2024-08-03` vs **1.542 kWh** median). **Hypothesis (unmeasured end-use):** Automated night-cycle appliances or thermal storage systems operating outside normal baselines.
### Chunk 8/12 (2024-08-12 21:00:00 to 2024-09-11 20:00:00, 110 rows, via gemini:gemini-3.5-flash-lite)
### 1. Peak Usage & High-Spike Patterns
Chunk 8 covers 110 outlier rows for household **H003** from **2024-08-12 21:00:00 to 2024-09-11 20:00:00**, with temperatures ranging from a min of **1.39°C** to a max of **12.08°C** (mean **6.18°C**). Energy usage spans from **2.321 kWh** to **4.698 kWh** (mean **3.528 kWh**, median **3.477 kWh**). Dominant outlier hours are concentrated in the evening: **21:00** (26 times), **19:00** (25 times), **18:00** (23 times), and **20:00** (23 times). Tariff distribution shows **97 Peak** and **13 Off-Peak** events, with **66 Weekdays** (Is_Weekend=0) and **44 Weekends** (Is_Weekend=1). Flag counts include **100 G**, **40 Z**, and **12 C+**. The top 3 highest kWh events all occurred during **Peak** tariffs on **Weekends**:
- `2024-09-07 21:00:00 | H003 | 4.698 kWh | Temp=1.55C | Peak | Weekend=1 | Flags=G|Z|C+` (Ctx_Median=3.079)
- `2024-09-01 21:00:00 | H003 | 4.607 kWh | Temp=2.98C | Peak | Weekend=1 | Flags=G|Z|C+` (Ctx_Median=3.079)
- `2024-09-07 18:00:00 | H003 | 4.309 kWh | Temp=2.44C | Peak | Weekend=1 | Flags=G|Z` (Ctx_Median=3.032)

### 2. Unusual / Contextual Patterns
There are **12 C+** contextual high flags and **0 C-** flags. Off-peak outliers occur at unusual hours (e.g., mid-day and early morning), significantly exceeding their normal baseline medians:
- `2024-08-17 15:00:00 | H003 | 2.333 kWh | Temp=7.42C | Off-Peak | Weekend=1 | Flags=C+` (Ctx_Median=1.546)
- `2024-08-22 22:00:00 | H003 | 2.469 kWh | Temp=6.35C | Off-Peak | Weekend=0 | Flags=C+` (Ctx_Median=1.512)
- `2024-08-24 04:00:00 | H003 | 2.475 kWh | Temp=5.24C | Off-Peak | Weekend=1 | Flags=C+` (Ctx_Median=1.510)

### 3. Preliminary Practical Takeaways
1. **Hypothesis (unmeasured end-use):** Peak evening spikes (reaching up to **4.698 kWh** at **21:00** when temperatures drop to **1.55°C**) strongly correlate with heavy heating loads or simultaneous appliance use during cold evening hours.
2. Off-peak anomalies (`C+` flags, such as **2.475 kWh** at `2024-08-24 04:00:00` versus a contextual median of **1.510 kWh**) indicate atypical nighttime energy consumption well above normal baseline expectations.
### Chunk 9/12 (2024-09-11 21:00:00 to 2024-10-07 18:00:00, 110 rows, via gemini:gemini-3.5-flash-lite)
**Peak Usage & High-Spike Patterns**
Chunk 9 spans from 2024-09-11 21:00:00 to 2024-10-07 18:00:00 for Household `H003` across 110 outlier rows. Energy consumption ranges from a minimum of `2.303 kWh` to a maximum of `4.728 kWh`, with a mean of `3.638 kWh` and median of `3.657 kWh`. Temperatures range from `-0.20°C` to `10.19°C` (mean `4.75°C`). Dominant outlier hours are concentrated in the evening: hour 21 (`25` rows), hour 18 (`24` rows), hour 20 (`24` rows), and hour 19 (`23` rows). Peak tariff rows account for `96` events, while Off-Peak accounts for `14`. Weekdays represent `64` events and weekends `46`. The top 3 highest kWh rows are:
- `2024-10-05 19:00:00 | H003 | 4.728 kWh (Ctx_Median=3.004) | Temp=3.80C | Peak | Weekend=1 | Flags=G|Z|C+`
- `2024-10-05 18:00:00 | H003 | 4.513 kWh (Ctx_Median=3.032) | Temp=1.02C | Peak | Weekend=1 | Flags=G|Z|C+`
- `2024-09-15 20:00:00 | H003 | 4.512 kWh (Ctx_Median=3.029) | Temp=2.99C | Peak | Weekend=1 | Flags=G|Z|C+`

**Unusual / Contextual Patterns**
There are `13` contextual high (`C+`) flags and `0` contextual low (`C-`) flags. Off-peak outliers feature notable contextual highs well above their annual hour medians, such as:
- `2024-09-22 07:00:00 | H003 | 3.773 kWh (Ctx_Median=2.264) | Temp=1.35C | Off-Peak | Weekend=1 | Flags=G|Z|C+`
- `2024-10-05 09:00:00 | H003 | 3.830 kWh (Ctx_Median=2.289) | Temp=0.11C | Off-Peak | Weekend=1 | Flags=G|Z|C+`
- `2024-09-21 23:00:00 | H003 | 2.481 kWh (Ctx_Median=1.541) | Temp=1.75C | Off-Peak | Weekend=1 | Flags=C+`

**Preliminary Practical Takeaways**
1. **Hypothesis (unmeasured end-use):** Evening peak spikes (e.g., up to `4.728 kWh` at `2024-10-05 19:00:00`) heavily coincide with low ambient temperatures (down to `-0.20°C` in chunk), suggesting heavy residential heating loads during hours 18-21.
2. Off-peak anomalies like `3.830 kWh` at `2024-10-05 09:00:00` significantly exceed the normal median (`Ctx_Median=2.289 kWh`), indicating unusual morning energy usage during cold weather (`0.11°C`).
### Chunk 10/12 (2024-10-07 19:00:00 to 2024-11-02 08:00:00, 110 rows, via gemini:gemini-3.5-flash-lite)
### 1. Peak Usage & High-Spike Patterns
Chunk 10 contains 110 outlier rows exclusively for household **H003**, spanning from `2024-10-07 19:00:00` to `2024-11-02 08:00:00`. Energy usage averages 3.541 kWh (median 3.540 kWh, min 2.324 kWh, max 4.605 kWh). Temperatures range from a minimum of 0.22°C to a maximum of 10.61°C (mean 5.08°C). The majority of outlier events occur during **Peak** tariff (94 rows) versus **Off-Peak** (16 rows), and on weekdays (`Is_Weekend: 0`) with 70 rows compared to weekends (`Is_Weekend: 1`) with 40 rows. Dominant hours are concentrated in the evening: hour 19 (26 rows), hour 21 (25 rows), hour 20 (22 rows), and hour 18 (20 rows). The top three highest kWh spikes are:
* `2024-10-12 19:00:00 | H003 | 4.605 kWh (Ctx_Median=3.004) | Temp=1.06C | Peak | Weekend=1 | Flags=G|Z|C+`
* `2024-10-27 19:00:00 | H003 | 4.560 kWh (Ctx_Median=3.004) | Temp=3.40C | Peak | Weekend=1 | Flags=G|Z|C+`
* `2024-10-12 18:00:00 | H003 | 4.521 kWh (Ctx_Median=3.032) | Temp=3.56C | Peak | Weekend=1 | Flags=G|Z|C+`

### 2. Unusual / Contextual Patterns
There are 13 contextual high flags (`C+`) representing spikes above normal upper IQR fences at unexpected hours, with **0** contextual low flags (`C-`). Notable off-peak or daytime `C+` anomalies include:
* `2024-10-12 06:00:00 | H003 | 2.525 kWh (Ctx_Median=1.527) | Off-Peak | Flags=C+`
* `2024-10-13 04:00:00 | H003 | 2.430 kWh (Ctx_Median=1.510) | Off-Peak | Flags=C+`
* `2024-10-20 12:00:00 | H003 | 2.606 kWh (Ctx_Median=1.519) | Off-Peak | Flags=C+`
* `2024-10-26 00:00:00 | H003 | 2.428 kWh (Ctx_Median=1.530) | Off-Peak | Flags=C+`
* `2024-10-31 16:00:00 | H003 | 2.530 kWh (Ctx_Median=1.513) | Off-Peak | Flags=C+`

### 3. Preliminary Practical Takeaways
* **Observation:** Outlier events heavily cluster between hours 18 and 21 (93 out of 110 rows), aligning with lower outdoor temperatures (mean 5.08°C). **Hypothesis (unmeasured end-use):** Increased evening heating loads or appliance usage driven by dropping ambient temperatures.
* **Observation:** 13 contextual high (`C+`) events exceed normal household baselines during off-peak or non-evening hours (e.g., 04:00 to 12:00), such as `2024-10-13 04:00:00` at 2.430 kWh against a 1.510 kWh median. **Hypothesis (unmeasured end-use):** Off-peak heavy appliance cycles or background thermal maintenance operating outside standard peak windows.
### Chunk 11/12 (2024-11-02 18:00:00 to 2024-12-08 18:00:00, 110 rows, via gemini:gemini-3.5-flash-lite)
### 1. Peak Usage & High-Spike Patterns
Chunk 11 contains **110 rows** exclusively for household **H003** from **2024-11-02 18:00:00 to 2024-12-08 18:00:00**. Energy consumption averaged **3.490 kWh** (median **3.466 kWh**, ranging from **2.268 to 4.347 kWh**) under temperatures between **2.31°C and 13.84°C** (mean **8.06°C**). Outliers heavily concentrated under **Peak** tariffs (**100 rows**) versus **Off-Peak** (**10 rows**), and were evenly split between weekdays (**56 rows**, `Is_Weekend: 0`) and weekends (**54 rows**, `Is_Weekend: 1`). Dominant hours occurred during evening peaks: hour 18 (**28 rows**), hour 21 (**27 rows**), hour 20 (**23 rows**), and hour 19 (**22 rows**). The highest kWh events all occurred during hour 20 on weekends under `G|Z` flags:
* `2024-11-03 20:00:00` | H003 | **4.347 kWh** (Ctx_Median=3.029) | Temp=6.73°C | Peak | Weekend=1
* `2024-11-02 20:00:00` | H003 | **4.302 kWh** (Ctx_Median=3.029) | Temp=4.85°C | Peak | Weekend=1
* `2024-11-24 20:00:00` | H003 | **4.263 kWh** (Ctx_Median=3.029) | Temp=6.10°C | Peak | Weekend=1

### 2. Unusual / Contextual Patterns
The chunk registered **8 C+ contextual high flags** and **0 C- contextual low flags**, with **103 Global IQR ('G')** and **33 Extreme Z-Score ('Z')** flags. Contextual highs (`C+`) captured anomalous spikes during off-peak hours where consumption exceeded normal seasonal expectations:
* `2024-11-03 03:00:00` | H003 | **2.456 kWh** (Ctx_Median=1.542) | Off-Peak | Flags=C+
* `2024-11-07 23:00:00` | H003 | **2.268 kWh** (Ctx_Median=1.541) | Off-Peak | Flags=C+
* `2024-11-09 05:00:00` | H003 | **2.469 kWh** (Ctx_Median=1.536) | Off-Peak | Flags=C+
* `2024-11-16 23:00:00` | H003 | **2.337 kWh** (Ctx_Median=1.541) | Off-Peak | Flags=C+
* `2024-11-23 11:00:00` | H003 | **2.435 kWh** (Ctx_Median=1.534) | Off-Peak | Flags=C+

### 3. Preliminary Practical Takeaways
1. **Hypothesis (unmeasured end-use):** Heavy evening clustering (70.9% of rows occurring across hours 18–21) combined with lower temperatures (down to **2.31°C**) suggests increased space heating or evening domestic routines driving peak loads above seasonal medians (e.g., reaching **4.347 kWh** at **6.73°C**).
2. Off-peak anomalies (`C+` flags) show high baseline draws during nighttime/morning hours (e.g., **2.469 kWh** at 05:00 on `2024-11-09` vs. a Ctx_Median of **1.536 kWh**), indicating potential overnight base-load deviations worth auditing.
### Chunk 12/12 (2024-12-08 19:00:00 to 2024-12-29 21:00:00, 28 rows, via gemini:gemini-3.5-flash-lite)
### 1. Peak Usage & High-Spike Patterns
All 28 outlier events in this chunk belong to household `H003` under `Peak` tariff type, spanning from `2024-12-08 19:00:00` to `2024-12-29 21:00:00`. Energy usage ranges from a min of `3.184 kWh` to a max of `3.997 kWh` (mean: `3.477 kWh`, median: `3.424 kWh`). The majority occur on weekends (`24` out of `28` rows, `85.7%`), with only `4` rows on weekdays. Dominant hours are heavily concentrated in the evening: hour `21` (`8` events), hour `19` (`7` events), hour `20` (`7` events), and hour `18` (`6` events). Temperatures during these spikes range from `7.46°C` to `17.00°C` (mean: `12.89°C`). The top 3 highest kWh rows are:
- `2024-12-15 19:00:00` | `H003` | `3.997 kWh` (Ctx_Median=`3.004`) | Temp=`7.54°C` | `Peak` | Weekend=`1` | Flags=`G|Z`
- `2024-12-21 21:00:00` | `H003` | `3.826 kWh` (Ctx_Median=`3.079`) | Temp=`13.88°C` | `Peak` | Weekend=`1` | Flags=`G|Z`
- `2024-12-15 18:00:00` | `H003` | `3.817 kWh` (Ctx_Median=`3.032`) | Temp=`7.46°C` | `Peak` | Weekend=`1` | Flags=`G|Z`

### 2. Unusual / Contextual Patterns
All 28 rows are flagged with Global IQR outliers (`G`), and `5` of these rows also trigger Extreme Z-Scores (`Z`). There are `0` contextual highs (`C+`) and `0` contextual lows (`C-`). However, every single outlier exceeds its pre-computed `Ctx_Median_kWh` for that specific household and hour. For example, the highest spike of `3.997 kWh` at `2024-12-15 19:00:00` exceeds its context median of `3.004 kWh` by `0.993 kWh`.

### 3. Preliminary Practical Takeaways
- **Observation 1:** Extreme energy consumption for `H003` is strictly isolated to evening peak hours (`18` through `21`) on weekends (`24` of `28` events), reaching up to `3.997 kWh` on `2024-12-15 19:00:00` when the temperature dropped to `7.54°C`. Hypothesis (unmeasured end-use): Increased evening heating or heavy domestic appliance usage during cold weekend nights.
- **Observation 2:** Even on milder evenings (e.g., `2024-12-28 20:00:00` at `17.00°C`), consumption hits `3.400 kWh` (exceeding the `3.029 kWh` context median). Hypothesis (unmeasured end-use): Non-climate evening loads such as entertainment or cooking routines consistently elevate energy use above baseline during peak hours.
</details>
