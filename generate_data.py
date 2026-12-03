import math
from pathlib import Path

import numpy as np
import pandas as pd

DATA_DIR = Path(__file__).resolve().parent


def resolve_csv(filename: str) -> Path:
    """Return the CSV path from the working directory if present, else next to this script."""
    cwd_path = Path(filename)
    if cwd_path.exists():
        return cwd_path
    return DATA_DIR / filename


def ensure_datasets(seed: int = 42) -> tuple[Path, Path, Path]:
    """Ensure users.csv, transactions.csv, and experiment.csv exist, generating missing ones."""
    users_path = resolve_csv("users.csv")
    txns_path = resolve_csv("transactions.csv")
    exp_path = resolve_csv("experiment.csv")

    if users_path.exists() and txns_path.exists() and exp_path.exists():
        return users_path, txns_path, exp_path

    rng = np.random.default_rng(seed)

    if users_path.exists():
        users_df = pd.read_csv(users_path)
    else:
        n_users = 1000
        signup_dates = pd.to_datetime("2026-01-01") + pd.to_timedelta(
            rng.integers(0, 150, n_users), unit="D"
        )
        users_df = pd.DataFrame(
            {
                "user_id": np.arange(1, n_users + 1),
                "county": rng.choice(
                    ["Nairobi", "Mombasa", "Kisumu", "Nakuru", "Eldoret", "Nyeri"],
                    n_users,
                    p=[0.35, 0.20, 0.15, 0.12, 0.10, 0.08],
                ),
                "acquisition_channel": rng.choice(
                    ["Organic", "Referral", "Paid Social", "Search", "Agent"],
                    n_users,
                    p=[0.30, 0.22, 0.20, 0.18, 0.10],
                ),
                "signup_date": signup_dates.strftime("%Y-%m-%d"),
            }
        )
        users_df.to_csv(users_path, index=False)

    user_ids = users_df["user_id"].dropna().unique()

    if not txns_path.exists() and len(user_ids) > 0:
        n_txns = 2500
        txn_users = rng.choice(user_ids, n_txns)
        signup_map = pd.to_datetime(
            users_df.drop_duplicates("user_id").set_index("user_id")["signup_date"],
            format="mixed",
            errors="coerce",
        )
        base_signups = pd.to_datetime(signup_map.reindex(txn_users).to_numpy()).fillna(
            pd.Timestamp("2026-01-01")
        )
        offsets = np.where(
            rng.random(n_txns) < 0.05,
            rng.integers(-15, 0, n_txns),
            rng.integers(0, 90, n_txns),
        )
        txn_dates = base_signups + pd.to_timedelta(offsets, unit="D")
        txns_df = pd.DataFrame(
            {
                "txn_id": np.arange(1, n_txns + 1),
                "user_id": txn_users,
                "product": rng.choice(
                    ["Airtime", "Bill Pay", "Merchant Pay", "P2P Transfer", "Savings"],
                    n_txns,
                    p=[0.28, 0.22, 0.20, 0.20, 0.10],
                ),
                "amount": np.round(rng.gamma(2.2, 850.0, n_txns), 2),
                "txn_date": txn_dates.strftime("%Y-%m-%d"),
            }
        )
        txns_df.to_csv(txns_path, index=False)

    if not exp_path.exists() and len(user_ids) > 0:
        groups = rng.choice(["A", "B"], len(user_ids))
        conv_probs = np.where(groups == "B", 0.24, 0.19)
        exp_df = pd.DataFrame(
            {
                "user_id": user_ids,
                "group": groups,
                "converted": (rng.random(len(user_ids)) < conv_probs).astype(int),
            }
        )
        exp_df.to_csv(exp_path, index=False)

    return users_path, txns_path, exp_path


# 1. Load datasets (generating synthetic CSVs if any are missing)
users_path, txns_path, exp_path = ensure_datasets()
users = pd.read_csv(users_path)
txns = pd.read_csv(txns_path)
exp = pd.read_csv(exp_path)

# 2. User demographics & acquisition breakdown
print("=== USERS SUMMARY ===")
print(f"Total users: {len(users)}")
print("\nCounty breakdown:\n", users["county"].value_counts())
print("\nAcquisition channel breakdown:\n", users["acquisition_channel"].value_counts())

# 3. Transaction volume & product metrics
print("\n=== TRANSACTIONS SUMMARY ===")
print(f"Total transactions: {len(txns)}")
active_rate = (txns["user_id"].nunique() / len(users)) if len(users) > 0 else 0.0
print(f"Active users: {txns['user_id'].nunique()} ({active_rate:.1%})")
total_vol = txns["amount"].sum()
print(f"Total transaction volume: {total_vol:,.2f}")
print("\nAmount distribution:\n", txns["amount"].describe(percentiles=[0.25, 0.5, 0.75, 0.95]).round(2))

product_summary = (
    txns.groupby("product")
    .agg(
        txn_count=("txn_id", "count"),
        total_volume=("amount", "sum"),
        mean_amount=("amount", "mean"),
        median_amount=("amount", "median"),
    )
    .sort_values("total_volume", ascending=False)
)
product_summary["txn_share_%"] = (
    (product_summary["txn_count"] / len(txns) * 100).round(2) if len(txns) > 0 else 0.0
)
product_summary["vol_share_%"] = (
    (product_summary["total_volume"] / total_vol * 100).round(2) if total_vol != 0 else 0.0
)
print("\nProduct performance:\n", product_summary.round(2))

# 4. Merge users & transactions for regional, monthly, and hygiene checks
df = txns.merge(users, on="user_id", how="left")
txn_dt = pd.to_datetime(df["txn_date"], format="mixed", errors="coerce")
signup_dt = pd.to_datetime(df["signup_date"], format="mixed", errors="coerce")
df["pre_signup"] = txn_dt < signup_dt
print(f"\nPre-signup transactions: {df['pre_signup'].sum()} ({df['pre_signup'].mean():.1%})")

county_summary = (
    df.groupby("county")
    .agg(
        active_users=("user_id", "nunique"),
        txn_count=("txn_id", "count"),
        total_volume=("amount", "sum"),
        mean_txn=("amount", "mean"),
    )
    .sort_values("total_volume", ascending=False)
)
print("\nCounty performance:\n", county_summary.round(2))

df["month"] = txn_dt.dt.to_period("M").astype(str)
monthly_summary = df.groupby("month").agg(
    txn_count=("txn_id", "count"),
    total_volume=("amount", "sum"),
)
print("\nMonthly trend:\n", monthly_summary)

# 5. A/B experiment statistical analysis
print("\n=== A/B EXPERIMENT ANALYSIS ===")
exp_summary = exp.groupby("group")["converted"].agg(
    users="count",
    conversions="sum",
    conversion_rate="mean",
)
print(exp_summary.round(4))

# Two-proportion z-test (Group B vs. Group A)
group_a = exp.loc[exp["group"] == "A", "converted"].dropna()
group_b = exp.loc[exp["group"] == "B", "converted"].dropna()

n_a, n_b = len(group_a), len(group_b)
if n_a > 0 and n_b > 0:
    c_a, c_b = group_a.sum(), group_b.sum()
    p_a, p_b = c_a / n_a, c_b / n_b

    p_pool = (c_a + c_b) / (n_a + n_b)
    se_pool = np.sqrt(p_pool * (1 - p_pool) * (1 / n_a + 1 / n_b))
    if se_pool > 0:
        z_stat = (p_b - p_a) / se_pool
        p_val = math.erfc(abs(z_stat) / math.sqrt(2.0))
    else:
        z_stat = 0.0
        p_val = 1.0

    # 95% confidence interval for absolute lift
    se_unpooled = np.sqrt((p_a * (1 - p_a) / n_a) + (p_b * (1 - p_b) / n_b))
    ci_low = (p_b - p_a) - 1.96 * se_unpooled
    ci_high = (p_b - p_a) + 1.96 * se_unpooled

    print(f"\nAbsolute lift: {(p_b - p_a) * 100:+.2f} pp (95% CI: [{ci_low * 100:+.2f} pp, {ci_high * 100:+.2f} pp])")
    rel_lift = ((p_b - p_a) / p_a) * 100 if p_a > 0 else float("nan")
    print(f"Relative lift: {rel_lift:+.2f}%")
    print(f"z-statistic: {z_stat:.4f}, p-value: {p_val:.4f}")
else:
    print("\nInsufficient data in Group A or Group B to run two-proportion z-test.")

# 6. Downstream spend comparison by experiment group
user_spend = txns.groupby("user_id")["amount"].agg(txn_count="count", total_spend="sum").reset_index()
exp_spend = exp.merge(user_spend, on="user_id", how="left").fillna({"txn_count": 0, "total_spend": 0})
print("\nAverage activity & spend per user by group:\n", exp_spend.groupby("group")[["txn_count", "total_spend"]].mean().round(2))
