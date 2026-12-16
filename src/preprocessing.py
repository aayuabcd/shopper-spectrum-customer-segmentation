import pandas as pd
from pathlib import Path

# File paths
INPUT_FILE = "data/raw/Online Retail.xlsx"
OUTPUT_FILE = "data/processed/cleaned_retail.csv"
REPORT_FILE = "reports/data_cleaning_report.txt"

# Load original dataset
df = pd.read_excel(INPUT_FILE)

original_rows = len(df)

print("Starting data preprocessing...")

# 1. Remove duplicate records
df = df.drop_duplicates()
after_duplicates = len(df)

# 2. Remove missing CustomerID
df = df.dropna(subset=["CustomerID"])
after_customer = len(df)

# 3. Remove cancelled invoices
df = df[
    ~df["InvoiceNo"].astype(str).str.startswith("C")
]
after_cancelled = len(df)

# 4. Keep only positive quantities
df = df[df["Quantity"] > 0]
after_quantity = len(df)

# 5. Keep only positive prices
df = df[df["UnitPrice"] > 0]
after_price = len(df)

# 6. Standardize data types
df["CustomerID"] = df["CustomerID"].astype(int)
df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"])

# 7. Create transaction revenue
df["TotalAmount"] = df["Quantity"] * df["UnitPrice"]

# Save cleaned dataset
Path("data/processed").mkdir(parents=True, exist_ok=True)
Path("reports").mkdir(parents=True, exist_ok=True)

df.to_csv(OUTPUT_FILE, index=False)

# Generate cleaning report
report = f"""
SHOPPER SPECTRUM - DATA CLEANING REPORT

Original records: {original_rows}
After duplicate removal: {after_duplicates}
After missing CustomerID removal: {after_customer}
After cancelled invoice removal: {after_cancelled}
After invalid quantity removal: {after_quantity}
After invalid price removal: {after_price}

Final cleaned records: {len(df)}
Records removed: {original_rows - len(df)}

Unique customers: {df['CustomerID'].nunique()}
Unique products: {df['StockCode'].nunique()}
Unique countries: {df['Country'].nunique()}

Total revenue: {df['TotalAmount'].sum():.2f}
Remaining missing CustomerID: {df['CustomerID'].isna().sum()}
Remaining duplicates: {df.duplicated().sum()}

Output: {OUTPUT_FILE}
"""

Path(REPORT_FILE).write_text(report, encoding="utf-8")

print(report)
print("DATA CLEANING COMPLETED SUCCESSFULLY!")
