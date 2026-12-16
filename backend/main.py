
from pathlib import Path

import pandas as pd
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware

ROOT = Path(__file__).resolve().parent.parent

app = FastAPI(
    title="Shopper Spectrum API",
    description="Customer Segmentation and Retail Analytics API",
    version="1.1.0"
)

# CORS: allow both localhost and 127.0.0.1 frontend addresses
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def load_data():
    try:
        transactions_path = ROOT / "data/processed/cleaned_retail.csv"
        customers_path = ROOT / "data/processed/customer_segments.csv"
        metrics_path = ROOT / "reports/clustering_metrics.csv"

        for path in [transactions_path, customers_path, metrics_path]:
            if not path.exists():
                raise FileNotFoundError(f"Required file not found: {path}")

        transactions = pd.read_csv(
            transactions_path,
            parse_dates=["InvoiceDate"]
        )
        customers = pd.read_csv(customers_path)
        metrics = pd.read_csv(metrics_path)

        return transactions, customers, metrics

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Unable to load analytics data: {str(exc)}"
        )


@app.get("/")
def home():
    return {
        "message": "Welcome to Shopper Spectrum API",
        "status": "running",
        "version": "1.1.0"
    }


@app.get("/api/health")
def health():
    return {"status": "healthy"}


@app.get("/api/overview")
def overview():
    transactions, customers, metrics = load_data()

    total_revenue = float(transactions["TotalAmount"].sum())
    total_orders = int(transactions["InvoiceNo"].nunique())

    return {
        "total_customers": int(customers["CustomerID"].nunique()),
        "total_revenue": round(total_revenue, 2),
        "total_orders": total_orders,
        "total_products": int(transactions["StockCode"].nunique()),
        "total_countries": int(transactions["Country"].nunique()),
        "average_order_value": round(
            total_revenue / total_orders, 2
        ) if total_orders else 0,
        "clusters": int(customers["Cluster"].nunique()),
        "best_silhouette_score": round(
            float(metrics["Silhouette Score"].max()), 4
        )
    }


@app.get("/api/segments")
def segments():
    transactions, customers, _ = load_data()

    profile = customers.groupby("Cluster").agg(
        customers=("CustomerID", "count"),
        recency=("Recency", "mean"),
        frequency=("Frequency", "mean"),
        monetary=("Monetary", "mean")
    ).reset_index()

    revenue = transactions.merge(
        customers[["CustomerID", "Cluster"]],
        on="CustomerID"
    ).groupby("Cluster")["TotalAmount"].sum()

    profile["revenue"] = profile["Cluster"].map(revenue).fillna(0)

    total_customers = int(profile["customers"].sum())
    total_revenue = float(profile["revenue"].sum())

    profile["behaviour_score"] = (
        profile["frequency"].rank(pct=True)
        + profile["monetary"].rank(pct=True)
        + (1 / profile["recency"].clip(lower=1)).rank(pct=True)
    )

    best_cluster = int(
        profile.loc[profile["behaviour_score"].idxmax(), "Cluster"]
    )

    results = []

    for _, row in profile.iterrows():
        is_best = int(row["Cluster"]) == best_cluster

        results.append({
            "Cluster": int(row["Cluster"]),
            "segment_name": (
                "Loyal / High-Value Customers" if is_best
                else "Occasional / Low-Value Customers"
            ),
            "description": (
                "Recent, frequent purchasers with higher average spending."
                if is_best else
                "Less frequent purchasers with lower average spending."
            ),
            "strategy": (
                "VIP rewards, loyalty benefits, early access and cross-selling."
                if is_best else
                "Win-back campaigns, personalised offers and re-engagement."
            ),
            "customers": int(row["customers"]),
            "customer_share": round(
                float(row["customers"]) / total_customers * 100, 2
            ) if total_customers else 0,
            "recency": round(float(row["recency"]), 2),
            "frequency": round(float(row["frequency"]), 2),
            "monetary": round(float(row["monetary"]), 2),
            "revenue": round(float(row["revenue"]), 2),
            "revenue_share": round(
                float(row["revenue"]) / total_revenue * 100, 2
            ) if total_revenue else 0
        })

    return results


@app.get("/api/customers")
def get_customers(
    search: str = "",
    cluster: int | None = None,
    limit: int = Query(default=100, ge=1, le=500)
):
    _, customers, _ = load_data()

    if cluster is not None:
        customers = customers[customers["Cluster"] == cluster]

    if search:
        customers = customers[
            customers["CustomerID"].astype(str).str.contains(
                search, regex=False
            )
        ]

    return customers.head(limit).to_dict(orient="records")


@app.get("/api/customers/{customer_id}")
def get_customer(customer_id: int):
    _, customers, _ = load_data()

    result = customers[
        customers["CustomerID"] == customer_id
    ]

    if result.empty:
        raise HTTPException(
            status_code=404,
            detail="Customer not found"
        )

    return result.iloc[0].to_dict()


@app.get("/api/sales/monthly")
def monthly_sales():
    transactions, _, _ = load_data()

    monthly = (
        transactions.assign(
            Month=transactions["InvoiceDate"].dt.to_period("M").astype(str)
        )
        .groupby("Month")["TotalAmount"]
        .sum()
        .reset_index()
        .sort_values("Month")
    )

    return monthly.to_dict(orient="records")


@app.get("/api/sales/countries")
def country_sales():
    transactions, _, _ = load_data()

    result = (
        transactions.groupby("Country")["TotalAmount"]
        .sum()
        .nlargest(10)
        .reset_index()
        .sort_values("TotalAmount", ascending=False)
    )

    return result.to_dict(orient="records")


@app.get("/api/model/metrics")
def model_metrics():
    _, _, metrics = load_data()
    return metrics.to_dict(orient="records")


@app.get("/api/model/best")
def best_model():
    _, _, metrics = load_data()

    best = metrics.loc[
        metrics["Silhouette Score"].idxmax()
    ]

    return {
        "best_clusters": int(best["Clusters"]),
        "inertia": float(best["Inertia"]),
        "silhouette_score": round(
            float(best["Silhouette Score"]), 4
        )
    }
