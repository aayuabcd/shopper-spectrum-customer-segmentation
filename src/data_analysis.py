import pandas as pd

df = pd.read_excel("data/raw/Online Retail.xlsx")

print("\n========== DATASET OVERVIEW ==========")
print("Rows:", df.shape[0])
print("Columns:", df.shape[1])

print("\n========== MISSING VALUES ==========")
print(df.isnull().sum())

print("\n========== DUPLICATES ==========")
print("Duplicate rows:", df.duplicated().sum())

print("\n========== TRANSACTION QUALITY ==========")
print("Negative quantities:", (df["Quantity"] < 0).sum())
print("Zero/negative prices:", (df["UnitPrice"] <= 0).sum())
print("Cancelled invoices:", df["InvoiceNo"].astype(str).str.startswith("C").sum())

print("\n========== CUSTOMER ANALYSIS ==========")
print("Unique customers:", df["CustomerID"].nunique())
print("Unique products:", df["StockCode"].nunique())
print("Unique countries:", df["Country"].nunique())

print("\n========== DATE RANGE ==========")
print("First transaction:", df["InvoiceDate"].min())
print("Last transaction:", df["InvoiceDate"].max())

print("\n========== COMPLETE ==========")
