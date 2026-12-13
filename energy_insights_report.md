# EnergyNarrator — Chunked Outlier Insights Report

- **Provider(s) Used**: `gemini:gemini-3.5-flash-lite` (temperature=0.0, primary=`gemini:gemini-3.5-flash-lite`, fallback=`groq:openai/gpt-oss-120b`)
- **Outlier Source**: `synthetic_smart_energy_dataset.csv` via `find_outliers.py` (1238 unique outliers in 12 chunks of up to 110 rows)
- **Token Usage**: 93805 prompt + 14655 output = 108460 total tokens

---

### 1. Executive Summary

This precision smart-meter analysis covers **26,352 total readings** recorded hourly from **2024-01-01 00:00:00 to 2024-12-31 23:00:00**. Across the full dataset, **1,238 unique outlier rows** (4.70%) were identified using a union of Global IQR, Z-Score, and Contextual thresholds. 

Key statistical boundaries and baseline parameters from the authoritative ground truth include:
* **Global IQR bounds (1.5x IQR):** `< 0.1525 kWh` or `> 3.1645 kWh`, capturing **1,083 rows** (4.11%).
* **Z-Score thresholds (`|Z| > 3`):** `< -0.2101 kWh` or `> 3.6860 kWh`, capturing **280 rows** (1.06%).
* **Contextual IQR outliers (within Household_ID + Hour):** **193 total** (169 high `C+`, 24 low `C-`), of which **155 are contextual-only** (meaning they are not flagged by global IQR).
* **Overall Energy Metrics:** Mean `= 1.7380 kWh`, Median `= 1.5580 kWh`, Std Dev `= 0.6493 kWh`, Min `= 0.3910 kWh`, Max `= 4.7280 kWh`.

**Headline Findings:**
* **Household 3 (`H003`)** accounts for the most extreme consumption spikes, achieving the dataset maximum of **4.728 kWh** on `2024-10-05 19:00:00` (`Temp=3.80C`, `Peak`, `Flags=G|Z|C+`).
* **Tariff Concentration:** Peak tariff rows experience a staggering **97.4%** global IQR outlier rate (**1,055 out of 5,490 Peak rows**), whereas Off-Peak rows account for only **28** global IQR outliers (**2.6%** of Global IQR).
* **Weekend Surge:** Weekends (`Is_Weekend=1`) account for **775 unique outliers** (**62.6%** of all outliers) and **81.4%** of extreme Z-score events (`Z > 3`).
* **Temperature Correlation:** Global IQR outliers experienced a much colder mean temperature of **8.83°C** compared to non-outlier rows (**15.26°C**), with **281 out of 1,083 Global IQR rows** occurring below **5.0°C**.

---

### 2. Peak Usage Patterns

Peak energy spikes are highly concentrated across specific households, hours, tariffs, days of the week, and weather conditions.

* **Household Disparities:**
  * **H001:** 8,784 rows, mean `= 1.685 kWh`, median `= 1.511 kWh`, max `= 4.134 kWh`, Peak mean `= 2.473 kWh`, Off-Peak mean `= 1.477 kWh` | Unique outliers `= 332` (`G=276`, `Z=60`, `C=74`).
  * **H002:** 8,784 rows, mean `= 1.631 kWh`, median `= 1.465 kWh`, max `= 4.285 kWh`, Peak mean `= 2.391 kWh`, Off-Peak mean `= 1.430 kWh` | Unique outliers `= 236` (`G=179`, `Z=27`, `C=65`).
  * **H003:** 8,784 rows, mean `= 1.898 kWh`, median `= 1.697 kWh`, max `= 4.728 kWh`, Peak mean `= 2.779 kWh`, Off-Peak mean `= 1.667 kWh` | Unique outliers `= 670` (`G=628`, `Z=193`, `C=54`).

* **Hourly Concentration:** Global IQR outliers cluster almost entirely in the evening hours between **18:00 and 21:00**:
  * Hour 18: **268 rows**
  * Hour 19: **249 rows**
  * Hour 20: **260 rows**
  * Hour 21: **278 rows**
  *(Early morning hours 7–9 account for a minor total of 28 Global IQR rows).*

* **Tariff & Day-Type Breakdown:**
  * **Peak vs. Off-Peak:** Out of 5,490 total Peak rows, 1,055 triggered Global IQR flags (97.4% of all Global IQR outliers). Conversely, Off-Peak rows totaled 20,862 readings with a mean of 1.525 kWh, but contributed only 28 Global IQR outliers (2.6%).
  * **Weekend vs. Weekday:** Weekdays (`Is_Weekend=0`) accounted for 463 unique outliers (37.4%) and 52 Z > 3 events (18.6%). Weekends (`Is_Weekend=1`) dominated with **775 unique outliers (62.6%)** and **228 Z > 3 events (81.4%)**.

* **Monthly Surge:** Global IQR outliers escalate sharply from late summer through autumn, peaking in September and October:
  * Jan: 16 | Feb: 13 | Mar: 46 | Apr: 28 | May: 14 | Jun: 22
  * Jul: 73 | Aug: 168 | **Sep: 230** | **Oct: 236** | Nov: 166 | Dec: 71

* **Top 5 Global Spikes (All H003):**
  1. `2024-10-05 19:00:00` | `4.728 kWh` | Temp=3.80°C | Hum=77.18% | Weekend=1 | Peak | `G|Z|C+`
  2. `2024-09-07 21:00:00` | `4.698 kWh` | Temp=1.55°C | Hum=84.18% | Weekend=1 | Peak | `G|Z|C+`
  3. `2024-09-01 21:00:00` | `4.607 kWh` | Temp=2.98°C | Hum=83.45% | Weekend=1 | Peak | `G|Z|C+`
  4. `2024-10-12 19:00:00` | `4.605 kWh` | Temp=1.06°C | Hum=77.99% | Weekend=1 | Peak | `G|Z|C+`
  5. `2024-10-27 19:00:00` | `4.560 kWh` | Temp=3.40°C | Hum=75.48% | Weekend=1 | Peak | `G|Z|C+`

---

### 3. Unusual & Contextual Patterns

Non-obvious anomalies are captured via contextual flags (`C+` for high deviations and `C-` for low dips relative to Household + Hour baselines).

* **Contextual-Only Off-Peak Spikes (`C+`):** 
  * Off-Peak rows account for **149 out of 155 contextual-only outliers (96.1%)**. 
  * Contextual-only outliers by hour demonstrate significant off-hour activity, particularly during late night and early morning hours: Hour 0 (10 rows), Hour 1 (9 rows), Hour 2 (6 rows), Hour 3 (9 rows), Hour 4 (7 rows), Hour 5 (8 rows), Hour 6 (11 rows), Hour 8 (11 rows), and Hour 23 (20 rows).
  * **Top 5 Contextual-Only High Spikes:**
    1. `2024-09-28 07:00:00` | H002 | `3.094 kWh` (`Ctx_Median=1.984`) | Temp=2.25°C | Weekend=1 | Off-Peak | `C+`
    2. `2024-09-22 09:00:00` | H001 | `3.077 kWh` (`Ctx_Median=2.034`) | Temp=5.45°C | Weekend=1 | Off-Peak | `C+`
    3. `2024-10-27 09:00:00` | H001 | `3.051 kWh` (`Ctx_Median=2.034`) | Temp=2.15°C | Weekend=1 | Off-Peak | `C+`
    4. `2024-09-01 08:00:00` | H001 | `3.045 kWh` (`Ctx_Median=1.985`) | Temp=5.58°C | Weekend=1 | Off-Peak | `C+`
    5. `2024-09-14 08:00:00` | H001 | `3.045 kWh` (`Ctx_Median=1.985`) | Temp=0.51°C | Weekend=1 | Off-Peak | `C+`

* **Contextual Low Dips (`C-`):**
  * There are **24 low contextual dips (`C-`)** where energy dropped significantly below normal seasonal household-hour medians. These predominantly occurred during milder weather or daytime/evening hours under Off-Peak (and one Peak) tariffs.
  * **Top 5 Contextual Low Dips:**
    1. `2024-01-31 23:00:00` | H001 | `0.391 kWh` (`Ctx_Median=1.345`) | Temp=19.28°C | Weekend=0 | Off-Peak | `C-`
    2. `2024-02-21 16:00:00` | H002 | `0.398 kWh` (`Ctx_Median=1.294`) | Temp=22.45°C | Weekend=0 | Off-Peak | `C-`
    3. `2024-01-09 06:00:00` | H002 | `0.447 kWh` (`Ctx_Median=1.289`) | Temp=20.94°C | Weekend=0 | Off-Peak | `C-`
    4. `2024-07-01 06:00:00` | H001 | `0.460 kWh` (`Ctx_Median=1.361`) | Temp=13.39°C | Weekend=0 | Off-Peak | `C-`
    5. `2024-03-26 17:00:00` | H002 | `0.474 kWh` (`Ctx_Median=1.327`) | Temp=22.01°C | Weekend=0 | Peak | `C-`

---

### 4. Practical Insights & Energy-Saving Recommendations

1. **Target Weekend Evening Peak Loads (H003 & H002)**
   - **Action:** Implement load-shifting or curtailment strategies for all households—specifically targeting **Household 3 (`H003`)** and **Household 2 (`H002`)** on weekends (`Is_Weekend=1`) between **hours 18:00 and 21:00**.
   - **Supporting Numbers:** Weekends account for **775 unique outliers (62.6%)** and **81.4% of extreme Z-score events (`Z > 3`)**. Global IQR outliers concentrate heavily in hours 18 (`268 rows`), 19 (`249 rows`), 20 (`260 rows`), and 21 (`278 rows`). H003 reached a maximum of **4.728 kWh** on `2024-10-05 19:00:00`.
   - **Hypothesis / Rationale:** *Hypothesis (unmeasured end-use):* Heavy energy clustering during weekend evenings is likely driven by simultaneous high-draw domestic appliance usage (e.g., cooking, laundry, or entertainment systems) intersecting with active peak tariff periods.

2. **Mitigate Cold-Weather Heating Surges**
   - **Action:** Pre-heat living spaces earlier in the day or adjust thermostatic setpoints when ambient outdoor temperatures drop below **5.0°C**.
   - **Supporting Numbers:** Global IQR outliers experienced a mean temperature of **8.83°C** (compared to **15.26°C** for non-outliers), and **281 out of 1,083 Global IQR rows (25.9%)** occurred during temperatures `< 5.0°C`. For instance, H003 spiked to **4.605 kWh** at `1.06°C` on `2024-10-12 19:00:00`.
   - **Hypothesis / Rationale:** *Hypothesis (unmeasured end-use):* Spikes exceeding 4.5 kWh during cold evening hours strongly indicate intensive residential electric space heating operating at maximum capacity.

3. **Investigate Overnight Off-Peak Baseline Drift (`C+` Anomalies)**
   - **Action:** Audit basal electrical loads, thermal storage heaters, or automated devices running in **Household 1 (`H001`)** and **Household 3 (`H003`)** during late-night and early-morning hours (hours **00:00 to 09:00** and **23:00**).
   - **Supporting Numbers:** Off-peak hours generated **149 contextual-only outliers (`C+`)**, representing **96.1%** of all contextual-only flags. Specific examples include H001 drawing **3.077 kWh** (`Ctx_Median=2.034`) at `2024-09-22 09:00:00` and H003 drawing **2.494 kWh** (`Ctx_Median=1.542`) at `2024-08-03 03:00:00`.
   - **Hypothesis / Rationale:** *Hypothesis (unmeasured end-use):* Consumption significantly exceeding seasonal hour-medians during sleeping hours suggests unmanaged background loads, standby consumption, or overnight water/space heating cycles operating outside scheduled hours.

4. **Prepare for Autumnal Consumption Surges (September & October)**
   - **Action:** Establish targeted energy-conservation campaigns and automated alerts specifically for the autumn shoulder months (**September and October**), when anomaly counts reach their annual peak.
   - **Supporting Numbers:** Global IQR outliers peak sharply in **September (230 rows)** and **October (236 rows)**, dwarfing spring months like May (14 rows) and June (22 rows).
   - **Hypothesis / Rationale:** *Hypothesis (unmeasured end-use):* The sharp rise in outlier frequency during September and October coincides with dropping ambient temperatures, marking the seasonal transition from cooling/ventilation to early space-heating demands.

5. **Review Peak Tariff Exposure (`97.4%` Global IQR Concentration)**
   - **Action:** Shift flexible high-energy tasks (such as dishwashing, laundry, or EV charging) entirely out of the **Peak** tariff window and into **Off-Peak** hours, where baseline energy averages **1.525 kWh** (max **3.830 kWh**) compared to Peak averages of **2.548 kWh** (max **4.728 kWh**).
   - **Supporting Numbers:** **1,055 out of 1,083 Global IQR outliers (97.4%)** occurred during Peak tariff hours, whereas Off-Peak accounted for only 28 Global IQR rows (2.6%).
   - **Hypothesis / Rationale:** *Hypothesis (unmeasured end-use):* Households concentrate heavy domestic routines during standard evening hours (18:00–21:00) regardless of tariff designation, leading to severe peak-load penalties.

6. **Examine Extended Morning Surges on Weekends**
   - **Action:** Monitor and stagger heavy appliance startup times on weekend mornings (hours **07:00 to 09:00**).
   - **Supporting Numbers:** Contextual high spikes on weekend mornings include H002 reaching **3.094 kWh** (`Ctx_Median=1.984`) at `2024-09-28 07:00:00` and H001 reaching **3.045 kWh** (`Ctx_Median=1.985`) at `2024-09-01 08:00:00` and `2024-09-14 08:00:00`.
   - **Hypothesis / Rationale:** *Hypothesis (unmeasured end-use):* Simultaneous weekend morning activities (such as cooking breakfast, running laundry, and heating activation) create localized demand surges well above normal seasonal baselines.

---

### 5. Data Limitations & Measurement Notes

To ensure rigorous interpretation, users must note the following structural limitations inherent in the dataset:
* **No Appliance Sub-Metering:** The dataset records aggregate household energy usage (`Energy_kWh`) at the smart-meter level. It is not determinable from the provided data which specific appliances (e.g., HVAC, water heater, oven, EV charger) drove any individual spike or dip; all end-use causes are strictly labeled as unmeasured hypotheses.
* **No Financial Pricing Data:** The dataset contains no billing rate tables, currency values, or monetary cost figures ($/kWh). Financial impacts, cost savings in currency, and billing penalties cannot be calculated directly from the provided data.
* **Missing Direct Occupancy Data:** Household occupancy, member counts, and exact behavioral schedules are unmeasured; weekend vs. weekday patterns (`Is_Weekend`) are used as proxy indicators for schedule shifts.

---

## Rule-Based Ground-Truth Verification
- Timestamps cited in report: 18 total -> 16 verified in outlier rows, 2 verified in full dataset bounds, 0 unmatched.
- Household IDs cited: ['H001', 'H002', 'H003'] (unexpected: none).
- 3-decimal kWh values cited: 32 total, 32 match exact dataset Energy_kWh readings (others reflect computed means/medians/bounds from DATASET_SUMMARY).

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
### 1. Peak Usage & High-Spike Patterns
The chunk contains 110 rows for Household `H001` spanning `2024-01-11 01:00:00` to `2024-09-07 18:00:00`, with energy usage peaking at a mean of `3.107 kWh` and a max of `4.038 kWh` (median `3.316 kWh`). Peak tariff events dominate with `90` occurrences versus `20` off-peak, and weekends account for `86` rows compared to `24` on weekdays. Dominant outlier hours are concentrated in the evening: hour `20` (`26` times), hour `19` (`23` times), hour `21` (`21` times), and hour `18` (`20` times). The highest kWh event occurred on `2024-08-17 18:00:00` at `4.038 kWh` (`Ctx_Median=2.712`) under a temperature of `5.49C`, Peak tariff, and Weekend `1` (Flags: `G|Z|C+`). Other extreme spikes include `2024-09-01 20:00:00` (`3.960 kWh`, `Ctx_Median=2.708`, `6.77C`) and `2024-08-31 21:00:00` (`3.956 kWh`, `Ctx_Median=2.707`, `6.74C`).

### 2. Unusual / Contextual Patterns
The dataset exhibits `12` contextual highs (`C+`) and `9` contextual low dips (`C-`). Notable `C+` anomalies during off-peak hours include `2024-08-02 14:00:00` (`2.197 kWh`, `Ctx_Median=1.394`) and `2024-08-31 00:00:00` (`2.066 kWh`, `Ctx_Median=1.341` at `-0.80C`). Contextual low dips (`C-`) show usage significantly below normal medians, such as `2024-01-31 23:00:00` (`0.391 kWh` vs `Ctx_Median=1.345` at `19.28C`) and `2024-07-01 06:00:00` (`0.460 kWh` vs `Ctx_Median=1.361` at `13.39C`). 

### 3. Preliminary Practical Takeaways
* **Hypothesis (unmeasured end-use):** Heavy evening spikes clustering between hours 18-21 during colder temperatures (e.g., `5.49C` on `2024-08-17 18:00:00`) strongly suggest the operation of heavy heating loads or simultaneous evening appliances exceeding the expected median of `2.712 kWh`.
* Off-peak anomalies like `2.066 kWh` at `2024-08-31 00:00:00` during freezing temperatures (`-0.80C`) indicate baseline or night-time thermal maintenance loads operating well above the normal median of `1.341 kWh`.
### Chunk 2/12 (2024-09-07 19:00:00 to 2024-10-15 18:00:00, 110 rows, via gemini:gemini-3.5-flash-lite)
### 1. Peak Usage & High-Spike Patterns
Chunk 2 contains 110 outlier rows exclusively for household `H001` from `2024-09-07 19:00:00` to `2024-10-15 18:00:00`. Energy usage averaged 3.318 kWh (median 3.383 kWh, max 4.134 kWh). Peak tariffs dominate with 87 occurrences compared to 23 Off-Peak, and weekends show higher occurrence (68) than weekdays (42). Dominant hours concentrate in the evening: hour 20 (24 rows), hour 19 (22 rows), hour 18 (22 rows), and hour 21 (18 rows). Temperatures during these spikes ranged from a min of 0.28°C to a max of 8.76°C (mean 4.29°C). The top 3 highest kWh events were:
- `2024-09-21 18:00:00 | H001 | 4.134 kWh` (Ctx_Median=2.712) | Temp=2.81°C | Peak | Weekend=1 | Flags=G|Z|C+
- `2024-10-06 20:00:00 | H001 | 4.087 kWh` (Ctx_Median=2.708) | Temp=1.48°C | Peak | Weekend=1 | Flags=G|Z
- `2024-10-05 20:00:00 | H001 | 4.076 kWh` (Ctx_Median=2.708) | Temp=4.03°C | Peak | Weekend=1 | Flags=G|Z

### 2. Unusual / Contextual Patterns
There were 29 contextual high (`C+`) flags and 0 contextual low (`C-`) flags. Off-peak outliers flagged with `C+` occurred during normally quiet hours, such as `2024-09-14 08:00:00 | H001 | 3.045 kWh` (Ctx_Median=1.985) and `2024-09-14 12:00:00 | H001 | 2.179 kWh` (Ctx_Median=1.369). No contextual low (`C-`) flags were present.

### 3. Preliminary Practical Takeaways
- **Hypothesis (unmeasured end-use):** Evening peak spikes between hours 18 and 21 (accounting for 86 of 110 chunk rows) under cold temperatures (mean 4.29°C) strongly suggest heavy space heating or high-intensity evening domestic appliance usage.
- Weekend usage accounts for 61.8% of the chunk (68 out of 110 rows), indicating that household activity patterns or baseloads shift higher on weekends, specifically during off-peak morning/afternoon hours like `2024-09-21 08:00:00` (3.259 kWh vs 1.985 Ctx_Median).
### Chunk 3/12 (2024-10-15 19:00:00 to 2024-12-15 19:00:00, 110 rows, via gemini:gemini-3.5-flash-lite)
### 1. Peak Usage & High-Spike Patterns
This chunk contains exactly $110$ outlier rows for household `H001` spanning from `2024-10-15 19:00:00` to `2024-12-15 19:00:00`. Energy usage ranges from a min of $2.110\text{ kWh}$ to a max of $4.117\text{ kWh}$, with a mean of $3.278\text{ kWh}$ and median of $3.340\text{ kWh}$. Peak tariff events dominate with $91$ occurrences (vs. $19$ Off-Peak), and weekend records ($78$) outnumber weekdays ($32$). Temperatures range from $2.03^\circ\text{C}$ to $13.05^\circ\text{C}$ (mean $6.44^\circ\text{C}$). The highest activity concentrates in evening hours: hour $18$ ($25$ times), hour $21$ ($24$ times), hour $20$ ($22$ times), and hour $19$ ($20$ times); November records the highest monthly frequency ($49$ rows). 

The top $3$ highest kWh events are:
* `2024-10-20 21:00:00 | H001 | 4.117 kWh (Ctx_Median=2.707) | Temp=2.92C | Peak | Weekend=1 | Flags=G|Z|C+`
* `2024-11-03 19:00:00 | H001 | 4.110 kWh (Ctx_Median=2.699) | Temp=5.36C | Peak | Weekend=1 | Flags=G|Z|C+`
* `2024-10-19 21:00:00 | H001 | 4.015 kWh (Ctx_Median=2.707) | Temp=7.03C | Peak | Weekend=1 | Flags=G|Z|C+`

### 2. Unusual / Contextual Patterns
The chunk exhibits $24$ contextual high flags (`C+`) and $19$ extreme Z-score flags (`Z`), with $0$ contextual low flags (`C-`). Off-peak outliers occur during normally quiet hours, significantly exceeding their typical median baseline (`Ctx_Median_kWh`). For example, on `2024-10-19 03:00:00`, energy spiked to $2.198\text{ kWh}$ against a contextual median of $1.341\text{ kWh}$ (`Flags=C+`), and on `2024-10-26 03:00:00`, energy reached $2.110\text{ kWh}$ against a median of $1.341\text{ kWh}$ (`Flags=C+`).

### 3. Preliminary Practical Takeaways
1. **Hypothesis (unmeasured end-use):** Heavy evening spikes clustering between hours $18$ and $21$ ($91$ Peak events total) suggest intensive space heating or concurrent appliance usage during colder evening temperatures (mean $6.44^\circ\text{C}$).
2. Off-peak anomalies like the $2.303\text{ kWh}$ draw on `2024-11-03 03:00:00` ($Ctx\_Median=1.341\text{ kWh}$) indicate uncharacteristic overnight baseload activity exceeding normal expectations by over $71\%$.
### Chunk 4/12 (2024-01-03 12:00:00 to 2024-12-24 21:00:00, 110 rows, via gemini:gemini-3.5-flash-lite)
### 1. Peak Usage & High-Spike Patterns
The chunk contains 110 outlier rows spanning `2024-01-03 12:00:00` to `2024-12-24 21:00:00`, dominated by household `H002` (108 rows) with 2 rows from `H001`. Peak events lean heavily toward Peak tariffs (78 rows) and weekends (`Is_Weekend: 1` in 79 rows). Dominant outlier hours are concentrated in the evening: hour 18 (24 rows), hour 21 (21 rows), hour 20 (17 rows), and hour 19 (15 rows). Temperatures for these spikes range from min `-0.10`°C to max `26.36`°C (mean `8.51`°C). The highest kWh event in the chunk is `2024-09-15 19:00:00` (`H002`, `4.092` kWh, `Ctx_Median=2.595`, Temp=`0.41`°C, Peak, Weekend=1, Flags=`G|Z|C+`), followed by `2024-09-07 18:00:00` (`H002`, `3.893` kWh, `Ctx_Median=2.635`, Temp=`3.83`°C, Peak, Weekend=1, Flags=`G|Z`) and `2024-08-17 19:00:00` (`H002`, `3.813` kWh, `Ctx_Median=2.595`, Temp=`4.97`°C, Peak, Weekend=1, Flags=`G|Z|C+`).

### 2. Unusual / Contextual Patterns
Flag breakdowns show 77 Global outliers (`G`), 9 extreme Z-scores (`Z`), 24 contextual highs (`C+`), and 11 contextual lows (`C-`). Contextual low dips (`C-`) occur during Off-Peak tariffs; the lowest two are `2024-02-21 16:00:00` (`H002`, `0.398` kWh, `Ctx_Median=1.294`, Temp=`22.45`°C) and `2024-01-09 06:00:00` (`H002`, `0.447` kWh, `Ctx_Median=1.289`, Temp=`20.94`°C). Contextual highs (`C+`) flag unexpected elevations during Off-Peak periods, such as `2024-06-30 13:00:00` (`H002`, `2.136` kWh, `Ctx_Median=1.313`, Temp=`11.07`°C).

### 3. Preliminary Practical Takeaways
* **Observation & Hypothesis (unmeasured end-use):** Peak-tariff high spikes (mean `2.899` kWh, max `4.092` kWh) frequently coincide with cold outdoor temperatures (e.g., `0.41`°C at hour 19 on `2024-09-15`), suggesting intensive residential heating demand during evening hours 18–21.
* **Observation:** Off-peak hours exhibit anomalous usage deviations, including severe drop-offs (`0.398` kWh on `2024-02-21` vs. median `1.294` kWh) and unexpected daytime surges (`2.136` kWh on `2024-06-30` vs. median `1.313` kWh).
### Chunk 5/12 (2024-09-21 19:00:00 to 2024-11-23 18:00:00, 110 rows, via gemini:gemini-3.5-flash-lite)
### 1. Peak Usage & High-Spike Patterns
Chunk 5 (spanning `2024-09-21 19:00:00` to `2024-11-23 18:00:00`) contains 110 outlier rows exclusively for household `H002`. Energy usage ranges from a min of `2.057 kWh` to a max of `4.285 kWh` (mean: `3.237 kWh`, median: `3.336 kWh`). Dominant outlier hours are concentrated in the evening: hour `21` (`24` events), hour `20` (`23` events), and hour `18` (`23` events), primarily occurring in October (`56` events) and November (`33` events). Tariffs skew heavily toward `Peak` (`90` events) versus `Off-Peak` (`20` events), and weekends (`86` events) outweigh weekdays (`24` events). Temperatures during these events range from `0.09 °C` to `10.49 °C` (mean: `5.06 °C`). The top three highest spikes all occurred during `Peak` weekends with `G|Z` or `G|Z|C+` flags:
- `2024-09-22 21:00:00`: `4.285 kWh` (`Ctx_Median=2.609`), `1.99 °C`
- `2024-10-12 21:00:00`: `4.167 kWh` (`Ctx_Median=2.609`), `2.33 °C`
- `2024-10-05 21:00:00`: `3.967 kWh` (`Ctx_Median=2.609`), `4.49 °C`

### 2. Unusual & Contextual Patterns
There are `29` contextual high (`C+`) events and `0` contextual low (`C-`) events. All `C+` anomalies occur during `Off-Peak` tariff periods or off-hours where consumption significantly exceeded the normal baseline. For example, on `2024-09-22 05:00:00`, energy reached `2.059 kWh` against a `Ctx_Median` of `1.303 kWh` at `4.62 °C`. Similarly, on `2024-10-05 00:00:00`, usage hit `2.277 kWh` (`Ctx_Median=1.322 kWh`, `6.56 °C`), and on `2024-10-12 23:00:00`, usage reached `2.057 kWh` (`Ctx_Median=1.306 kWh`, `2.79 °C`). 

### 3. Practical Takeaways
1. **Hypothesis (unmeasured end-use):** Heavy evening clustering (hours 18–21 account for `70` out of `110` chunk events) coupled with cooler temperatures (`0.09 °C` to `10.49 °C`) suggests heavy reliance on space heating or simultaneous heavy evening appliance use during peak tariff hours.
2. Unscheduled baseline anomalies (`C+` flags during early morning hours like `2024-10-05 05:00:00` at `2.135 kWh` vs `Ctx_Median=1.303 kWh`) indicate overnight baseload drift or devices running outside normal schedules.
### Chunk 6/12 (2024-01-04 18:00:00 to 2024-12-28 19:00:00, 110 rows, via gemini:gemini-3.5-flash-lite)
**1. Peak Usage & High-Spike Patterns**
Out of 110 chunk rows, 105 are Global IQR outliers (`G`) spanning January 4, 2024 to December 28, 2024. Peak tariffs dominate with 105 occurrences, alongside 96 weekend records (`Is_Weekend: 1`). High-usage events cluster heavily in evening hours (top hours: 18:00 with 29 rows, 21:00 with 29 rows, 20:00 with 25 rows, and 19:00 with 22 rows). Temperatures during these spikes range from min 6.15°C to max 29.44°C (mean 21.36°C). The highest energy spike in the chunk is recorded on `2024-04-21 21:00:00 | H003 | 4.129 kWh (Ctx_Median=3.079) | Temp=26.59C | Peak | Weekend=1 | Flags=G|Z`, followed by `2024-03-10 20:00:00 | H003 | 3.777 kWh (Ctx_Median=3.029) | Temp=27.08C | Peak | Weekend=1 | Flags=G|Z`, and `2024-03-24 18:00:00 | H003 | 3.766 kWh (Ctx_Median=3.032) | Temp=25.52C | Peak | Weekend=1 | Flags=G|Z`.

**2. Unusual / Contextual Patterns**
The chunk contains 2 contextual highs (`C+`) and 3 contextual lows (`C-`). The `C+` events occurred during Off-Peak tariffs at normally quiet hours: `2024-12-14 23:00:00 | H002 | 2.106 kWh (Ctx_Median=1.306) | Temp=6.49C | Off-Peak | Flags=C+` and `2024-04-07 23:00:00 | H003 | 2.347 kWh (Ctx_Median=1.541) | Temp=25.98C | Off-Peak | Flags=C+`. Conversely, the lowest contextual dips (`C-`) feature energy dropping well below baseline medians, such as `2024-02-05 16:00:00 | H003 | 0.620 kWh (Ctx_Median=1.513) | Temp=18.16C | Off-Peak | Flags=C-` and `2024-02-19 04:00:00 | H003 | 0.688 kWh (Ctx_Median=1.510) | Temp=20.04C | Off-Peak | Flags=C-`.

**3. Preliminary Practical Takeaways**
- **Observation 1:** Weekend evening hours (18:00–21:00) account for the vast majority of high-tariff spikes exceeding 3.000 kWh across households H002 and H003. *Hypothesis (unmeasured end-use):* This concentrated evening surge may be driven by heavy domestic appliance use or climate control systems during weekends.
- **Observation 2:** Off-peak hours occasionally experience significant consumption anomalies, such as the `C+` spike of 2.347 kWh at 23:00:00 on `2024-04-07` compared to a baseline of 1.541 kWh.
### Chunk 7/12 (2024-05-18 21:00:00 to 2024-08-12 20:00:00, 110 rows, via gemini:gemini-3.5-flash-lite)
### 1. Peak Usage & High-Spike Patterns
Chunk 7 contains 110 outlier rows for Household `H003` spanning from `2024-05-18 21:00:00` to `2024-08-12 20:00:00`, with energy usage averaging `3.431 kWh` (ranging from a minimum of `0.681 kWh` to a maximum of `4.125 kWh`, with a median of `3.417 kWh`). Temperatures span from `6.23°C` to `26.48°C` (mean `12.08°C`). Peak tariff events dominate with 105 occurrences versus 5 Off-Peak, and weekends account for 74 rows compared to 36 weekdays. High-spike anomalies cluster heavily during evening hours, specifically led by hour 21 (30 rows), hour 19 (27 rows), hour 20 (24 rows), and hour 18 (24 rows). The top three highest kWh events in the chunk all occurred on weekends under Peak tariff during cooler temperatures:
* `2024-08-10 21:00:00`: `4.125 kWh` (`Ctx_Median=3.079 kWh`, Temp=`7.05°C`, Flags=`G|Z`)
* `2024-08-03 21:00:00`: `4.085 kWh` (`Ctx_Median=3.079 kWh`, Temp=`6.55°C`, Flags=`G|Z`)
* `2024-07-07 18:00:00`: `4.017 kWh` (`Ctx_Median=3.032 kWh`, Temp=`12.82°C`, Flags=`G|Z`)

### 2. Unusual & Contextual Patterns
The chunk exhibits 3 contextual high (`C+`) events and 1 contextual low (`C-`) event. The lowest contextual dip occurred at `2024-06-05 06:00:00` with `0.681 kWh` (`Ctx_Median=1.527 kWh`, Temp=`20.98°C`, Off-Peak, Flag=`C-`). The three `C+` anomalies occurred during Off-Peak hours:
* `2024-07-21 06:00:00`: `2.385 kWh` (`Ctx_Median=1.527 kWh`, Temp=`10.43°C`, Flags=`C+`)
* `2024-07-27 23:00:00`: `2.394 kWh` (`Ctx_Median=1.541 kWh`, Temp=`8.77°C`, Flags=`C+`)
* `2024-08-03 03:00:00`: `2.494 kWh` (`Ctx_Median=1.542 kWh`, Temp=`6.84°C`, Flags=`C+`)

### 3. Practical Takeaways & Hypotheses
1. **Hypothesis (unmeasured end-use):** Heavy evening clustering (80.9% of rows occurring across hours 18–21) combined with top spikes peaking below `7.1°C` suggests heavy heating loads. For instance, on `2024-08-10 21:00:00`, consumption surged to `4.125 kWh` when temperatures dropped to `7.05°C`.
2. **Hypothesis (unmeasured end-use):** Off-peak contextual highs (`C+`) during early morning/late night hours—such as `2.494 kWh` at `2024-08-03 03:00:00` when the temperature fell to `6.84°C`—indicate potential overnight space-heating or thermal storage activation.
### Chunk 8/12 (2024-08-12 21:00:00 to 2024-09-11 20:00:00, 110 rows, via gemini:gemini-3.5-flash-lite)
### 1. Peak Usage & High-Spike Patterns
Chunk 8 contains 110 outlier rows exclusively for household `H003` between `2024-08-12 21:00:00` and `2024-09-11 20:00:00`. Energy usage averaged `3.528 kWh` (median `3.477 kWh`), spanning a minimum of `2.321 kWh` to a maximum of `4.698 kWh`. Temperatures ranged from `1.39°C` to `12.08°C` (mean `6.18°C`). Tariffs were predominantly `Peak` (`97` rows) versus `Off-Peak` (`13` rows), with `66` weekday rows and `44` weekend rows. Outliers concentrated during evening hours: hour `21` (`26` rows), hour `19` (`25` rows), hour `18` (`23` rows), and hour `20` (`23` rows). The top 3 highest kWh events were all on weekends under `Peak` tariffs with temperatures between `1.55°C` and `2.98°C`:
* `2024-09-07 21:00:00 | H003 | 4.698 kWh (Ctx_Median=3.079) | Temp=1.55C | Peak | Weekend=1 | Flags=G|Z|C+`
* `2024-09-01 21:00:00 | H003 | 4.607 kWh (Ctx_Median=3.079) | Temp=2.98C | Peak | Weekend=1 | Flags=G|Z|C+`
* `2024-09-07 18:00:00 | H003 | 4.309 kWh (Ctx_Median=3.032) | Temp=2.44C | Peak | Weekend=1 | Flags=G|Z`

### 2. Unusual / Contextual Patterns
There are `12` contextual high (`C+`) flags and `0` contextual low (`C-`) flags. All `13` off-peak rows triggered flags, including off-peak daytime and early morning spikes significantly exceeding their seasonal context medians. Examples include:
* `2024-08-17 15:00:00 | H003 | 2.333 kWh | Off-Peak | C+ | Ctx_Median=1.546`
* `2024-08-24 04:00:00 | H003 | 2.475 kWh | Off-Peak | C+ | Ctx_Median=1.510`
* `2024-08-31 10:00:00 | H003 | 2.399 kWh | Off-Peak | C+ | Ctx_Median=1.504`

### 3. Preliminary Practical Takeaways
1. **Hypothesis (unmeasured end-use):** Peak energy spikes reaching up to `4.698 kWh` during cold temperatures (`1.55°C` to `2.98°C`) strongly suggest heavy electric space heating usage during evening hours (18:00–21:00).
2. Off-peak anomalies (e.g., `2.475 kWh` at `04:00:00` on `2024-08-24`) exceed the context median of `1.510 kWh`, indicating potential overnight baseload or unmanaged appliance cycles outside standard peak windows.
### Chunk 9/12 (2024-09-11 21:00:00 to 2024-10-07 18:00:00, 110 rows, via gemini:gemini-3.5-flash-lite)
### 1. Peak Usage & High-Spike Patterns
Chunk 9 spans from `2024-09-11 21:00:00` to `2024-10-07 18:00:00` across `110` rows, entirely for Household `H003`. Energy consumption averages `3.638 kWh` (median `3.657 kWh`, min `2.303 kWh`, max `4.728 kWh`). Peak tariff events dominate with `96` rows, compared to `14` Off-Peak rows. Outliers occur more frequently on weekdays (`64` rows) than weekends (`46` rows). Temperatures range from `-0.20°C` to `10.19°C` (mean `4.75°C`). Dominant outlier hours are concentrated in the evening: hour `21` (`25` rows), hour `18` (`24` rows), hour `20` (`24` rows), and hour `19` (`23` rows). The top 3 highest kWh events in the chunk are:
- `2024-10-05 19:00:00 | H003 | 4.728 kWh (Ctx_Median=3.004) | Temp=3.80C | Peak | Weekend=1 | Flags=G|Z|C+`
- `2024-10-05 18:00:00 | H003 | 4.513 kWh (Ctx_Median=3.032) | Temp=1.02C | Peak | Weekend=1 | Flags=G|Z|C+`
- `2024-09-15 20:00:00 | H003 | 4.512 kWh (Ctx_Median=3.029) | Temp=2.99C | Peak | Weekend=1 | Flags=G|Z|C+`

### 2. Unusual / Contextual Patterns
The chunk contains `13` contextual high (`C+`) flags and `0` contextual low (`C-`) flags. Off-peak anomalies include `2024-09-21 23:00:00 | H003 | 2.481 kWh (Ctx_Median=1.541)` and `2024-09-22 07:00:00 | H003 | 3.773 kWh (Ctx_Median=2.264)`. During freezing or low temperatures, significant morning and night spikes occur, such as `2024-10-05 09:00:00 | H003 | 3.830 kWh (Ctx_Median=2.289)` at `0.11°C` and `2024-09-18 18:00:00 | H003 | 3.976 kWh (Ctx_Median=3.032)` at `0.42°C`.

### 3. Preliminary Practical Takeaways
1. **Hypothesis (unmeasured end-use):** Heavy evening spikes (hours 18–21) exceeding contextual medians by up to `1.724 kWh` (e.g., `4.728 kWh` vs `3.004 kWh` median on `2024-10-05 19:00:00`) suggest intensive space heating or appliance usage during cold evening temperatures (`1.02°C`).
2. Off-peak hours occasionally experience severe baseline elevations, such as `2024-09-22 07:00:00` where consumption reached `3.773 kWh` against a normal median of `2.264 kWh` at `1.35°C`, indicating potential overnight thermal storage or heating operation.
### Chunk 10/12 (2024-10-07 19:00:00 to 2024-11-02 08:00:00, 110 rows, via gemini:gemini-3.5-flash-lite)
### 1. Peak Usage & High-Spike Patterns
This chunk contains 110 outlier rows, exclusively from household **H003**, spanning from **2024-10-07 19:00:00 to 2024-11-02 08:00:00**. Energy consumption ranged from a minimum of **2.324 kWh** to a max of **4.605 kWh**, with a mean of **3.541 kWh** and median of **3.540 kWh**. Temperatures across these events averaged **5.08°C** (ranging from **0.22°C** to **10.61°C**). The vast majority occurred during **Peak** tariff hours (**94** rows) compared to **Off-Peak** (**16** rows), with **70** on weekdays and **40** on weekends. Dominant hours were concentrated in the evening: **26** rows at hour 19, **25** at hour 21, **22** at hour 20, and **20** at hour 18. 
The top three highest kWh rows were:
* `2024-10-12 19:00:00 | H003 | 4.605 kWh (Ctx_Median=3.004) | Temp=1.06C | Peak | Weekend=1 | Flags=G|Z|C+`
* `2024-10-27 19:00:00 | H003 | 4.560 kWh (Ctx_Median=3.004) | Temp=3.40C | Peak | Weekend=1 | Flags=G|Z|C+`
* `2024-10-12 18:00:00 | H003 | 4.521 kWh (Ctx_Median=3.032) | Temp=3.56C | Peak | Weekend=1 | Flags=G|Z|C+`

### 2. Unusual / Contextual Patterns
There are **13** contextual high (`C+`) flags and **0** contextual low (`C-`) flags in this chunk. Notable off-peak and daytime contextual spikes exceeding normal year-round medians include:
* `2024-10-12 06:00:00 | H003 | 2.525 kWh | Off-Peak | Flags=C+` (Ctx_Median=`1.527 kWh`)
* `2024-10-13 04:00:00 | H003 | 2.430 kWh | Off-Peak | Flags=C+` (Ctx_Median=`1.510 kWh`)
* `2024-10-20 12:00:00 | H003 | 2.606 kWh | Off-Peak | Flags=C+` (Ctx_Median=`1.519 kWh`)
* `2024-10-26 16:00:00 | H003 | 2.324 kWh | Off-Peak | Flags=C+` (Ctx_Median=`1.513 kWh`)

### 3. Preliminary Practical Takeaways
1. **Hypothesis (unmeasured end-use):** Evening peak spikes (e.g., up to **4.605 kWh** at hour 19 during low temperatures like **1.06°C**) suggest heavy heating or appliance loads operating concurrently during cold conditions.
2. Off-peak anomalies (`C+` flags, such as **2.525 kWh** at `2024-10-12 06:00:00` versus a context median of **1.527 kWh**) indicate atypical early-morning or daytime baseload activity outside standard evening peak windows.
### Chunk 11/12 (2024-11-02 18:00:00 to 2024-12-08 18:00:00, 110 rows, via gemini:gemini-3.5-flash-lite)
### 1. Peak Usage & High-Spike Patterns
The dataset comprises 110 outlier rows from household `H003` spanning 2024-11-02 to 2024-12-08, with energy usage averaging 3.490 kWh (median 3.466 kWh, max 4.347 kWh) and temperatures ranging from 2.31°C to 13.84°C (mean 8.06°C). Peak tariff events dominate with 100 occurrences, compared to 10 Off-Peak. The weekend versus weekday split is nearly even (54 weekend, 56 weekday). High spikes cluster heavily during evening hours, led by hour 18 (28 rows), hour 21 (27 rows), hour 20 (23 rows), and hour 19 (22 rows), predominantly in November (93 rows). The three highest kWh events all occurred during Peak tariff weekends with flags `G|Z`: 
- `2024-11-03 20:00:00` at `4.347 kWh` (`Ctx_Median=3.029`, `Temp=6.73°C`)
- `2024-11-02 20:00:00` at `4.302 kWh` (`Ctx_Median=3.029`, `Temp=4.85°C`)
- `2024-11-24 20:00:00` at `4.263 kWh` (`Ctx_Median=3.029`, `Temp=6.10°C`)

### 2. Unusual / Contextual Patterns
There are 8 contextual high (`C+`) outlier events occurring during Off-Peak tariffs, with zero contextual low (`C-`) dips. Notable `C+` events include:
- `2024-11-03 03:00:00`: `2.456 kWh` (`Ctx_Median=1.542`, `Temp=3.86°C`, Off-Peak)
- `2024-11-07 23:00:00`: `2.268 kWh` (`Ctx_Median=1.541`, `Temp=8.89°C`, Off-Peak)
- `2024-11-09 05:00:00`: `2.469 kWh` (`Ctx_Median=1.536`, `Temp=2.31°C`, Off-Peak)
- `2024-11-10 07:00:00`: `3.487 kWh` (`Ctx_Median=2.264`, `Temp=4.28°C`, Off-Peak, Flags=`G|C+`)
- `2024-11-16 23:00:00`: `2.337 kWh` (`Ctx_Median=1.541`, `Temp=7.69°C`, Off-Peak)

### 3. Preliminary Practical Takeaways
- **Hypothesis (unmeasured end-use):** Heavy evening usage spikes exceeding 4.0 kWh between hours 18:00 and 21:00 (e.g., the max 4.347 kWh spike at hour 20:00 on 2024-11-03) suggest simultaneous high-draw appliances or space heating during cooler evening temperatures (mean chunk temperature 8.06°C).
- Off-peak contextual highs (such as 2.469 kWh at 05:00 on 2024-11-09 when temperatures dropped to 2.31°C) indicate baseline night-time energy elevation that significantly exceeds the expected seasonal median of 1.536 kWh.
### Chunk 12/12 (2024-12-08 19:00:00 to 2024-12-29 21:00:00, 28 rows, via gemini:gemini-3.5-flash-lite)
### 1. Peak Usage & High-Spike Patterns
All 28 outlier events in this chunk belong to household `H003` under `Peak` tariff type, spanning from `2024-12-08 19:00:00` to `2024-12-29 21:00:00`. Energy usage ranges from a min of `3.184 kWh` to a max of `3.997 kWh`, with a mean of `3.477 kWh` and median of `3.424 kWh`. Temperatures during these events range from `7.46 °C` to `17.00 °C` (mean `12.89 °C`). Weekend usage heavily dominates with `24` out of `28` rows (`85.7%`) occurring on weekends (`Is_Weekend: 1`), compared to `4` weekday rows. Dominant hours are concentrated in the evening: hour `21` (`8` rows), hour `19` (`7` rows), hour `20` (`7` rows), and hour `18` (`6` rows). 
The top 3 highest kWh rows are:
* `2024-12-15 19:00:00 | H003 | 3.997 kWh (Ctx_Median=3.004) | Temp=7.54C | Peak | Weekend=1 | Flags=G|Z`
* `2024-12-21 21:00:00 | H003 | 3.826 kWh (Ctx_Median=3.079) | Temp=13.88C | Peak | Weekend=1 | Flags=G|Z`
* `2024-12-15 18:00:00 | H003 | 3.817 kWh (Ctx_Median=3.032) | Temp=7.46C | Peak | Weekend=1 | Flags=G|Z`

### 2. Unusual / Contextual Patterns
All `28` rows are flagged as Global (`G`) outliers exceeding the upper IQR threshold (`> 3.1645 kWh`), and `5` of these rows also carry Extreme Z-Score (`Z`) flags (`|Z| > 3`). There are `0` contextual low (`C-`) or contextual high (`C+`) flags in this chunk. However, comparing every row's `Energy_kWh` to its pre-computed `Ctx_Median_kWh`, **every single outlier row** exceeds its normal household-hour seasonal median (e.g., `2024-12-15 19:00:00` reached `3.997 kWh` against a `Ctx_Median_kWh` of `3.004`). There are no off-peak tariff rows since `Tariff_Type` is uniformly `Peak` for all `28` rows.

### 3. Preliminary Practical Takeaways
1. **Hypothesis (unmeasured end-use):** The severe evening consumption spikes occurring between hours `18` and `21` (accounting for all `28` rows)—particularly during colder temperatures down to `7.46 °C` on `2024-12-15 18:00:00` (`3.817 kWh`)—suggest heavy evening heating or high-draw appliance usage during peak tariff hours.
2. Weekend energy spikes are prominent, representing `24` of the `28` outlier rows. Shifting weekend evening routines away from hours `18`–`21` (where usage peaks up to `3.997 kWh`) could reduce exposure to `Peak` tariffs for household `H003`.
</details>
