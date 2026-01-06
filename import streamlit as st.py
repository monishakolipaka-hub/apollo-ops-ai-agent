import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime
import random
import matplotlib.pyplot as plt
import seaborn as sns

st.set_page_config(page_title="Apollo Ops AI Agent", layout="wide")

# -------------------------------
# BUILD DATA INSIDE STREAMLIT
# -------------------------------
@st.cache_data
def build_ops_data():
    np.random.seed(42)
    random.seed(42)

    regions = ["South", "West", "North", "East"]
    stores = []
    sid = 1
    for r in regions:
        for _ in range(12):
            stores.append({"store_id": f"AP{sid:03d}", "region": r})
            sid += 1
    stores_df = pd.DataFrame(stores)

    skus = []
    for i in range(1, 26):
        skus.append({
            "sku_id": f"MED{i:03d}",
            "cold_chain": random.choice([0, 1])
        })
    sku_df = pd.DataFrame(skus)

    data = []
    for _, s in stores_df.iterrows():
        for _, k in sku_df.iterrows():
            data.append({
                "store_id": s["store_id"],
                "region": s["region"],
                "sku_id": k["sku_id"],
                "quantity": random.randint(0, 120),
                "days_to_expiry": random.randint(10, 365),
                "avg_daily_sales": round(np.random.gamma(2, 2), 2),
                "cold_chain": k["cold_chain"]
            })

    ops_df = pd.DataFrame(data)

    def risk(row):
        score = 0
        if row["days_to_expiry"] <= 30: score += 5
        elif row["days_to_expiry"] <= 60: score += 3
        if row["avg_daily_sales"] < 1: score += 3
        return "🔴 Critical" if score >= 8 else "🟠 Action" if score >= 5 else "🟡 Watch"

    ops_df["risk_bucket"] = ops_df.apply(risk, axis=1)
    ops_df["recommended_reorder_qty"] = np.where(
        (ops_df["avg_daily_sales"] > 3) & (ops_df["quantity"] < 15), 30, 0
    )

    cold_chain_alerts = ops_df[
        (ops_df["cold_chain"] == 1) & (ops_df["risk_bucket"] == "🔴 Critical")
    ]

    total_savings = cold_chain_alerts["quantity"].sum() * 100 * 0.6

    return ops_df, cold_chain_alerts, total_savings

ops_df, cold_chain_alerts, total_savings = build_ops_data()

# -------------------------------
# STREAMLIT UI
# -------------------------------
st.title("🏥 Apollo Pharmacy – Operations AI Control Tower")

col1, col2, col3 = st.columns(3)
col1.metric("🔴 Critical Expiry Items", (ops_df["risk_bucket"]=="🔴 Critical").sum())
col2.metric("🧊 Cold Chain Breaches", cold_chain_alerts.shape[0])
col3.metric("📦 Reorder Alerts", (ops_df["recommended_reorder_qty"]>0).sum())

st.divider()

command = st.sidebar.text_input("🤖 Ask the Ops Agent", "show critical expiry items")

def agent_response(cmd):
    if "critical" in cmd:
        return ops_df[ops_df["risk_bucket"]=="🔴 Critical"].head(20)
    elif "cold" in cmd:
        return cold_chain_alerts.head(20)
    elif "reorder" in cmd:
        return ops_df[ops_df["recommended_reorder_qty"]>0].head(20)
    else:
        return "Command not recognized"

st.subheader("🤖 Agent Response")
st.dataframe(agent_response(command))

st.divider()

st.subheader("📊 Region-wise Expiry Risk")
region_risk = ops_df.groupby(["region","risk_bucket"]).size().unstack().fillna(0)
fig, ax = plt.subplots()
sns.heatmap(region_risk, annot=True, cmap="Reds", ax=ax)
st.pyplot(fig)

st.subheader("💰 Estimated Monthly Savings")
st.success(f"₹ {total_savings:,.0f} potential savings identified")
pip install streamlit
