<div align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:0D1117,50:1F3A8A,100:0D1117&height=200&section=header&text=DecodeLabs%20Project%202&fontSize=40&fontColor=ffffff&animation=fadeIn&fontAlignY=35&desc=Exploratory%20Data%20Analysis%20%7C%20Python%20Pipeline%20%7C%20Batch%202026&descAlignY=58&descSize=16" width="100%"/>

<br/>

[![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org/)
[![Pandas](https://img.shields.io/badge/Pandas-150458?style=for-the-badge&logo=pandas&logoColor=white)](https://pandas.pydata.org/)
[![Seaborn](https://img.shields.io/badge/Seaborn-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://seaborn.pydata.org/)
![Status](https://img.shields.io/badge/Status-Completed-2ea44f?style=for-the-badge)

</div>

---

A fully reproducible **Python Exploratory Data Analysis pipeline** that investigates **1,200 e-commerce orders**, producing descriptive statistics, outlier classification, correlation analysis, and **10 business insight charts**.

---

## Table of Contents

| # | Section |
|---|---------|
| 1 | [Dataset Overview](#-dataset-overview) |
| 2 | [Data Quality Audit Results](#-data-quality-audit-results) |
| 3 | [Tools Used](#-tools-used) |
| 4 | [Pipeline — Step by Step](#️-pipeline--step-by-step) |
| 5 | [Statistical Summary](#-statistical-summary) |
| 6 | [Correlation Matrix](#-correlation-matrix) |
| 7 | [Insight Charts](#-insight-charts) |
| 8 | [Key Insights & Findings](#-key-insights--findings) |
| 9 | [Project Structure](#-project-structure) |
| 10 | [How to Run](#-how-to-run) |

---

## Dataset Overview

This project uses a **single raw Excel file** containing **1,200 e-commerce orders** spanning January 2023 to June 2025.

### `Dataset_for_Data_Analytics.xlsx` — 1,200 rows × 14 columns

| Column | Type | Description |
|--------|------|-------------|
| `OrderID` | String | Unique order identifier |
| `Date` | Date | Order date |
| `CustomerID` | String | Unique customer identifier |
| `Product` | String | Chair, Desk, Laptop, Monitor, Phone, Printer, Tablet |
| `Quantity` | Integer | Units ordered (range: 1–5) |
| `UnitPrice` | Float | Price per unit ($) |
| `ShippingAddress` | String | Delivery address |
| `PaymentMethod` | String | Cash, Credit Card, Debit Card, Gift Card, Online |
| `OrderStatus` | String | Cancelled, Delivered, Pending, Returned, Shipped |
| `TrackingNumber` | String | Shipment tracking ID |
| `ItemsInCart` | Integer | Total items in cart at time of order (range: 1–10) |
| `CouponCode` | String | Discount coupon applied (309 missing — see audit below) |
| `ReferralSource` | String | Email, Facebook, Google, Instagram, Referral |
| `TotalPrice` | Float | Total order value ($) = `Quantity × UnitPrice` |

---

## Data Quality Audit Results

> Project requirement: profile the dataset for completeness, consistency, and structural integrity before any statistical claim is made.

<div align="center">

| ✅ Metric | Target | Result | Status |
|:---|:---:|:---:|:---:|
| Duplicate Rows | 0 | 0 | ✅ PASSED |
| Duplicate Order IDs | 0 | 0 | ✅ PASSED |
| `TotalPrice` = `Quantity × UnitPrice` Mismatches | 0 | 0 | ✅ PASSED |
| Missing `CouponCode` Values | Documented | 309 (25.75%) → encoded as `"No Coupon"` | ✅ HANDLED |
| Rows Lost During Cleaning | 0 | 0 | ✅ PASSED |
| Raw Rows → Analyzed Rows | — | 1200 → 1200 | ✅ ZERO DATA LOSS |

</div>

---

## Tools Used

<div align="center">

| Tool | Purpose | Badge |
|------|---------|-------|
| **Python 3.x** | Core scripting language | ![Python](https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white) |
| **Pandas** | Data loading, cleaning, statistics, segmentation | ![Pandas](https://img.shields.io/badge/Pandas-150458?style=flat-square&logo=pandas&logoColor=white) |
| **Seaborn** | Statistical visualization (boxplot, heatmap, pairplot, countplot) | ![Seaborn](https://img.shields.io/badge/Seaborn-3776AB?style=flat-square&logo=python&logoColor=white) |
| **Matplotlib** | Chart rendering engine | ![Matplotlib](https://img.shields.io/badge/Matplotlib-11557C?style=flat-square&logo=python&logoColor=white) |
| **OpenPyXL** | Excel file reading | ![OpenPyXL](https://img.shields.io/badge/OpenPyXL-217346?style=flat-square&logo=microsoft-excel&logoColor=white) |
| **VS Code** | Development environment | ![VS Code](https://img.shields.io/badge/VS%20Code-007ACC?style=flat-square&logo=visual-studio-code&logoColor=white) |

</div>

---

## Pipeline — Step by Step

```
📥 Load Dataset  ──►  🩹 Clean In-Memory  ──►  📊 Descriptive Stats  ──►  🔍 Outlier Detection  ──►  🔗 Correlation  ──►  🧩 Segmentation  ──►  📈 Visualization
```

| Step | Phase | Action | Result |
|------|-------|--------|--------|
| 1 | Ingestion | Locate & load dataset via `pathlib` auto-discovery | 1,200 rows × 14 columns loaded |
| 2 | Cleaning | Encode missing `CouponCode` as `"No Coupon"` | 309 records preserved, 0 dropped |
| 3 | Cleaning | Remove exact duplicate rows | 0 found |
| 4 | Cleaning | Cross-check `TotalPrice` vs. `Quantity × UnitPrice` | 0 mismatches |
| 5 | Descriptive Stats | Mean, median, five-number summary, skew per numeric field | See Statistical Summary |
| 6 | Outlier Detection | IQR method (`Q1 − 1.5×IQR`, `Q3 + 1.5×IQR`) on `TotalPrice` | 8 outliers found, classified as signal, not noise |
| 7 | Correlation | Pearson correlation across `Quantity`, `UnitPrice`, `ItemsInCart`, `TotalPrice` | See Correlation Matrix |
| 8 | Segmentation | Order-status failure rate by Payment Method & Product; AOV by Referral Source; revenue by Month | No dominant driver of cancellations found |
| 9 | Visualization | Generate 10 stakeholder-ready charts | Saved to `/charts` |
| 10 | Export | Save summary tables | `summary_statistics.csv`, `correlation_matrix.csv` |

---

## Statistical Summary

> Descriptive statistics for all four numeric fields, exported by the pipeline to `summary_statistics.csv`.

<div align="center">

| Metric | Quantity | UnitPrice ($) | ItemsInCart | TotalPrice ($) |
|:---|:---:|:---:|:---:|:---:|
| Count | 1,200 | 1,200 | 1,200 | 1,200 |
| Mean | 2.95 | 356.41 | 5.48 | 1,053.97 |
| Median | 3.00 | 364.21 | 5.00 | 823.62 |
| Std. Deviation | 1.41 | 197.18 | 2.28 | 819.86 |
| Minimum | 1.00 | 11.39 | 1.00 | 11.39 |
| Q1 (25th %ile) | 2.00 | 186.06 | 4.00 | 410.52 |
| Q3 (75th %ile) | 4.00 | 521.57 | 7.00 | 1,578.48 |
| Maximum | 5.00 | 699.93 | 10.00 | 3,456.40 |
| Skew | 0.03 | −0.03 | 0.00 | 0.89 |

</div>

---

## Correlation Matrix

> Pearson correlation coefficients (r) across all numeric fields, exported by the pipeline to `correlation_matrix.csv`.

<div align="center">

| | Quantity | UnitPrice | ItemsInCart | TotalPrice |
|:---|:---:|:---:|:---:|:---:|
| **Quantity** | 1.000 | 0.015 | 0.650 | 0.615 |
| **UnitPrice** | 0.015 | 1.000 | 0.001 | 0.717 |
| **ItemsInCart** | 0.650 | 0.001 | 1.000 | 0.393 |
| **TotalPrice** | 0.615 | 0.717 | 0.393 | 1.000 |

</div>

---

## Insight Charts

> 10 business intelligence charts auto-generated by the pipeline and saved in `/charts`

| # | Chart | Key Finding |
|---|-------|-------------|
| 01 | Order Value Distribution | Right-skewed — median ($823.62) is the fairer "typical order," not the mean ($1,053.97) |
| 02 | Order Value Boxplot | 8 high-value orders flagged by IQR — all carry max Quantity, classified as signal, not noise |
| 03 | Correlation Heatmap | UnitPrice (r=0.717) is the strongest driver of TotalPrice |
| 04 | Quantity vs. TotalPrice Scatter | Confirms UnitPrice — not quantity alone — separates high- and low-value orders |
| 05 | Cancel/Return Rate by Payment Method | Range 35.3%–44.3% — payment method does not meaningfully explain order failure |
| 06 | Average Order Value by Referral Source | Facebook leads at $1,098.29 AOV; Referral lowest at $1,021.69 |
| 07 | Monthly Revenue Trend | Fluctuates across 30 months with no sustained growth or decline |
| 08 | Order Status Mix | Near-even split across 5 statuses |
| 09 | Order Status by Payment Method (Countplot) | Confirms no payment method concentrates cancellations/returns |
| 10 | Numeric Pairplot | Visual confirmation of all pairwise relationships in one view |

---

## Key Insights & Findings

---

### Insight 1 — Order Value Distribution Is Right-Skewed

**Finding:** `TotalPrice` skew = 0.89, while `Quantity`, `UnitPrice`, and `ItemsInCart` are all approximately symmetrical (skew ≈ 0).

**Why it matters:**
- Reporting the mean ($1,053.97) as the "typical order" overstates what a normal customer actually spends
- The skew is a mathematical consequence of `TotalPrice` being a product of two symmetric inputs
- **Fix Applied:** Median ($823.62) is used as the headline "typical order value" metric

---

### Insight 2 — The 8 IQR Outliers Are Signal, Not Noise

**Finding:** All 8 orders flagged by the IQR method (upper bound $3,330.41) carry the maximum Quantity (5) paired with a near-maximum UnitPrice.

**Why it matters:**
- Deleting these as "bad data" would discard legitimate high-value revenue from every downstream report
- The pattern is exactly what the pricing formula (`Quantity × UnitPrice`) predicts at its ceiling, not an anomaly
- **Strategic Fix:** Route these orders to a bulk/VIP review process instead of removing them

---

### Insight 3 — UnitPrice Is the Strongest Driver of Order Value

**Finding:** `UnitPrice` correlates with `TotalPrice` at r=0.717 vs. `ItemsInCart` at only r=0.393.

**Why it matters:**
- A strategy built around increasing cart size will underperform one built around premium product mix or upselling
- This is a correlational, not causal, signal — confounding variables have not been ruled out
- **Strategic Fix:** Test an upsell/premium-mix campaign before reallocating budget toward cart-size nudges

---

### Insight 4 — Order Failure Rate Is Not Explained by Payment Method or Product

**Finding:** Combined Cancelled + Returned rate = 41.4% overall. By Payment Method it ranges 35.3%–44.3%; by Product it ranges 39.4%–43.6%.

**Why it matters:**
- Both spreads are narrow enough, across similarly-sized categories, to look like normal variation rather than a real driver
- Investigating a specific payment method or product as the cause of cancellations would not be supported by this data
- **Strategic Fix:** Prioritize collecting new fields (shipping time, stock-outs, delivery zone) that could actually explain the 41.4% failure rate

---

### Insight 5 — Facebook Referrals Show the Highest Average Order Value

**Finding:** Facebook AOV = $1,098.29 — highest of all 5 referral sources, ahead of Referral at $1,021.69 (lowest).

**Why it matters:**
- The gap between highest and lowest channel is real but modest (~7.5%)
- Facebook combines both a healthy order volume and the top AOV among the five channels
- **Strategic Fix:** Treat Facebook as a candidate channel for a controlled ad-spend test, not an automatic budget winner

---

### Insight 6 — Monthly Revenue Shows No Sustained Trend

**Finding:** Monthly revenue fluctuates over the 30-month window with no consistent upward or downward trajectory.

**Why it matters:**
- Forecasting off a simple linear trend line would be misleading given this volatility
- The fluctuation pattern suggests promotional or seasonal effects rather than structural growth or decline
- **Strategic Fix:** Build a seasonal/promotional calendar before using this data for revenue forecasting

---

## Project Structure

```
📁 EDA_Project2/
│
├── 📁 charts/
│   ├── 📊 01_order_value_distribution.png
│   ├── 📊 02_order_value_boxplot.png
│   ├── 📊 03_correlation_heatmap.png
│   ├── 📊 04_quantity_vs_totalprice_scatter.png
│   ├── 📊 05_cancel_return_rate_by_payment.png
│   ├── 📊 06_aov_by_referral_source.png
│   ├── 📊 07_monthly_revenue_trend.png
│   ├── 📊 08_order_status_mix.png
│   ├── 📊 09_payment_status_countplot.png
│   └── 📊 10_numeric_pairplot.png
│
├── 🐍 eda_analysis.py                    # Main EDA pipeline — stats, outliers, correlation, charts
├── 📊 summary_statistics.csv             # Exported descriptive statistics table
├── 📊 correlation_matrix.csv             # Exported Pearson correlation matrix
├── 📊 Dataset_for_Data_Analytics.xlsx    # Raw dataset (place here before running)
└── 📄 README.md                          # You are here
```

---

## How to Run

### Prerequisites

- Python 3.10 or above
- The raw dataset file in the same folder as the script

### Install Dependencies

```bash
pip install pandas openpyxl matplotlib seaborn
```

### Run the Pipeline

```bash
python eda_analysis.py
```

### What Happens When You Run It

```
Dataset located at: .../Dataset_for_Data_Analytics.xlsx

============================================================
DATASET OVERVIEW
============================================================
Shape: 1200 rows x 14 columns
Duplicate rows: 0
Duplicate OrderIDs: 0

============================================================
DESCRIPTIVE STATISTICS
============================================================
              count     mean     std    min      75%      max  median  skew
Quantity     1200.0     2.95    1.41   1.00     4.00     5.00    3.00  0.03
UnitPrice    1200.0   356.41  197.18  11.39   521.57   699.93  364.21 -0.03
ItemsInCart  1200.0     5.48    2.28   1.00     7.00    10.00    5.00  0.00
TotalPrice   1200.0  1053.97  819.86  11.39  1578.48  3456.40  823.62  0.89

============================================================
OUTLIER DETECTION - TotalPrice (IQR Method)
============================================================
Bounds: [-1341.41, 3330.41] | Outliers found: 8
SIGNAL: every flagged order carries the maximum Quantity (5) paired with
a high UnitPrice -> legitimate large/bulk orders, not data errors.

============================================================
CORRELATION MATRIX
============================================================
             Quantity  UnitPrice  ItemsInCart  TotalPrice
Quantity        1.000      0.015        0.650       0.615
UnitPrice       0.015      1.000        0.001       0.717
ItemsInCart     0.650      0.001        1.000       0.393
TotalPrice      0.615      0.717        0.393       1.000

All charts saved to: .../charts
Summary statistics exported to: .../summary_statistics.csv
Correlation matrix exported to: .../correlation_matrix.csv

============================================================
KEY FINDINGS SUMMARY
============================================================
[Distribution] TotalPrice skew = 0.89 (right-skewed) -> report median
($823.62), not mean ($1,053.97), as the 'typical order value'.

[Correlation] Strongest driver of TotalPrice is UnitPrice (r = 0.72).

[Order Failure] Overall Cancelled+Returned rate = 41.4%.

[Referral Source] Highest AOV: Facebook ($1,098.29); lowest: Referral
($1,021.69).

============================================================
EDA PIPELINE COMPLETED SUCCESSFULLY
============================================================
```

### Output Files Generated

| File | Description |
|------|-------------|
| `charts/01_*.png` to `charts/10_*.png` | 10 insight charts |
| `summary_statistics.csv` | Descriptive statistics for all numeric fields |
| `correlation_matrix.csv` | Pearson correlation matrix |

---

<div align="center">

**Built with precision for DecodeLabs Industrial Training — Batch 2026**

<br/>

<img src="https://capsule-render.vercel.app/api?type=waving&color=gradient&customColorList=12,14,30&height=100&section=footer" width="100%"/>

</div>
