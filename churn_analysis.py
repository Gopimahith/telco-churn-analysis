"""Clean the Telco customer data, measure churn by segment, and save tables, charts and a Power BI file.

Usage: python churn_analysis.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

BASE = Path(__file__).parent
OUTPUTS = BASE / "outputs"
TENURE_ORDER = ["0-12 months", "13-24 months", "25-48 months", "49-72 months"]
SEGMENTS = ["Contract", "TenureBand", "InternetService", "TechSupport", "OnlineSecurity",
            "PaymentMethod", "SeniorCitizen", "Partner", "gender"]


def load_and_clean():
    """Read the raw file, fix the data problems, and add the columns used in the analysis."""
    df = pd.read_csv(BASE / "data" / "Telco-Customer-Churn.csv")
    assert df["customerID"].is_unique, "Repeated customer ids"

    # 11 customers with 0 months of tenure have a blank TotalCharges: they have not been billed yet.
    df["TotalCharges"] = pd.to_numeric(df["TotalCharges"], errors="coerce")
    blank = df["TotalCharges"].isna()
    assert (df.loc[blank, "tenure"] == 0).all(), "Blank charges on a billed customer"
    df.loc[blank, "TotalCharges"] = 0

    df["SeniorCitizen"] = df["SeniorCitizen"].map({0: "No", 1: "Yes"})
    df["ChurnFlag"] = (df["Churn"] == "Yes").astype(int)
    df["TenureBand"] = pd.cut(df["tenure"], [-1, 12, 24, 48, 72], labels=TENURE_ORDER)
    df["TenureOrder"] = df["TenureBand"].cat.codes + 1
    # High risk = can leave at any time and is still in the first year.
    df["HighRisk"] = ((df["Contract"] == "Month-to-month") & (df["tenure"] <= 12)).map({True: "Yes", False: "No"})
    return df


def churn_by(df, columns):
    """Customers, churned customers, churn rate and monthly revenue lost for each group."""
    table = df.groupby(columns, observed=True).agg(
        customers=("ChurnFlag", "size"),
        churned=("ChurnFlag", "sum"),
        churn_rate_pct=("ChurnFlag", "mean"),
    )
    table["churn_rate_pct"] = (100 * table["churn_rate_pct"]).round(1)
    lost = df[df["ChurnFlag"] == 1].groupby(columns, observed=True)["MonthlyCharges"].sum()
    table["monthly_revenue_lost"] = lost.reindex(table.index).fillna(0).round(2)
    return table.reset_index()


def summary(df):
    """The headline numbers."""
    churned = df[df["ChurnFlag"] == 1]
    risk = df[df["HighRisk"] == "Yes"]
    still_active = risk[risk["ChurnFlag"] == 0]
    rows = [
        ("Customers", len(df)),
        ("Churned customers", len(churned)),
        ("Churn rate (%)", 100 * len(churned) / len(df)),
        ("Monthly revenue of all customers ($)", df["MonthlyCharges"].sum()),
        ("Monthly revenue lost to churn ($)", churned["MonthlyCharges"].sum()),
        ("Share of monthly revenue lost (%)", 100 * churned["MonthlyCharges"].sum() / df["MonthlyCharges"].sum()),
        ("High-risk customers", len(risk)),
        ("High-risk share of customers (%)", 100 * len(risk) / len(df)),
        ("High-risk churn rate (%)", 100 * risk["ChurnFlag"].mean()),
        ("High-risk share of all churn (%)", 100 * risk["ChurnFlag"].sum() / len(churned)),
        ("High-risk customers still active", len(still_active)),
        ("Monthly revenue of those still active ($)", still_active["MonthlyCharges"].sum()),
    ]
    return pd.DataFrame(rows, columns=["metric", "value"]).round(2)


def save_charts(df):
    """Churn rate by contract, tenure, internet service and tech support, with the overall rate marked."""
    panels = [("Contract", "Contract"), ("TenureBand", "Time as a customer"),
              ("InternetService", "Internet service"), ("TechSupport", "Tech support")]
    overall = 100 * df["ChurnFlag"].mean()
    fig, axes = plt.subplots(2, 2, figsize=(11, 6.5))
    for ax, (column, title) in zip(axes.flat, panels):
        table = churn_by(df, column)
        names = table[column].astype(str)
        ax.barh(names, table["churn_rate_pct"], color="#2a78d6", height=0.55)
        for i, rate in enumerate(table["churn_rate_pct"]):
            ax.text(rate + 1, i, f"{rate:.1f}%", va="center", color="#333333",
                    bbox={"facecolor": "white", "edgecolor": "none", "pad": 1})
        ax.axvline(overall, color="#888888", linewidth=1, linestyle="--", zorder=0)
        ax.set_title(title, loc="left", fontweight="bold")
        ax.set_xlim(0, 60)
        ax.xaxis.set_visible(False)
        ax.tick_params(left=False)
        ax.invert_yaxis()
        ax.spines[["top", "right", "bottom"]].set_visible(False)
    fig.suptitle(f"Churn rate by segment (dashed line = overall {overall:.1f}%)", x=0.02, ha="left", fontsize=14)
    fig.tight_layout(rect=(0, 0, 1, 0.97), h_pad=2)
    fig.savefig(OUTPUTS / "churn_by_segment.png", dpi=150)
    plt.close(fig)


def main():
    OUTPUTS.mkdir(exist_ok=True)
    (BASE / "powerbi").mkdir(exist_ok=True)
    df = load_and_clean()

    headline = summary(df)
    headline.to_csv(OUTPUTS / "summary.csv", index=False)
    print(headline.to_string(index=False))

    tables = [churn_by(df, s).rename(columns={s: "group"}).assign(segment=s) for s in SEGMENTS]
    result = pd.concat(tables)[["segment", "group", "customers", "churned", "churn_rate_pct", "monthly_revenue_lost"]]
    result.to_csv(OUTPUTS / "churn_by_segment.csv", index=False)

    # Checks that a pattern is not just caused by the type of contract.
    churn_by(df, ["Contract", "TenureBand"]).to_csv(OUTPUTS / "churn_by_contract_and_tenure.csv", index=False)
    with_internet = df[df["InternetService"] != "No"]
    churn_by(with_internet, ["Contract", "TechSupport"]).to_csv(
        OUTPUTS / "churn_by_contract_and_support.csv", index=False)

    save_charts(df)
    df.to_csv(BASE / "powerbi" / "telco_churn_clean.csv", index=False)


if __name__ == "__main__":
    main()
