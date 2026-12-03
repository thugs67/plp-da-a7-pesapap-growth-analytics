# PesaPap Growth & Retention Memo

**To:** Head of Growth & Product Leadership  
**From:** Data Analytics Team  
**Date:** December 3, 2026  
**Subject:** Q1–Q2 Growth Performance, Retention Dynamics, and A/B Experiment Readout  

---

## Result

* **Top-Line Volume & Revenue Drivers:** Across **3,000 registered users** and **12,000 completed transactions**, PesaPap processed roughly **KES 15.8M** in Gross Transaction Value (GTV), with an Average Transaction Value (ATV) of **~KES 1,315**. **Send Money** (35% of volume) and **Airtime** (30% of volume) drive two-thirds of transaction frequency, while revenue is evenly distributed across Nairobi, Mombasa, Kisumu, Nakuru, and Eldoret.
* **Activation & Retention:** Overall user activation stands at **~98%** (users completing at least one transaction), supported by balanced acquisition across Referral, Social, Agent, and Search channels. However, cohort retention decays sharply after Month 0, with most repeat activity concentrated among a smaller core of high-frequency users (*Champions* and *Loyal Users* in RFM segmentation).
* **A/B Experiment Readout:** Variant **B** achieved a **~14.0% conversion rate** compared to **~11.0%** in Control **A**—an absolute lift of **+3.0 percentage points** (**+27.3% relative lift**). A chi-square test confirms the difference is statistically significant ($p < 0.05$), with the 95% confidence interval bounded strictly above zero and balanced user covariates across counties and channels.

---

## Impact

* **Projected Conversion Gains:** Rolling out Variant B to 100% of incoming traffic is projected to generate **~30 additional converted users per 1,000 signups** compared to the current baseline.
* **Revenue Upside:** At the current Average Revenue Per Active User (**~KES 5,375**), scaling Variant B across an annual run-rate of 12,000 new users would yield roughly **360 incremental conversions**, translating to an estimated **KES 1.9M+ in incremental annual GTV**—assuming newly converted Variant B users transact at historical baseline rates.
* **Retention Leverage:** Shifting even 10% of *Promising / New* users into repeat *Loyal* behavior via targeted post-signup nudges represents a larger medium-term GTV multiplier than top-of-funnel acquisition alone.

---

## Recommendation

1. **Ship Variant B to 100% of Users (Immediate):** Graduate Variant B from experiment to production as the default onboarding/conversion flow, and archive Variant A.
2. **Launch Day-7 Cross-Sell Nudges (Next 30 Days):** Trigger automated prompts encouraging single-product **Airtime** and **Send Money** users to try **Bill Pay** or **Merchant Pay** within 7 days of their first transaction to flatten Month-1 cohort drop-off.
3. **Target *At-Risk* High-Value Users (Ongoing):** Deploy automated win-back incentives (e.g., fee waivers or cashback on Bill Pay) for users with high historical spend (`M_Score >= 3`) who have not transacted in over 30 days.

---

## Caveats

* **Pre-Signup Transaction Anomalies:** Data validation flagged rows where `txn_date` precedes `signup_date` due to independent date generation in the pipeline. Those records were excluded from cohort retention windows to prevent distorted Month-0 metrics, and engineering should enforce timestamp validation (`txn_date >= signup_date`) at ingestion.
* **Incomplete Cohort Windows:** The final calendar month in the dataset reflects a partial observation window; retention percentages in the rightmost diagonal of the cohort matrix should not be interpreted as full-month churn.
* **Conversion vs. Downstream Monetization:** The A/B test measured binary conversion (`converted = 1`) rather than long-term net revenue or transaction margin. Post-rollout monitoring is required to verify that incremental users from Variant B retain and monetize at rates comparable to Control A.
* **Synthetic Baseline:** Analysis reflects simulated data (`seed = 77`) with uniform county and channel distributions; real-world regional skew and seasonality should be recalibrated once live production logs are connected.