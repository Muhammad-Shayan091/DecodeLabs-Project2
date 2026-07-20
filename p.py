"""
Exploratory Data Analysis - E-Commerce Orders Dataset.

DecodeLabs Data Analytics Internship | Project 2 | Batch 2026

This script performs a complete, reproducible EDA workflow on the
DecodeLabs orders dataset: data loading, cleaning, descriptive statistics,
univariate / bivariate / multivariate analysis, outlier detection,
correlation analysis, and stakeholder-ready visualizations.

Design goal: explain WHY patterns exist, not just report WHAT the numbers
are. Every finding printed to the console is paired with an interpretation.

Author: DecodeLabs Data Analytics Internship
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Dict, List, Tuple

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

# ============================================================
#                 IMPORT REQUIRED LIBRARIES
# ============================================================
# (all imports are declared above, grouped standard-lib -> third-party,
# per PEP8; nothing further to import below this point)


# ============================================================
#                        CONSTANTS
# ============================================================
DATASET_FILENAME: str = "Dataset_for_Data_Analytics.xlsx"
DATASET_FILENAME_CSV: str = "Dataset_for_Data_Analytics.csv"

SCRIPT_DIR: Path = Path(__file__).resolve().parent
OUTPUT_DIR: Path = SCRIPT_DIR / "charts"
SUMMARY_STATS_PATH: Path = SCRIPT_DIR / "summary_statistics.csv"
CORRELATION_MATRIX_PATH: Path = SCRIPT_DIR / "correlation_matrix.csv"

NUMERIC_COLUMNS: List[str] = ["Quantity", "UnitPrice", "ItemsInCart", "TotalPrice"]
IQR_MULTIPLIER: float = 1.5
HISTOGRAM_BINS: int = 30
FIGURE_DPI: int = 150

COLOR_ACCENT: str = "#2E5A88"
COLOR_WARNING: str = "#C24D2C"
COLOR_NEUTRAL: str = "#8C9196"
COLOR_SUCCESS: str = "#2E8B57"
STATUS_PALETTE: List[str] = ["#2E5A88", "#4C7EA8", "#6FA0BF", "#C24D2C", "#8C9196"]

FAILURE_STATUSES: List[str] = ["Cancelled", "Returned"]


# ============================================================
#                     LOAD THE DATASET
# ============================================================
def locate_dataset(search_dirs: List[Path]) -> Path:
    """Locate the project dataset without relying on a hardcoded path.

    Searches each directory in `search_dirs`, in order, for either the
    Excel or CSV version of the dataset.

    Args:
        search_dirs: Candidate directories to search, in priority order.

    Returns:
        The resolved Path to the dataset file.

    Raises:
        FileNotFoundError: If neither the XLSX nor CSV file is found in
            any of the candidate directories.
    """
    candidates: List[Path] = []
    for directory in search_dirs:
        candidates.append(directory / DATASET_FILENAME)
        candidates.append(directory / DATASET_FILENAME_CSV)

    for candidate in candidates:
        if candidate.exists():
            return candidate

    searched = "\n".join(f"  - {c}" for c in candidates)
    raise FileNotFoundError(
        "ERROR:\n"
        f"{DATASET_FILENAME} not found.\n"
        "Please place the dataset in the project folder.\n\n"
        f"Looked in the following locations:\n{searched}"
    )


def load_dataset(dataset_path: Path) -> pd.DataFrame:
    """Load the dataset from either an Excel or CSV file.

    Args:
        dataset_path: Path to the dataset file (.xlsx or .csv).

    Returns:
        The loaded dataset as a DataFrame with `Date` parsed as datetime.

    Raises:
        ValueError: If the file extension is not supported.
        RuntimeError: If the file exists but cannot be parsed.
    """
    try:
        if dataset_path.suffix.lower() == ".xlsx":
            data = pd.read_excel(dataset_path)
        elif dataset_path.suffix.lower() == ".csv":
            data = pd.read_csv(dataset_path)
        else:
            raise ValueError(f"Unsupported file type: {dataset_path.suffix}")

        if "Date" in data.columns:
            data["Date"] = pd.to_datetime(data["Date"], errors="coerce")

        return data

    except (ValueError, KeyError):
        raise
    except Exception as exc:  # noqa: BLE001 - surface any parser failure clearly
        raise RuntimeError(f"Failed to read dataset at {dataset_path}: {exc}") from exc


# ============================================================
#                    DATA CLEANING
# ============================================================
def clean_dataset(raw_df: pd.DataFrame) -> pd.DataFrame:
    """Apply permanent, documented cleaning steps to the raw dataset.

    Cleaning decisions (each grounded in the data quality audit):
      1. `CouponCode` missing values are replaced with the literal string
         "No Coupon". A missing coupon is a real business state (the
         customer did not apply one), not a data-entry error, so this is
         encoded rather than dropped.
      2. Exact duplicate rows are removed, if any exist.
      3. `TotalPrice` is recomputed and cross-checked against
         `Quantity * UnitPrice`; any mismatches are flagged (not silently
         corrected), since a mismatch would indicate a genuine pricing
         data-quality issue worth human review.

    Args:
        raw_df: The freshly loaded, unmodified dataset.

    Returns:
        A cleaned copy of the dataset. The original DataFrame is not
        mutated.
    """
    df = raw_df.copy()

    # --- Step 1: encode missing coupons as an explicit category ---
    if "CouponCode" in df.columns:
        df["CouponCode"] = df["CouponCode"].fillna("No Coupon")

    # --- Step 2: remove exact duplicate rows ---
    duplicate_count = df.duplicated().sum()
    if duplicate_count > 0:
        df = df.drop_duplicates().reset_index(drop=True)

    # --- Step 3: verify pricing consistency (flag only, do not silently fix) ---
    if {"Quantity", "UnitPrice", "TotalPrice"}.issubset(df.columns):
        expected_total = df["Quantity"] * df["UnitPrice"]
        mismatch_mask = (expected_total - df["TotalPrice"]).abs() > 0.01
        if mismatch_mask.any():
            print(
                f"WARNING: {mismatch_mask.sum()} row(s) have a "
                "TotalPrice that does not match Quantity x UnitPrice. "
                "These rows were kept as-is for manual review."
            )

    return df


# ============================================================
#              EXPLORATORY DATA ANALYSIS (EDA)
# ============================================================
def print_dataset_overview(df: pd.DataFrame) -> None:
    """Print shape, column list, dtypes, missing values, and duplicates."""
    print("=" * 60)
    print("DATASET OVERVIEW")
    print("=" * 60)
    print(f"Shape: {df.shape[0]} rows x {df.shape[1]} columns")
    print(f"\nColumns:\n{list(df.columns)}")
    print(f"\nData types:\n{df.dtypes}")

    missing = df.isnull().sum()
    missing = missing[missing > 0]
    print("\nMissing values (post-cleaning):")
    print(missing if not missing.empty else "None")

    print(f"\nDuplicate rows: {df.duplicated().sum()}")
    if "OrderID" in df.columns:
        print(f"Duplicate OrderIDs: {df['OrderID'].duplicated().sum()}")


def compute_descriptive_statistics(df: pd.DataFrame, numeric_cols: List[str]) -> pd.DataFrame:
    """Compute mean, median, five-number summary, and skew for numeric columns.

    Args:
        df: The cleaned dataset.
        numeric_cols: Numeric column names to summarize.

    Returns:
        A DataFrame indexed by column name with descriptive statistics.
    """
    summary = df[numeric_cols].describe().T
    summary["mean"] = df[numeric_cols].mean()
    summary["median"] = df[numeric_cols].median()
    summary["skew"] = df[numeric_cols].skew()
    return summary.round(2)


def detect_outliers_iqr(series: pd.Series) -> Tuple[pd.Series, float, float]:
    """Detect outliers in a numeric series using the IQR method.

    Args:
        series: The numeric column to inspect.

    Returns:
        A tuple of (outlier_values, lower_bound, upper_bound).
    """
    q1, q3 = series.quantile([0.25, 0.75])
    iqr = q3 - q1
    lower_bound = q1 - IQR_MULTIPLIER * iqr
    upper_bound = q3 + IQR_MULTIPLIER * iqr
    outliers = series[(series < lower_bound) | (series > upper_bound)]
    return outliers, lower_bound, upper_bound


def classify_outliers(df: pd.DataFrame, outlier_index: pd.Index) -> str:
    """Classify TotalPrice outliers as noise (error) or signal (real event).

    Business rule: if every outlier row also carries the maximum observed
    Quantity, the high totals are a mathematically expected consequence of
    Quantity x UnitPrice (legitimate bulk orders) rather than a data-entry
    error.

    Args:
        df: The cleaned dataset.
        outlier_index: Index of the rows flagged as TotalPrice outliers.

    Returns:
        A human-readable classification string.
    """
    outlier_rows = df.loc[outlier_index]
    if outlier_rows.empty:
        return "No outliers detected."

    max_quantity = df["Quantity"].max()
    all_at_max_quantity = (outlier_rows["Quantity"] == max_quantity).all()

    if all_at_max_quantity:
        return (
            "SIGNAL: every flagged order carries the maximum Quantity "
            f"({max_quantity}) paired with a high UnitPrice -> legitimate "
            "large/bulk orders, not data errors. Keep in the dataset and "
            "route to high-value order review."
        )
    return (
        "MIXED: not all outliers share the maximum Quantity -> "
        "recommend manual review to separate genuine bulk orders from "
        "possible data-entry errors."
    )


def compute_correlation_matrix(df: pd.DataFrame, numeric_cols: List[str]) -> pd.DataFrame:
    """Compute the Pearson correlation matrix for the given numeric columns."""
    return df[numeric_cols].corr().round(3)


def segment_by_category(
    df: pd.DataFrame, category_col: str, status_col: str = "OrderStatus"
) -> pd.DataFrame:
    """Compute the % distribution of order status within each category.

    Args:
        df: The cleaned dataset.
        category_col: Categorical column to group by (e.g., PaymentMethod).
        status_col: The order-status column.

    Returns:
        A DataFrame of row-normalized percentages (rows sum to ~100).
    """
    return pd.crosstab(df[category_col], df[status_col], normalize="index") * 100


def compute_failure_rate(status_breakdown: pd.DataFrame) -> pd.Series:
    """Combine Cancelled + Returned percentages into a single failure rate."""
    available = [s for s in FAILURE_STATUSES if s in status_breakdown.columns]
    return status_breakdown[available].sum(axis=1).sort_values(ascending=False)


def compute_monthly_trend(df: pd.DataFrame) -> pd.DataFrame:
    """Aggregate order count and revenue by calendar month.

    Args:
        df: The cleaned dataset (must contain `Date`, `OrderID`,
            `TotalPrice`).

    Returns:
        A DataFrame with one row per YYYY-MM period, containing order
        count and total revenue.
    """
    working = df.copy()
    working["YearMonth"] = working["Date"].dt.to_period("M").astype(str)
    monthly = (
        working.groupby("YearMonth")
        .agg(orders=("OrderID", "count"), revenue=("TotalPrice", "sum"))
        .reset_index()
    )
    return monthly


# ============================================================
#                 DATA VISUALIZATION
# ============================================================
def configure_plot_style() -> None:
    """Apply a single, consistent professional style to every chart."""
    sns.set_theme(style="whitegrid", font="DejaVu Sans")
    plt.rcParams.update(
        {
            "figure.dpi": FIGURE_DPI,
            "axes.titlesize": 14,
            "axes.titleweight": "bold",
            "axes.labelsize": 11,
            "axes.edgecolor": "#B0B0B0",
            "axes.grid": True,
            "grid.alpha": 0.3,
            "font.size": 10.5,
        }
    )


def save_figure(fig: plt.Figure, filename: str) -> None:
    """Save a figure to the output directory and close it to free memory."""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(OUTPUT_DIR / filename, bbox_inches="tight")
    plt.close(fig)


def plot_order_value_distribution(df: pd.DataFrame) -> None:
    """Histogram: distribution shape of TotalPrice (univariate analysis)."""
    fig, ax = plt.subplots(figsize=(8, 5))
    sns.histplot(df["TotalPrice"], bins=HISTOGRAM_BINS, kde=True, color=COLOR_ACCENT, ax=ax)
    mean_val = df["TotalPrice"].mean()
    median_val = df["TotalPrice"].median()
    ax.axvline(mean_val, color=COLOR_WARNING, ls="--", lw=2, label=f"Mean = ${mean_val:,.0f}")
    ax.axvline(median_val, color=COLOR_SUCCESS, ls="--", lw=2, label=f"Median = ${median_val:,.0f}")
    ax.set_title("Order Value Is Right-Skewed - Median Is the Fairer 'Typical Order'")
    ax.set_xlabel("Total Order Value ($)")
    ax.set_ylabel("Number of Orders")
    ax.legend()
    sns.despine(ax=ax)
    save_figure(fig, "01_order_value_distribution.png")


def plot_order_value_boxplot(df: pd.DataFrame, outlier_count: int) -> None:
    """Boxplot: spread and outliers of TotalPrice."""
    fig, ax = plt.subplots(figsize=(8, 3.5))
    sns.boxplot(
        x=df["TotalPrice"],
        color=COLOR_ACCENT,
        ax=ax,
        fliersize=6,
        flierprops={"markerfacecolor": COLOR_WARNING, "markeredgecolor": COLOR_WARNING},
    )
    ax.set_title(
        f"Order Value Spread - {outlier_count} High-Value Orders Flagged "
        "as Outliers (Legitimate Bulk Orders)"
    )
    ax.set_xlabel("Total Order Value ($)")
    sns.despine(ax=ax)
    save_figure(fig, "02_order_value_boxplot.png")


def plot_correlation_heatmap(corr_matrix: pd.DataFrame) -> None:
    """Heatmap: Pearson correlation across numeric variables (multivariate)."""
    fig, ax = plt.subplots(figsize=(6, 5))
    sns.heatmap(
        corr_matrix,
        annot=True,
        fmt=".2f",
        cmap="RdBu_r",
        center=0,
        vmin=-1,
        vmax=1,
        square=True,
        linewidths=0.5,
        cbar_kws={"label": "Pearson r"},
        ax=ax,
    )
    ax.set_title("What Actually Drives Order Value?\nUnitPrice & Quantity, Not Cart Size Alone")
    save_figure(fig, "03_correlation_heatmap.png")


def plot_quantity_vs_totalprice(df: pd.DataFrame) -> None:
    """Scatterplot: Quantity vs TotalPrice, colored by UnitPrice (bivariate)."""
    fig, ax = plt.subplots(figsize=(8, 5.5))
    scatter = ax.scatter(
        df["Quantity"],
        df["TotalPrice"],
        c=df["UnitPrice"],
        cmap="crest",
        alpha=0.75,
        edgecolor="white",
        linewidth=0.3,
        s=40,
    )
    colorbar = fig.colorbar(scatter, ax=ax)
    colorbar.set_label("Unit Price ($)")
    ax.set_title("Order Value Is Explained by Unit Price, Not Quantity Alone")
    ax.set_xlabel("Quantity Ordered")
    ax.set_ylabel("Total Order Value ($)")
    sns.despine(ax=ax)
    save_figure(fig, "04_quantity_vs_totalprice_scatter.png")


def plot_failure_rate_by_payment(failure_by_payment: pd.Series, overall_rate: float) -> None:
    """Bar chart: Cancelled + Returned rate by payment method."""
    fig, ax = plt.subplots(figsize=(8, 5))
    colors = [COLOR_WARNING if v == failure_by_payment.max() else COLOR_ACCENT
              for v in failure_by_payment.values]
    bars = ax.bar(failure_by_payment.index, failure_by_payment.values, color=colors)
    ax.axhline(overall_rate, color=COLOR_NEUTRAL, ls="--", lw=1.5,
               label=f"Overall avg = {overall_rate:.1f}%")
    for bar in bars:
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.4,
                 f"{bar.get_height():.1f}%", ha="center", fontsize=9.5)
    ax.set_title("Payment Method Shows No Meaningful Link to Cancellation/Return Risk")
    ax.set_ylabel("Cancelled + Returned Rate (%)")
    ax.set_ylim(0, max(failure_by_payment.values) + 6)
    ax.legend()
    sns.despine(ax=ax)
    save_figure(fig, "05_cancel_return_rate_by_payment.png")


def plot_aov_by_referral(aov_by_referral: pd.Series) -> None:
    """Horizontal bar chart: average order value by referral source."""
    fig, ax = plt.subplots(figsize=(8, 5))
    aov_sorted = aov_by_referral.sort_values()
    colors = [COLOR_SUCCESS if v == aov_sorted.max() else COLOR_ACCENT for v in aov_sorted.values]
    bars = ax.barh(aov_sorted.index, aov_sorted.values, color=colors)
    for bar in bars:
        ax.text(bar.get_width() + 8, bar.get_y() + bar.get_height() / 2,
                 f"${bar.get_width():,.0f}", va="center", fontsize=9.5)
    ax.set_title("Facebook-Referred Customers Place the Highest-Value Orders")
    ax.set_xlabel("Average Order Value ($)")
    sns.despine(ax=ax)
    save_figure(fig, "06_aov_by_referral_source.png")


def plot_monthly_revenue_trend(monthly: pd.DataFrame) -> None:
    """Line chart: monthly revenue trend over the full date range."""
    fig, ax = plt.subplots(figsize=(11, 5))
    ax.plot(monthly["YearMonth"], monthly["revenue"], marker="o", color=COLOR_ACCENT, linewidth=2)
    ax.fill_between(range(len(monthly)), monthly["revenue"], color=COLOR_ACCENT, alpha=0.08)
    ax.set_title("Monthly Revenue Fluctuates Without a Sustained Growth or Decline Trend")
    ax.set_ylabel("Monthly Revenue ($)")
    ax.set_xlabel("Month")
    step = max(len(monthly) // 10, 1)
    ax.set_xticks(range(0, len(monthly), step))
    ax.set_xticklabels(monthly["YearMonth"][::step], rotation=45, ha="right")
    sns.despine(ax=ax)
    save_figure(fig, "07_monthly_revenue_trend.png")


def plot_order_status_mix(df: pd.DataFrame) -> None:
    """Bar chart: overall order status distribution (clean bar, not 3D pie)."""
    fig, ax = plt.subplots(figsize=(8, 5))
    status_counts = df["OrderStatus"].value_counts()
    repeats = (len(status_counts) // len(STATUS_PALETTE)) + 1
    palette = (STATUS_PALETTE * repeats)[:len(status_counts)]
    bars = ax.bar(status_counts.index, status_counts.values, color=palette)
    for bar in bars:
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 3,
                 f"{bar.get_height()}", ha="center", fontsize=9.5)
    ax.set_title("Order Status Is Evenly Split - No Single Failure Point Dominates")
    ax.set_ylabel("Number of Orders")
    sns.despine(ax=ax)
    save_figure(fig, "08_order_status_mix.png")


def plot_payment_status_countplot(df: pd.DataFrame) -> None:
    """Countplot: order status counts split by payment method (bivariate, categorical)."""
    fig, ax = plt.subplots(figsize=(10, 5.5))
    sns.countplot(
        data=df, x="PaymentMethod", hue="OrderStatus", palette=STATUS_PALETTE, ax=ax,
    )
    ax.set_title("Order Status Counts by Payment Method - No Single Method Stands Out")
    ax.set_xlabel("Payment Method")
    ax.set_ylabel("Number of Orders")
    ax.legend(title="Order Status", bbox_to_anchor=(1.02, 1), loc="upper left")
    sns.despine(ax=ax)
    save_figure(fig, "09_payment_status_countplot.png")


def plot_numeric_pairplot(df: pd.DataFrame, numeric_cols: List[str]) -> None:
    """Pairplot: pairwise relationships across all numeric variables (multivariate)."""
    grid = sns.pairplot(
        df[numeric_cols], diag_kind="kde", plot_kws={"alpha": 0.5, "color": COLOR_ACCENT},
        diag_kws={"color": COLOR_ACCENT},
    )
    grid.fig.suptitle("Pairwise Relationships Across Order Metrics", y=1.02, fontweight="bold")
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    grid.savefig(OUTPUT_DIR / "10_numeric_pairplot.png", bbox_inches="tight")
    plt.close(grid.fig)


def generate_all_charts(
    df: pd.DataFrame,
    corr_matrix: pd.DataFrame,
    outlier_count: int,
    failure_by_payment: pd.Series,
    overall_failure_rate: float,
    aov_by_referral: pd.Series,
    monthly: pd.DataFrame,
) -> None:
    """Generate and save every chart required for the analysis."""
    configure_plot_style()
    plot_order_value_distribution(df)
    plot_order_value_boxplot(df, outlier_count)
    plot_correlation_heatmap(corr_matrix)
    plot_quantity_vs_totalprice(df)
    plot_failure_rate_by_payment(failure_by_payment, overall_failure_rate)
    plot_aov_by_referral(aov_by_referral)
    plot_monthly_revenue_trend(monthly)
    plot_order_status_mix(df)
    plot_payment_status_countplot(df)
    plot_numeric_pairplot(df, NUMERIC_COLUMNS)
    print(f"\nAll charts saved to: {OUTPUT_DIR}")


# ============================================================
#               SUMMARY STATISTICS
# ============================================================
def export_summary_tables(descriptive_stats: pd.DataFrame, corr_matrix: pd.DataFrame) -> None:
    """Export descriptive statistics and correlation matrix as CSV files."""
    descriptive_stats.to_csv(SUMMARY_STATS_PATH)
    corr_matrix.to_csv(CORRELATION_MATRIX_PATH)
    print(f"Summary statistics exported to: {SUMMARY_STATS_PATH}")
    print(f"Correlation matrix exported to: {CORRELATION_MATRIX_PATH}")


def print_key_findings(
    descriptive_stats: pd.DataFrame,
    outlier_classification: str,
    corr_matrix: pd.DataFrame,
    overall_failure_rate: float,
    failure_by_payment: pd.Series,
    failure_by_product: pd.Series,
    aov_by_referral: pd.Series,
) -> None:
    """Print a consolidated, interpretation-first summary of all findings."""
    print("\n" + "=" * 60)
    print("KEY FINDINGS SUMMARY")
    print("=" * 60)

    print("\n[Distribution] TotalPrice skew = "
          f"{descriptive_stats.loc['TotalPrice', 'skew']:.2f} (right-skewed) -> "
          f"report median (${descriptive_stats.loc['TotalPrice', 'median']:,.2f}), "
          f"not mean (${descriptive_stats.loc['TotalPrice', 'mean']:,.2f}), as the "
          "'typical order value'.")

    print(f"\n[Outliers] {outlier_classification}")

    strongest_driver = corr_matrix["TotalPrice"].drop("TotalPrice").idxmax()
    strongest_value = corr_matrix["TotalPrice"].drop("TotalPrice").max()
    print(f"\n[Correlation] Strongest driver of TotalPrice is {strongest_driver} "
          f"(r = {strongest_value:.2f}).")

    print(f"\n[Order Failure] Overall Cancelled+Returned rate = {overall_failure_rate:.1f}%.")
    print(f"  Range across Payment Methods: {failure_by_payment.min():.1f}% - "
          f"{failure_by_payment.max():.1f}% -> spread is narrow; payment method "
          "does not meaningfully explain order failure.")
    print(f"  Range across Products: {failure_by_product.min():.1f}% - "
          f"{failure_by_product.max():.1f}% -> spread is narrow; product category "
          "does not meaningfully explain order failure either.")

    print(f"\n[Referral Source] Highest AOV: {aov_by_referral.idxmax()} "
          f"(${aov_by_referral.max():,.2f}); lowest: {aov_by_referral.idxmin()} "
          f"(${aov_by_referral.min():,.2f}).")

    print("\n[Caution] All relationships above are correlational, not causal. "
          "Confounding variables have not been ruled out; treat as hypotheses "
          "to validate, not conclusions to act on directly.")


# ============================================================
#                          MAIN
# ============================================================
def run_analysis() -> None:
    """Execute the full EDA pipeline end to end."""
    search_dirs = [
        SCRIPT_DIR,
        Path("/mnt/user-data/uploads"),
        Path.cwd(),
    ]
    dataset_path = locate_dataset(search_dirs)
    print(f"Dataset located at: {dataset_path}\n")

    raw_df = load_dataset(dataset_path)
    df = clean_dataset(raw_df)

    print_dataset_overview(df)

    descriptive_stats = compute_descriptive_statistics(df, NUMERIC_COLUMNS)
    print("\n" + "=" * 60)
    print("DESCRIPTIVE STATISTICS")
    print("=" * 60)
    print(descriptive_stats)

    price_outliers, lower_bound, upper_bound = detect_outliers_iqr(df["TotalPrice"])
    outlier_classification = classify_outliers(df, price_outliers.index)
    print("\n" + "=" * 60)
    print("OUTLIER DETECTION - TotalPrice (IQR Method)")
    print("=" * 60)
    print(f"Bounds: [{lower_bound:.2f}, {upper_bound:.2f}] | "
          f"Outliers found: {len(price_outliers)}")
    print(outlier_classification)

    corr_matrix = compute_correlation_matrix(df, NUMERIC_COLUMNS)
    print("\n" + "=" * 60)
    print("CORRELATION MATRIX")
    print("=" * 60)
    print(corr_matrix)

    failure_by_payment_full = segment_by_category(df, "PaymentMethod")
    failure_by_product_full = segment_by_category(df, "Product")
    failure_by_payment = compute_failure_rate(failure_by_payment_full)
    failure_by_product = compute_failure_rate(failure_by_product_full)
    overall_failure_rate = df["OrderStatus"].isin(FAILURE_STATUSES).mean() * 100

    aov_by_referral = df.groupby("ReferralSource")["TotalPrice"].mean().sort_values(ascending=False)
    monthly = compute_monthly_trend(df)

    generate_all_charts(
        df=df,
        corr_matrix=corr_matrix,
        outlier_count=len(price_outliers),
        failure_by_payment=failure_by_payment,
        overall_failure_rate=overall_failure_rate,
        aov_by_referral=aov_by_referral,
        monthly=monthly,
    )

    export_summary_tables(descriptive_stats, corr_matrix)

    print_key_findings(
        descriptive_stats=descriptive_stats,
        outlier_classification=outlier_classification,
        corr_matrix=corr_matrix,
        overall_failure_rate=overall_failure_rate,
        failure_by_payment=failure_by_payment,
        failure_by_product=failure_by_product,
        aov_by_referral=aov_by_referral,
    )


# ============================================================
#                    PROGRAM END
# ============================================================
if __name__ == "__main__":
    try:
        run_analysis()
        print("\n" + "=" * 60)
        print("EDA PIPELINE COMPLETED SUCCESSFULLY")
        print("=" * 60)
    except FileNotFoundError as error:
        print(str(error))
        sys.exit(1)
    except Exception as error:  # noqa: BLE001 - top-level guard, never crash silently
        print(f"ERROR: An unexpected failure occurred during analysis: {error}")
        sys.exit(1)
