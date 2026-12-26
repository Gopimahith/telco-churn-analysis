# Customer Churn Analysis (Telco)

Why do customers leave a telecom company, and who should it contact first? A Python analysis of 7,043 customers.

> The data is IBM's public sample data set, not records from a real company.

![Churn by segment](outputs/churn_by_segment.png)

## Findings

- **26.5% of customers left**, taking 30.5% of monthly revenue with them ($139,131 of $456,117). The customers who leave pay more than average.
- **Contract type matters most.** Churn is 42.7% on month-to-month contracts, 11.3% on one-year and 2.8% on two-year contracts.
- **The first year is the risky one.** Customers in their first 12 months churn at 47.4%, against 9.5% after four years.
- **One group explains most of the problem.** Month-to-month customers in their first year are 28% of customers but 55% of all churn, and 51% of them left.
- **Tech support goes with lower churn**, even on the same contract: among month-to-month internet customers, 30.7% with support left against 50.4% without it.

## What I would recommend

1. Contact the 970 month-to-month, first-year customers who are still active. They pay $47,785 a month.
2. Offer them a discount for moving to a one-year contract, and test it on part of the group first.
3. Include tech support free for the first few months and measure the effect.

## Limits

- The data is a single snapshot. It shows which groups leave more often, not what makes them leave, so the recommendations should be tested.
- Customers who choose long contracts may already be more loyal.

## Data cleaning

- 11 customers had a blank `TotalCharges`. All 11 have 0 months of tenure, so they had not been billed yet and the value was set to 0.
- No repeated customer ids.
- Added columns for tenure band, churn flag and high-risk group.

## How to run

```
pip install -r requirements.txt
python churn_analysis.py
```

Tables and the chart are saved in `outputs/`. A clean file for Power BI is saved in `powerbi/`.

## Data

`Telco-Customer-Churn.csv` from [IBM/telco-customer-churn-on-icp4d](https://github.com/IBM/telco-customer-churn-on-icp4d) (Apache 2.0 licence).
