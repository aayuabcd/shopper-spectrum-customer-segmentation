import pandas as pd
from pathlib import Path

INPUT_FILE = "data/processed/cleaned_retail.csv"
OUTPUT_FILE = "data/processed/customer_rfm.csv"

print("Loading cleaned dataset...")
df = pd.read_csv(INPUT_FILE, parse_dates=["InvoiceDate"])

# Reference date: one day after the latest transaction
reference_date = df["InvoiceDate"].max() + pd.Timedelta(days=1)

# Calculate RFM for every customer
rfm = df.groupby("CustomerID").agg(
    Recency=("InvoiceDate", lambda x: (reference_date - x.max()).days),
    Frequency=("InvoiceNo", "nunique"),
    Monetary=("TotalAmount", "sum")
).reset_index()

# Round monetary values
rfm["Monetary"] = rfm["Monetary"].round(2)

# Save customer-level RFM data
Path("data/processed").mkdir(parents=True, exist_ok=True)
rfm.to_csv(OUTPUT_FILE, index=False)

print("\n========== RFM ANALYSIS ==========")
print("Total customers:", len(rfm))
print("\nRFM sample:")
print(rfm.head(10).to_string(index=False))

print("\n========== RFM STATISTICS ==========")
print(rfm[["Recency", "Frequency", "Monetary"]].describe())

print("\n========== RFM VALIDATION ==========")
print("Missing values:", rfm.isnull().sum().sum())
print("Duplicate customers:", rfm["CustomerID"].duplicated().sum())
print("Non-positive frequency:", (rfm["Frequency"] <= 0).sum())
print("Non-positive monetary:", (rfm["Monetary"] <= 0).sum())

print("\nRFM DATA SAVED:", OUTPUT_FILE)
print("RFM ANALYSIS COMPLETED!")
