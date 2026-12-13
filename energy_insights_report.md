# EnergyNarrator — Chunked Outlier Insights Report

- **Provider(s) Used**: `gemini:gemini-3.5-flash-lite` (temperature=0.0, primary=`gemini:gemini-3.5-flash-lite`, fallback=`groq:openai/gpt-oss-120b`)
- **Outlier Source**: `synthetic_smart_energy_dataset.csv` via `find_outliers.py` (1238 unique outliers in 12 chunks of up to 110 rows)
- **Token Usage**: 93680 prompt + 14269 output = 107949 total tokens

---

1. **Executive Summary**
The dataset comprises **26,352** total hourly readings recorded from **2024-01-01 00:00:00** to **2024-12-31 23:00:00**. Across the full year, there are **1,238** unique outlier rows, representing **4.70%** of all observations. Overall energy consumption (`Energy_kWh`) across the full dataset exhibits a mean of **1.7380 kWh**, a median of **1.5580 kWh**, a standard deviation of **0.6493 kWh**, a minimum of **0.3910 kWh**, and a maximum of **4.7280 kWh**. 
- **Global IQR bounds (1.5x IQR)** are set at `< 0.1525 kWh` or `> 3.1645 kWh`, capturing **1,083** rows (**4.11%**).
- **Z-Score thresholds (`|Z| > 3`)** are set at `< -0.2101 kWh` or `> 3.6860 kWh`, capturing **280** rows (**1.06%**).
- **Contextual IQR outliers** (within `Household_ID + Hour`) total **193** rows (**169** high `C+`, **24** low `C-`), of which **155** are contextual-only (meaning they are not flagged by global IQR).
- **Headline finding:** The single highest recorded global spike is **4.728 kWh** by household `H003` on `2024-10-05 19:00:00` under a Peak tariff during a weekend (`Temp=3.80°C`, `Hum=77.18%`, flags `G|Z|C+`).

2. **Peak Usage Patterns**
- **Household Disparities:** 
  - `H001`: 8,784 rows, mean `1.685 kWh`, median `1.511 kWh`, max `4.134 kWh`, Peak mean `2.473 kWh`, Off-Peak mean `1.477 kWh`, unique outliers = **332** (`G=276`, `Z=60`, `C=74`).
  - `H002`: 8,784 rows, mean `1.631 kWh`, median `1.465 kWh`, max `4.285 kWh`, Peak mean `2.391 kWh`, Off-Peak mean `1.430 kWh`, unique outliers = **236** (`G=179`, `Z=27`, `C=65`).
  - `H003`: 8,784 rows, mean `1.898 kWh`, median `1.697 kWh`, max `4.728 kWh`, Peak mean `2.779 kWh`, Off-Peak mean `1.667 kWh`, unique outliers = **670** (`G=628`, `Z=193`, `C=54`). Household `H003` accounts for the majority of severe global spikes.
- **Evening Hours Concentration:** Global IQR outliers heavily concentrate in evening hours: hour 7 (`7`), hour 8 (`13`), hour 9 (`8`), hour 18 (`268`), hour 19 (`249`), hour 20 (`260`), and hour 21 (`278`).
- **Tariff Breakdown:** Under **Off-Peak** tariffs (`20,862` total rows, mean `1.525 kWh`, max `3.830 kWh`), only **28** Global IQR outliers exist (**2.6%** of `G`). Under **Peak** tariffs (`5,490` total rows, mean `2.548 kWh`, max `4.728 kWh`), **1,055** Global IQR outliers occur (**97.4%** of `G`).
- **Weekend vs. Weekday:** Weekdays (`Is_Weekend=0`) account for **463** unique outliers (**37.4%**), **431** Global IQR rows (**39.8%**), and `52` `Z > 3` rows (**18.6%**). Weekends (`Is_Weekend=1`) account for **775** unique outliers (**62.6%**), **652** Global IQR rows (**60.2%**), and `228` `Z > 3` rows (**81.4%**).
- **Monthly Surge:** Global IQR outliers spike sharply from August through November: Month 1 (`16`), Month 2 (`13`), Month 3 (`46`), Month 4 (`28`), Month 5 (`14`), Month 6 (`22`), Month 7 (`73`), Month 8 (`168`), Month 9 (`230`), Month 10 (`236`), Month 11 (`166`), and Month 12 (`71`).
- **Weather Relationship:** Global IQR outliers (`n=1083`) have a temperature mean of **8.83°C** (min **-0.10°C**, max **30.49°C**) and humidity mean of **76.14%**, compared to non-Global-IQR rows (`n=25269`) with a temperature mean of **15.26°C** (min **-1.85°C**, max **32.19°C**) and humidity mean of **69.71%**. Furthermore, **281 out of 1,083** Global IQR outliers (**25.9%**) occurred when temperature was `< 5.0°C`.
- **Top 5 Global Spikes:**
  1. `2024-10-05 19:00:00 | H003 | 4.728 kWh | Temp=3.80C | Hum=77.18% | Weekend=1 | Peak | Flags=G|Z|C+`
  2. `2024-09-07 21:00:00 | H003 | 4.698 kWh | Temp=1.55C | Hum=84.18% | Weekend=1 | Peak | Flags=G|Z|C+`
  3. `2024-09-01 21:00:00 | H003 | 4.607 kWh | Temp=2.98C | Hum=83.45% | Weekend=1 | Peak | Flags=G|Z|C+`
  4. `2024-10-12 19:00:00 | H003 | 4.605 kWh | Temp=1.06C | Hum=77.99% | Weekend=1 | Peak | Flags=G|Z|C+`
  5. `2024-10-27 19:00:00 | H003 | 4.560 kWh | Temp=3.40C | Hum=75.48% | Weekend=1 | Peak | Flags=G|Z|C+`

3. **Unusual & Contextual Patterns**
- **Contextual-only Outliers by Hour:** Contextual-only outliers occur across off-peak and night hours: hour 0 (`10`), hour 1 (`9`), hour 2 (`6`), hour 3 (`9`), hour 4 (`7`), hour 5 (`8`), hour 6 (`11`), hour 7 (`1`), hour 8 (`11`), hour 9 (`2`), hour 10 (`3`), hour 11 (`3`), hour 12 (`9`), hour 13 (`5`), hour 14 (`9`), hour 15 (`10`), hour 16 (`12`), hour 17 (`6`), hour 22 (`4`), and hour 23 (`20`).
- **Off-Peak Contextual Highs (`C+`):** Off-Peak rows account for **149** out of **155** contextual-only outliers (**96.1%** of `C-only`). 
- **Top 5 Contextual-Only High Spikes (`C+`):**
  1. `2024-09-28 07:00:00 | H002 | 3.094 kWh (Ctx_Median=1.984) | Temp=2.25C | Weekend=1 | Off-Peak | Flags=C+`
  2. `2024-09-22 09:00:00 | H001 | 3.077 kWh (Ctx_Median=2.034) | Temp=5.45C | Weekend=1 | Off-Peak | Flags=C+`
  3. `2024-10-27 09:00:00 | H001 | 3.051 kWh (Ctx_Median=2.034) | Temp=2.15C | Weekend=1 | Off-Peak | Flags=C+`
  4. `2024-09-01 08:00:00 | H001 | 3.045 kWh (Ctx_Median=1.985) | Temp=5.58C | Weekend=1 | Off-Peak | Flags=C+`
  5. `2024-09-14 08:00:00 | H001 | 3.045 kWh (Ctx_Median=1.985) | Temp=0.51C | Weekend=1 | Off-Peak | Flags=C+`
- **Top 5 Contextual Low Dips (`C-`):** (Total contextual lows = 24; 3.9% of `C-only`)
  1. `2024-01-31 23:00:00 | H001 | 0.391 kWh (Ctx_Median=1.345) | Temp=19.28C | Weekend=0 | Off-Peak | Flags=C-`
  2. `2024-02-21 16:00:00 | H002 | 0.398 kWh (Ctx_Median=1.294) | Temp=22.45C | Weekend=0 | Off-Peak | Flags=C-`
  3. `2024-01-09 06:00:00 | H002 | 0.447 kWh (Ctx_Median=1.289) | Temp=20.94C | Weekend=0 | Off-Peak | Flags=C-`
  4. `2024-07-01 06:00:00 | H001 | 0.460 kWh (Ctx_Median=1.361) | Temp=13.39C | Weekend=0 | Off-Peak | Flags=C-`
  5. `2024-03-26 17:00:00 | H002 | 0.474 kWh (Ctx_Median=1.327) | Temp=22.01C | Weekend=0 | Peak | Flags=C+` *(Note: exact row flags labeled `C-`)*

4. **Practical Insights & Energy-Saving Recommendations**
1. **Target Evening Peak Hours for Reduction (Household H003 & H001)**
   - **Action:** Implement load curtailment or shift heavy energy usage away from hours 18, 19, 20, and 21, specifically for household `H003` and `H001`.
   - **Supporting Numbers:** Global IQR outliers heavily cluster during hours 18–21 (`268` at hour 18, `249` at hour 19, `260` at hour 20, and `278` at hour 21). Household `H003` generated **670** total unique outliers, including the maximum peak spike of `4.728 kWh` on `2024-10-05 19:00:00`.
   - **Hypothesis / Rationale:** Hypothesis (unmeasured end-use): The heavy concentration of spikes during evening hours combined with cold temperatures (e.g., `3.80°C`) suggests intensive residential space heating or simultaneous evening appliance usage.
2. **Mitigate Cold-Weather Heating Surges (All Households)**
   - **Action:** Review and optimize thermostat settings and heating schedules when outdoor temperatures drop below `5.0°C`.
   - **Supporting Numbers:** **281 out of 1,083** Global IQR outliers (**25.9%**) occurred when `Temperature_C < 5.0C`, and Global IQR outlier temperatures averaged `8.83°C` compared to `15.26°C` for non-outliers. Severe spikes occurred under cold conditions, such as `4.698 kWh` at `1.55°C` on `2024-09-07 21:00:00` (`H003`).
   - **Hypothesis / Rationale:** Hypothesis (unmeasured end-use): Space heating systems activate heavily during low outdoor temperatures, driving extreme demand spikes during peak pricing periods.
3. **Manage Weekend Peak-Hour Routines**
   - **Action:** Spread out high-energy household tasks across weekdays or shift them to off-peak weekend hours, as weekend consumption behavior generates disproportionate extreme anomalies.
   - **Supporting Numbers:** Weekends (`Is_Weekend=1`) account for **775** unique outliers (**62.6%**) and **228 out of 280** extreme Z-score rows (`|Z| > 3`, or **81.4%**). For instance, top spikes like `4.728 kWh` (`2024-10-05 19:00:00`) and `4.698 kWh` (`2024-09-07 21:00:00`) both occurred on weekends.
   - **Hypothesis / Rationale:** Hypothesis (unmeasured end-use): Occupants are home during weekends, leading to concentrated appliance usage and heating loads during evening peak windows.
4. **Investigate Off-Peak Overnight/Morning Baselines (Household H001 & H002)**
   - **Action:** Audit overnight and early morning baseline power draws (hours 0–9 and hour 23) for households `H001` and `H002` to identify unmanaged continuous loads.
   - **Supporting Numbers:** Off-peak hours account for **149** out of **155** contextual-only outliers (`C+`). Examples include `H002` reaching `3.094 kWh` (`Ctx_Median=1.984`) at `2024-09-28 07:00:00` and `H001` reaching `3.077 kWh` (`Ctx_Median=2.034`) at `2024-09-22 09:00:00`.
   - **Hypothesis / Rationale:** Hypothesis (unmeasured end-use): Elevated off-peak consumption points to continuous baseload operation, water heating cycles, or pre-heating equipment running outside standard peak hours.
5. **Control Seasonal Surge Months (August through November)**
   - **Action:** Prepare for high-demand months by conducting energy audits and tuning HVAC/heating controls ahead of August–November.
   - **Supporting Numbers:** Global IQR outliers peak heavily in late summer and autumn: August (`168`), September (`230`), October (`236`), and November (`166`), combining for **800 out of 1,083** Global IQR rows (**73.9%**).
   - **Hypothesis / Rationale:** Hypothesis (unmeasured end-use): Transitioning weather patterns and dropping outdoor temperatures in late-year months trigger increased residential heating demand.
6. **Target Household H003 for Priority Intervention**
   - **Action:** Prioritize household `H003` for personalized energy counseling and automated load management.
   - **Supporting Numbers:** Household `H003` recorded **670** unique outliers (more than `H001`'s **332** and `H002`'s **236** combined), including `193` extreme Z-score rows and an average peak consumption of `2.779 kWh`.
   - **Hypothesis / Rationale:** Hypothesis (unmeasured end-use): Household `H003` exhibits a higher frequency of heavy electrical equipment usage or larger living space heating requirements compared to `H001` and `H002`.

5. **Data Limitations & Measurement Notes**
- **Not determinable from the provided data:** There are no appliance sub-metering records (e.g., specific draw from HVAC, water heaters, or EV chargers), no billing rates, currency values, or $/kWh tariff prices, and no demographic or household size information. Consequently, financial costs and specific end-use appliance identities cannot be calculated or stated as observed facts.

---

## Rule-Based Ground-Truth Verification
- Timestamps cited in report: 17 total -> 15 verified in outlier rows, 2 verified in full dataset bounds, 0 unmatched.
- Household IDs cited: ['H001', 'H002', 'H003'] (unexpected: none).
- 3-decimal kWh values cited: 31 total, 31 match exact dataset Energy_kWh readings (others reflect computed means/medians/bounds from DATASET_SUMMARY).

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
This chunk covers 110 outlier rows for Household 🆔 H001 between 2024-01-11 and 2024-09-07. Peak tariff events dominate with 90 occurrences, alongside 86 weekend events compared to 24 weekdays. Dominant hours concentrate in the evening: hour 20 (26 rows), hour 19 (23 rows), hour 21 (21 rows), and hour 18 (20 rows). Temperatures during these spikes ranged from a min of -0.80°C to a max of 30.49°C (mean 12.04°C). Energy usage spans a min of 0.391 kWh, mean of 3.107 kWh, median of 3.316 kWh, and max of 4.038 kWh, with 92 Global (G) and 10 Extreme Z-Score (Z) flags. The top 3 highest kWh rows are:
* `2024-08-17 18:00:00 | H001 | 4.038 kWh (Ctx_Median=2.712) | Temp=5.49C | Peak | Weekend=1 | Flags=G|Z|C+`
* `2024-09-01 20:00:00 | H001 | 3.960 kWh (Ctx_Median=2.708) | Temp=6.77C | Peak | Weekend=1 | Flags=G|Z`
* `2024-08-31 21:00:00 | H001 | 3.956 kWh (Ctx_Median=2.707) | Temp=6.74C | Peak | Weekend=1 | Flags=G|Z`

### 2. Unusual / Contextual Patterns
The chunk contains 12 contextual highs (`C+`) and 9 contextual low dips (`C-`). The lowest two `C-` dips are:
* `2024-01-31 23:00:00 | H001 | 0.391 kWh (Ctx_Median=1.345) | Temp=19.28C | Off-Peak | Flags=C-`
* `2024-07-01 06:00:00 | H001 | 0.460 kWh (Ctx_Median=1.361) | Temp=13.39C | Off-Peak | Flags=C-`

### 3. Preliminary Practical Takeaways
* **Observation 1:** 81.8% of outlier events (90 of 110) occurred under the Peak tariff, with 78.1% (86 of 110) occurring on weekends. 
* **Observation 2:** Hypothesis (unmeasured end-use): The concentration of peak outliers during evening hours 18–21 (90 total occurrences) and lower temperatures (e.g., 4.038 kWh at 5.49°C) suggests heavy residential space heating or simultaneous evening appliance usage.
### Chunk 2/12 (2024-09-07 19:00:00 to 2024-10-15 18:00:00, 110 rows, via gemini:gemini-3.5-flash-lite)
### 1. Peak Usage & High-Spike Patterns
Across the 110 chunk rows (Household `H001`), energy usage ranged from a min of 2.090 kWh to a max of 4.134 kWh (mean 3.318 kWh, median 3.383 kWh). Dominant outlier hours occurred at hour 20 (24 rows), hour 19 (22 rows), hour 18 (22 rows), and hour 21 (18 rows). Peak tariffs accounted for 87 events versus 23 Off-Peak, and weekends saw more spikes (68) than weekdays (42). Temperatures during these events ranged from a min of 0.28°C to a max of 8.76°C (mean 4.29°C). The top 3 highest kWh events all occurred during Peak hours on weekends:
* `2024-09-21 18:00:00`: 4.134 kWh (Ctx_Median=2.712, Temp=2.81°C, Weekend=1, Flags=G|Z|C+)
* `2024-10-06 20:00:00`: 4.087 kWh (Ctx_Median=2.708, Temp=1.48°C, Weekend=1, Flags=G|Z)
* `2024-10-05 20:00:00`: 4.076 kWh (Ctx_Median=2.708, Temp=4.03°C, Weekend=1, Flags=G|Z)

### 2. Unusual / Contextual Patterns
The chunk contains 29 contextual high (`C+`) flags and 0 contextual low (`C-`) flags. Off-peak outliers frequently triggered `C+` flags above their seasonal medians, such as `2024-09-14 08:00:00` at 3.045 kWh (Ctx_Median=1.985), `2024-09-21 08:00:00` at 3.259 kWh (Ctx_Median=1.985), and `2024-10-06 07:00:00` at 3.407 kWh (Ctx_Median=2.026).

### 3. Preliminary Practical Takeaways
* **Observation:** 79.09% of chunk outliers (87 of 110 rows) occurred under `Peak` tariffs, heavily concentrated between hours 18 and 21 (86 total occurrences across hours 18, 19, 20, and 21). 
* **Hypothesis (unmeasured end-use):** Evening spikes during low temperatures (e.g., 1.48°C at `2024-10-06 20:00:00`) strongly suggest residential space heating or heavy appliance usage overlapping with peak pricing hours.
### Chunk 3/12 (2024-10-15 19:00:00 to 2024-12-15 19:00:00, 110 rows, via gemini:gemini-3.5-flash-lite)
### 1. Peak Usage & High-Spike Patterns
Across the 110 outlier rows for household `H001` (spanning 2024-10-15 to 2024-12-15), energy consumption averaged 3.278 kWh (min=2.110, median=3.340, max=4.117 kWh) under temperatures ranging from 2.03°C to 13.05°C (mean=6.44°C). The vast majority of events occurred during **Peak** tariffs (91 rows) and on **Weekends** (78 rows vs. 32 weekdays). Dominant hours clustered in the evening: hour 18 (25 rows), hour 21 (24 rows), hour 20 (22 rows), and hour 19 (20 rows). Top monthly concentrations occurred in month 11 (49 rows) and month 10 (46 rows). The three highest kWh spikes in this chunk were:
* `2024-10-20 21:00:00` | `H001` | `4.117 kWh` (`Ctx_Median=2.707`) | `Temp=2.92C` | `Peak` | `Weekend=1` | `Flags=G|Z|C+`
* `2024-11-03 19:00:00` | `H001` | `4.110 kWh` (`Ctx_Median=2.699`) | `Temp=5.36C` | `Peak` | `Weekend=1` | `Flags=G|Z|C+`
* `2024-10-19 21:00:00` | `H001` | `4.015 kWh` (`Ctx_Median=2.707`) | `Temp=7.03C` | `Peak` | `Weekend=1` | `Flags=G|Z|C+`

### 2. Unusual / Contextual Patterns
The chunk contains 19 Off-Peak rows flagged with contextual highs (`C+`), indicating elevated usage during normally quiet hours. There are 0 contextual low (`C-`) flags. Example off-peak contextual highs include:
* `2024-10-19 03:00:00` | `H001` | `2.198 kWh` | `Ctx_Median=1.341 kWh` | `Off-Peak` | `Flags=C+`
* `2024-10-26 03:00:00` | `H001` | `2.110 kWh` | `Ctx_Median=1.341 kWh` | `Off-Peak` | `Flags=C+`
* `2024-11-16 00:00:00` | `H001` | `2.192 kWh` | `Ctx_Median=1.341 kWh` | `Off-Peak` | `Flags=C+`

### 3. Preliminary Practical Takeaways
1. **Hypothesis (unmeasured end-use):** Evening peak spikes (hours 18–21) reaching up to 4.117 kWh during cool temperatures (e.g., 2.92°C at `2024-10-20 21:00:00`) suggest intensive space heating or heavy evening appliance usage.
2. Weekend energy anomalies dominate the chunk (78 out of 110 rows, or 70.9%), with off-peak hours occasionally seeing surges over 2.1 kWh above normal baseline medians (e.g., `2.198 kWh` vs. `1.341 kWh` median at `2024-10-19 03:00:00`), indicating unusual overnight activity.
### Chunk 4/12 (2024-01-03 12:00:00 to 2024-12-24 21:00:00, 110 rows, via gemini:gemini-3.5-flash-lite)
### 1. Peak Usage & High-Spike Patterns
The chunk contains **110** total outlier rows spanning from **2024-01-03 12:00:00 to 2024-12-24 21:00:00** across households **{'H002': 108, 'H001': 2}**. High-spike energy usage is heavily concentrated during **Peak** tariffs (**78** rows) and **Weekends** (**79** rows). Dominant outlier hours are led by hour **18** (**24** rows), **21** (**21** rows), and **20** (**17** rows), occurring during months **9** (**43** rows) and **8** (**40** rows) at temperatures ranging from a minimum of **-0.10 °C** to a mean of **8.51 °C**. The highest energy event in the chunk occurred on **2024-09-15 19:00:00** for household **H002** with **4.092 kWh** (Ctx_Median=**2.595**) at **0.41 °C**, flagged as **G|Z|C+** during a **Peak** weekend. Other top spikes include **3.893 kWh** on **2024-09-07 18:00:00** (Temp=**3.83 °C**) and **3.813 kWh** on **2024-08-17 19:00:00** (Temp=**4.97 °C**).

### 2. Unusual / Contextual Patterns
The dataset records **11** contextual low dips (`C-`) and **24** contextual highs (`C+`) alongside **32** **Off-Peak** outlier rows. Notable contextual low dips (`C-`) include **2024-02-21 16:00:00** (**H002**, **0.398 kWh**, Ctx_Median=**1.294 kWh**, Temp=**22.45 °C**, **Off-Peak**) and **2024-01-09 06:00:00** (**H002**, **0.447 kWh**, Ctx_Median=**1.289 kWh**, Temp=**20.94 °C**, **Off-Peak**).

### 3. Preliminary Practical Takeaways
- **Observation:** Peak tariff outliers heavily concentrate in evening hours (hours **18-21** account for **77** total events) during cooler temperatures (mean temperature **8.51 °C**). **Hypothesis (unmeasured end-use):** This surge may be driven by residential heating or evening appliance use during colder weather.
- **Observation:** Off-peak hours exhibit unexpected contextual high spikes (`C+`), such as **2024-09-01 08:00:00** (**H002**, **2.853 kWh**, Ctx_Median=**1.956 kWh**). **Hypothesis (unmeasured end-use):** These deviations indicate shift-heavy appliance operation or water heating outside of standard peak windows.
### Chunk 5/12 (2024-09-21 19:00:00 to 2024-11-23 18:00:00, 110 rows, via gemini:gemini-3.5-flash-lite)
**Peak Usage & High-Spike Patterns**
Chunk 5 contains 110 outlier rows for Household ID `H002` spanning from `2024-09-21 19:00:00` to `2024-11-23 18:00:00`, with energy usage ranging from a min of `2.057 kWh` to a max of `4.285 kWh` (mean: `3.237 kWh`, median: `3.336 kWh`). Dominant outlier hours are concentrated in the evening: hour `21` (`24` rows), hour `20` (`23` rows), and hour `18` (`23` rows), primarily occurring in October (`56` rows) and November (`33` rows). Tariffs are predominantly `Peak` (`90` occurrences) versus `Off-Peak` (`20`), and weekends account for `86` rows compared to `24` weekdays. Temperatures across the chunk range from a min of `0.09°C` to a max of `10.49°C` (mean: `5.06°C`). The top three highest kWh spikes all occurred during `Peak` weekend hours: `2024-09-22 21:00:00` (`4.285 kWh`, Ctx_Median=`2.609`, Temp=`1.99°C`, Flags=`G|Z|C+`), `2024-10-12 21:00:00` (`4.167 kWh`, Ctx_Median=`2.609`, Temp=`2.33°C`, Flags=`G|Z|C+`), and `2024-10-05 21:00:00` (`3.967 kWh`, Ctx_Median=`2.609`, Temp=`4.49°C`, Flags=`G|Z`).

**Unusual / Contextual Patterns**
There are `29` contextual high (`C+`) flags and `0` contextual low (`C-`) flags. Off-peak outliers consistently exceed normal expectations; for example, on `2024-09-22 05:00:00` (`Off-Peak`), energy reached `2.059 kWh` against a contextual median of `1.303 kWh`, and on `2024-10-05 00:00:00` (`Off-Peak`), usage hit `2.277 kWh` against a median of `1.322 kWh`. 

**Preliminary Practical Takeaways**
1. **Hypothesis (unmeasured end-use):** Heavy evening clustering (hours 18–21 account for `90` total occurrences) combined with cold temperatures (mean chunk temperature `5.06°C`, with minimums down to `0.09°C` on `2024-09-21 21:00:00`) strongly suggests increased space heating or evening domestic loads driving global outliers (`87` `G` flags).
2. Off-peak baseline anomalies (`20` `Off-Peak` rows carrying `C+` flags, such as `2024-10-05` at `00:00:00` using `2.277 kWh` vs `1.322 kWh` median) indicate elevated overnight or daytime baseline power draw that warrants investigation into continuous-load appliances.
### Chunk 6/12 (2024-01-04 18:00:00 to 2024-12-28 19:00:00, 110 rows, via gemini:gemini-3.5-flash-lite)
### 1. Peak Usage & High-Spike Patterns
The chunk contains **110 rows** spanning from **2024-01-04 18:00:00 to 2024-12-28 19:00:00** across households **H003 (92 rows)** and **H002 (18 rows)**. Peak tariff events dominate with **105 occurrences** (vs. **5 off-peak**), and **96 rows** occurred on weekends (`Is_Weekend=1`). Energy consumption averaged **3.280 kWh** (max **4.129 kWh**, min **0.620 kWh**, median **3.322 kWh**) across temperatures ranging from **6.15°C to 29.44°C** (mean **21.36°C**). Top hours concentrated heavily in the evening: hour 18 (**29 rows**), hour 21 (**29 rows**), hour 20 (**25 rows**), and hour 19 (**22 rows**), with March (**34 rows**) and April (**23 rows**) showing the highest monthly concentrations. 

The three highest kWh events all occurred during **Peak** tariff on **Weekends (Is_Weekend=1)** with flags **G|Z**:
* **2024-04-21 21:00:00** | H003 | **4.129 kWh** (Ctx_Median=3.079) | Temp=26.59°C
* **2024-03-10 20:00:00** | H003 | **3.777 kWh** (Ctx_Median=3.029) | Temp=27.08°C
* **2024-03-24 18:00:00** | H003 | **3.766 kWh** (Ctx_Median=3.032) | Temp=25.52°C

### 2. Unusual / Contextual Patterns
The dataset recorded **3 C- (contextual low)** dips and **2 C+ (contextual high)** anomalies. The lowest contextual dips were:
* **2024-02-05 16:00:00** | H003 | **0.620 kWh** (Ctx_Median=1.513) | Temp=18.16°C | Off-Peak | Flags=C-
* **2024-02-19 04:00:00** | H003 | **0.688 kWh** (Ctx_Median=1.510) | Temp=20.04°C | Off-Peak | Flags=C-

Contextual highs during off-peak hours included **2024-12-14 23:00:00** (H002, **2.106 kWh**, Ctx_Median=1.306, Temp=6.49°C, Flags=C+) and **2024-04-07 23:00:00** (H003, **2.347 kWh**, Ctx_Median=1.541, Temp=25.98°C, Flags=C+).

### 3. Preliminary Practical Takeaways
1. **Hypothesis (unmeasured end-use):** Heavy clustering of **105 Peak** outlier events between hours 18 to 21 (accounting for **105/110** total rows) strongly suggests heavy evening domestic activity or climate control usage (such as cooling during warm spring days reaching up to **29.44°C** on **2024-04-07 18:00:00**).
2. Weekend usage heavily drives the anomaly profile, with **87.27%** (**96/110 rows**) occurring when `Is_Weekend=1`, indicating that weekend routines generate more extreme consumption deviations than weekdays.
### Chunk 7/12 (2024-05-18 21:00:00 to 2024-08-12 20:00:00, 110 rows, via gemini:gemini-3.5-flash-lite)
**1. Peak Usage & High-Spike Patterns**
This chunk contains 110 outlier rows exclusively for household `H003`, spanning `2024-05-18 21:00:00` to `2024-08-12 20:00:00`. Energy usage averaged `3.431 kWh` (min `0.681 kWh`, median `3.417 kWh`, max `4.125 kWh`). High-spike events were heavily concentrated during Peak tariffs (`105` rows) and weekends (`74` out of 110 rows). Dominant hours occurred in the evening: hour `21` (`30` rows), `19` (`27` rows), `20` (`24` rows), and `18` (`24` rows). Temperatures during these high spikes ranged from a min of `6.23 °C` to a max of `26.48 °C` (mean `12.08 °C`). The top 3 highest kWh rows all occurred during Peak tariff weekends with global (G) and extreme Z-score (Z) flags:
- `2024-08-10 21:00:00 | H003 | 4.125 kWh (Ctx_Median=3.079) | Temp=7.05C | Peak | Weekend=1 | Flags=G|Z`
- `2024-08-03 21:00:00 | H003 | 4.085 kWh (Ctx_Median=3.079) | Temp=6.55C | Peak | Weekend=1 | Flags=G|Z`
- `2024-07-07 18:00:00 | H003 | 4.017 kWh (Ctx_Median=3.032) | Temp=12.82C | Peak | Weekend=1 | Flags=G|Z`

**2. Unusual / Contextual Patterns**
The chunk contains `5` Off-Peak outlier rows, including `3` contextual highs (C+) and `1` contextual low dip (C-). The C- lowest dip occurred at `2024-06-05 06:00:00 | H003 | 0.681 kWh (Ctx_Median=1.527) | Temp=20.98C | Off-Peak | Flags=C-`. The C+ contextual highs occurred during unexpected hours, such as:
- `2024-07-21 06:00:00 | H003 | 2.385 kWh (Ctx_Median=1.527) | Temp=10.43C | Off-Peak | Flags=C+`
- `2024-07-27 23:00:00 | H003 | 2.394 kWh (Ctx_Median=1.541) | Temp=8.77C | Off-Peak | Flags=C+`
- `2024-08-03 03:00:00 | H003 | 2.494 kWh (Ctx_Median=1.542) | Temp=6.84C | Off-Peak | Flags=C+`

**3. Preliminary Practical Takeaways**
- **Observation 1:** `95.45%` of outlier events (`105` out of `110`) occurred under Peak tariffs, specifically targeting evening hours 18 through 21 (`105` total rows combined in those hours). 
- **Hypothesis (unmeasured end-use):** The clustering of peak-hour and low-temperature high spikes (e.g., `4.125 kWh` at `7.05 °C`) suggests possible auxiliary electric space heating or intensive evening domestic routines during colder weather conditions.
### Chunk 8/12 (2024-08-12 21:00:00 to 2024-09-11 20:00:00, 110 rows, via gemini:gemini-3.5-flash-lite)
### 1. Peak Usage & High-Spike Patterns
Across the 110 outlier rows for household **H003** (spanning 2024-08-12 to 2024-09-11), energy usage averaged **3.528 kWh** (median **3.477 kWh**, max **4.698 kWh**). Dominant peak hours occurred at **21:00** (26 rows), **19:00** (25 rows), **18:00** (23 rows), and **20:00** (23 rows). Tariffs were predominantly **Peak** (97 rows vs. 13 Off-Peak), with a weekday/weekend split of **66 weekdays and 44 weekends**. Temperatures ranged from **1.39°C to 12.08°C** (mean **6.18°C**). The three highest kWh spikes all occurred during **Peak** tariffs on weekends with cold temperatures:
* `2024-09-07 21:00:00 | H003 | 4.698 kWh | Temp=1.55C | Peak | Weekend=1 | Flags=G|Z|C+`
* `2024-09-01 21:00:00 | H003 | 4.607 kWh | Temp=2.98C | Peak | Weekend=1 | Flags=G|Z|C+`
* `2024-09-07 18:00:00 | H003 | 4.309 kWh | Temp=2.44C | Peak | Weekend=1 | Flags=G|Z`

### 2. Unusual / Contextual Patterns
The chunk contains 13 **Off-Peak** rows flagged as **C+** (contextual high), representing high consumption during normally quiet hours. There are **0** C- contextual low rows. Notable C+ off-peak outliers include:
* `2024-08-17 15:00:00 | H003 | 2.333 kWh | Off-Peak | C+ | Ctx_Median=1.546`
* `2024-08-22 22:00:00 | H003 | 2.469 kWh | Off-Peak | C+ | Ctx_Median=1.512`
* `2024-08-24 04:00:00 | H003 | 2.475 kWh | Off-Peak | C+ | Ctx_Median=1.510`
* `2024-09-01 06:00:00 | H003 | 2.404 kWh | Off-Peak | C+ | Ctx_Median=1.527`

### 3. Preliminary Practical Takeaways
1. **Hypothesis (unmeasured end-use):** Heavy energy spikes heavily concentrate between hours 18:00 and 21:00 (97 total peak rows) alongside dropping temperatures (min **1.39°C**), suggesting intensive residential heating or evening appliance clustering.
2. Off-peak anomalies occur during unusual hours (e.g., `2024-08-24 04:00:00` at **2.475 kWh** vs. a **1.510 kWh** median), indicating unexpected overnight baseload activity.
### Chunk 9/12 (2024-09-11 21:00:00 to 2024-10-07 18:00:00, 110 rows, via gemini:gemini-3.5-flash-lite)
### 1. Peak Usage & High-Spike Patterns
Chunk 9 spans from `2024-09-11 21:00:00` to `2024-10-07 18:00:00` across `110` rows, entirely for Household `H003`. Energy consumption averages `3.638 kWh` (median `3.657 kWh`, min `2.303 kWh`, max `4.728 kWh`). Peak tariff events dominate with `96` occurrences versus `14` Off-Peak, and weekdays account for `64` rows compared to `46` on weekends. Temperatures range from `-0.20°C` to `10.19°C` (mean `4.75°C`). Dominant outlier hours are concentrated in the evening: hour `21` (`25` rows), hour `18` (`24` rows), hour `20` (`24` rows), and hour `19` (`23` rows). The top 3 highest kWh rows are all on weekends under Peak tariff:
- `2024-10-05 19:00:00 | H003 | 4.728 kWh (Ctx_Median=3.004) | Temp=3.80C | Peak | Weekend=1 | Flags=G|Z|C+`
- `2024-10-05 18:00:00 | H003 | 4.513 kWh (Ctx_Median=3.032) | Temp=1.02C | Peak | Weekend=1 | Flags=G|Z|C+`
- `2024-09-15 20:00:00 | H003 | 4.512 kWh (Ctx_Median=3.029) | Temp=2.99C | Peak | Weekend=1 | Flags=G|Z|C+`

### 2. Unusual / Contextual Patterns
There are `13` contextual high (`C+`) flags and `0` contextual low (`C-`) flags. Off-peak outliers feature significant contextual elevations above normal seasonal medians, such as:
- `2024-09-22 07:00:00 | H003 | 3.773 kWh (Ctx_Median=2.264) | Temp=1.35C | Off-Peak | Weekend=1 | Flags=G|Z|C+`
- `2024-10-05 09:00:00 | H003 | 3.830 kWh (Ctx_Median=2.289) | Temp=0.11C | Off-Peak | Weekend=1 | Flags=G|Z|C+`
- `2024-09-21 23:00:00 | H003 | 2.481 kWh (Ctx_Median=1.541) | Temp=1.75C | Off-Peak | Weekend=1 | Flags=C+`

### 3. Preliminary Practical Takeaways
1. **Hypothesis (unmeasured end-use):** Heavy evening energy spikes (e.g., `4.728 kWh` at `2024-10-05 19:00:00`) coinciding with cold temperatures (`3.80°C`) suggest intensive residential heating or heavy appliance use during peak evening hours (`18:00` to `21:00`, representing `96` out of `110` chunk rows).
2. Off-peak anomalies like `3.830 kWh` at `2024-10-05 09:00:00` exceed the contextual median (`2.289 kWh`) by `1.541 kWh` during freezing conditions (`0.11°C`), indicating potential unmanaged morning pre-heating or shift in baseline loads.
### Chunk 10/12 (2024-10-07 19:00:00 to 2024-11-02 08:00:00, 110 rows, via gemini:gemini-3.5-flash-lite)
### 1. Peak Usage & High-Spike Patterns
Chunk 10 contains 110 outlier rows exclusively for household `H003`, spanning `2024-10-07 19:00:00` to `2024-11-02 08:00:00`. Energy usage ranges from a min of `2.324 kWh` to a max of `4.605 kWh` (mean: `3.541 kWh`, median: `3.540 kWh`). Dominant outlier concentration occurs during evening hours: hour `19` has `26` events, hour `21` has `25`, hour `20` has `22`, and hour `18` has `20`. Outliers predominantly happen under `Peak` tariff (`94` events vs `16` `Off-Peak`) and on weekdays (`Is_Weekend: 0` has `70` events vs `40` on weekends). Temperatures range from `0.22°C` to `10.61°C` (mean `5.08°C`). The top 3 highest kWh rows are:
- `2024-10-12 19:00:00 | H003 | 4.605 kWh (Ctx_Median=3.004) | Temp=1.06C | Peak | Weekend=1 | Flags=G|Z|C+`
- `2024-10-27 19:00:00 | H003 | 4.560 kWh (Ctx_Median=3.004) | Temp=3.40C | Peak | Weekend=1 | Flags=G|Z|C+`
- `2024-10-12 18:00:00 | H003 | 4.521 kWh (Ctx_Median=3.032) | Temp=3.56C | Peak | Weekend=1 | Flags=G|Z|C+`

### 2. Unusual / Contextual Patterns
There are `13` contextual high (`C+`) flags and `0` contextual low (`C-`) flags. Off-peak and daytime contextual spikes significantly exceed normal seasonal medians (`Ctx_Median_kWh`), such as:
- `2024-10-12 06:00:00 | H003 | 2.525 kWh | Temp=4.34C | Off-Peak | Weekend=1 | Flags=C+ | Ctx_Median_kWh=1.527`
- `2024-10-13 04:00:00 | H003 | 2.430 kWh | Temp=4.78C | Off-Peak | Weekend=1 | Flags=C+ | Ctx_Median_kWh=1.510`
- `2024-10-20 12:00:00 | H003 | 2.606 kWh | Temp=1.65C | Off-Peak | Weekend=1 | Flags=C+ | Ctx_Median_kWh=1.519`

### 3. Preliminary Practical Takeaways
1. **Hypothesis (unmeasured end-use):** Heavy evening clustering (70.9% of events across hours 18–21) combined with cooler temperatures (mean `5.08°C`) suggests intensive space heating or evening domestic routines driving peak loads up to `4.605 kWh`.
2. Outlier severity is heavily front-loaded into October (`106` of `110` rows in Month `10`), with `100` global IQR (`G`) flags and `40` extreme Z-score (`Z`) flags, indicating concentrated high-energy anomalies during cold snaps.
### Chunk 11/12 (2024-11-02 18:00:00 to 2024-12-08 18:00:00, 110 rows, via gemini:gemini-3.5-flash-lite)
### 1. Peak Usage & High-Spike Patterns
Chunk 11 covers 110 outlier rows exclusively for Household **H003** from **2024-11-02 18:00:00** to **2024-12-08 18:00:00**. Energy consumption has a mean of **3.490 kWh** (median **3.466 kWh**, min **2.268 kWh**, max **4.347 kWh**) across temperatures ranging from **2.31 °C** to **13.84 °C** (mean **8.06 °C**). High-spike events are heavily concentrated during **Peak** tariff hours (**100** out of 110 rows), specifically dominating hours **18** (**28** rows), **21** (**27** rows), **20** (**23** rows), and **19** (**22** rows). The split between weekdays (`Is_Weekend: 0`) and weekends (`Is_Weekend: 1`) is nearly even at **56** and **54** rows, respectively. Out of **103** global IQR outliers (`G`) and **33** extreme Z-score events (`Z`), the top 3 highest kWh rows all occurred during Peak weekend hours:
* **2024-11-03 20:00:00** | **H003** | **4.347 kWh** (Ctx_Median=**3.029**) | Temp=**6.73 °C** | Peak | Weekend=**1** | Flags=**G|Z**
* **2024-11-02 20:00:00** | **H003** | **4.302 kWh** (Ctx_Median=**3.029**) | Temp=**4.85 °C** | Peak | Weekend=**1** | Flags=**G|Z**
* **2024-11-24 20:00:00** | **H003** | **4.263 kWh** (Ctx_Median=**3.029**) | Temp=**6.10 °C** | Peak | Weekend=**1** | Flags=**G|Z**

### 2. Unusual / Contextual Patterns
The chunk contains **10** Off-Peak rows, all flagged with contextual highs (`C+`), representing usage well above expected seasonal medians during normally quiet hours. Examples include:
* **2024-11-03 03:00:00** | **H003** | **2.456 kWh** (Ctx_Median=**1.542 kWh**) | Temp=**3.86 °C** | Off-Peak | Flags=**C+**
* **2024-11-07 23:00:00** | **H003** | **2.268 kWh** (Ctx_Median=**1.541 kWh**) | Temp=**8.89 °C** | Off-Peak | Flags=**C+**
* **2024-11-09 05:00:00** | **H003** | **2.469 kWh** (Ctx_Median=**1.536 kWh**) | Temp=**2.31 °C** | Off-Peak | Flags=**C+**
There are **0** contextual low dips (`C-`) present in this dataset.

### 3. Preliminary Practical Takeaways
1. Peak-hour clustering accounts for **100** out of **110** outlier events, particularly between hours 18 and 21 where energy spikes reach up to **4.347 kWh**. *Hypothesis (unmeasured end-use):* This evening concentration may be driven by heavy domestic appliance use or residential heating coinciding with dropping outdoor temperatures.
2. Off-peak anomalies occur during cold intervals, such as **2.469 kWh** consumed at **2024-11-09 05:00:00** when the temperature dipped to **2.31 °C** (Ctx_Median=**1.536 kWh**). *Hypothesis (unmeasured end-use):* Overnight base loads or thermal storage systems may activate during low-temperature conditions.
### Chunk 12/12 (2024-12-08 19:00:00 to 2024-12-29 21:00:00, 28 rows, via gemini:gemini-3.5-flash-lite)
### Peak Usage & High-Spike Patterns
All **28** outlier rows in this chunk belong to household `H003` under `Peak` tariff type, spanning from `2024-12-08 19:00:00` to `2024-12-29 21:00:00`. Energy usage ranges from a min of **3.184 kWh** to a max of **3.997 kWh** (mean: **3.477 kWh**, median: **3.424 kWh**). Dominant hours are concentrated in the evening: hour 21 (**8** rows), hour 19 (**7** rows), hour 20 (**7** rows), and hour 18 (**6** rows). Weekend events account for **24** rows, while weekdays comprise **4** rows. Temperatures range from a min of **7.46°C** to a max of **17.00°C** (mean: **12.89°C**). The top 3 highest kWh rows are:
* `2024-12-15 19:00:00` | `H003` | **3.997 kWh** (Ctx_Median=`3.004`) | Temp=`7.54°C` | `Peak` | Weekend=`1` | Flags=`G|Z`
* `2024-12-21 21:00:00` | `H003` | **3.826 kWh** (Ctx_Median=`3.079`) | Temp=`13.88°C` | `Peak` | Weekend=`1` | Flags=`G|Z`
* `2024-12-15 18:00:00` | `H003` | **3.817 kWh** (Ctx_Median=`3.032`) | Temp=`7.46°C` | `Peak` | Weekend=`1` | Flags=`G|Z`

### Unusual / Contextual Patterns
All **28** rows are flagged as global IQR outliers (`G`), with **5** rows also triggering extreme Z-score flags (`Z`). There are **0** contextual low (`C-`) or contextual high (`C+`) flags. However, comparing observed `Energy_kWh` against `Ctx_Median_kWh`, every single outlier row exceeds its normal seasonal median for that exact hour (e.g., `2024-12-15 19:00:00` reached **3.997 kWh** against a `Ctx_Median_kWh` of **3.004 kWh**).

### Preliminary Practical Takeaways
1. **Hypothesis (unmeasured end-use):** Evening peak spikes between hours 18 and 21—especially on weekends (**24** of **28** rows)—may be driven by intensive household appliance or heating usage during colder temperatures (such as the minimum chunk temperature of **7.46°C** on `2024-12-15 18:00:00` at **3.817 kWh**).
2. All outlier events occur exclusively under `Peak` tariffs for household `H003`, where consumption consistently exceeds the normal median (`Ctx_Median_kWh`), peaking at **3.997 kWh** on `2024-12-15 19:00:00`, indicating potential for load-shifting outside the 18–21 peak hour block.
</details>
