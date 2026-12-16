import pandas as pd
import numpy as np
import joblib

from pathlib import Path
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score

INPUT_FILE = "data/processed/customer_rfm.csv"
OUTPUT_FILE = "data/processed/customer_segments.csv"
MODEL_FILE = "models/kmeans_model.pkl"
SCALER_FILE = "models/scaler.pkl"
METRICS_FILE = "reports/clustering_metrics.csv"

print("Loading RFM data...")
rfm = pd.read_csv(INPUT_FILE)

features = ["Recency", "Frequency", "Monetary"]
X = rfm[features].copy()

# Reduce skewness
X_log = np.log1p(X)

# Standardize features
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X_log)

# Evaluate candidate cluster counts
results = []

print("\nEvaluating cluster counts...")

for k in range(2, 9):
    model = KMeans(n_clusters=k, random_state=42, n_init=10)
    labels = model.fit_predict(X_scaled)

    score = silhouette_score(X_scaled, labels)

    results.append({
        "Clusters": k,
        "Inertia": model.inertia_,
        "Silhouette Score": score
    })

    print(f"K={k}: Inertia={model.inertia_:.2f}, Silhouette={score:.4f}")

metrics = pd.DataFrame(results)

# Choose the highest silhouette score among tested values
best_k = int(metrics.loc[
    metrics["Silhouette Score"].idxmax(), "Clusters"
])

print("\nSelected cluster count:", best_k)

# Train final model
final_model = KMeans(
    n_clusters=best_k,
    random_state=42,
    n_init=10
)

rfm["Cluster"] = final_model.fit_predict(X_scaled)

# Save model and scaler
Path("models").mkdir(exist_ok=True)
Path("reports").mkdir(exist_ok=True)

joblib.dump(final_model, MODEL_FILE)
joblib.dump(scaler, SCALER_FILE)

# Save customer segments
rfm.to_csv(OUTPUT_FILE, index=False)
metrics.to_csv(METRICS_FILE, index=False)

print("\n========== CUSTOMER SEGMENTS ==========")
print(rfm["Cluster"].value_counts().sort_index())

print("\n========== CLUSTER PROFILES ==========")
print(
    rfm.groupby("Cluster")[features]
    .mean()
    .round(2)
)

print("\n========== MODEL VALIDATION ==========")
print("Customers:", len(rfm))
print("Missing cluster labels:", rfm["Cluster"].isna().sum())
print("Number of clusters:", rfm["Cluster"].nunique())
print("Best silhouette score:", round(
    metrics["Silhouette Score"].max(), 4
))

print("\nSaved:", OUTPUT_FILE)
print("Saved:", MODEL_FILE)
print("Saved:", SCALER_FILE)
print("Clustering completed successfully!")
