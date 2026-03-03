import streamlit as st
import pandas as pd
import numpy as np

st.set_page_config(page_title="Retail Stockout Prediction Dashboard", layout="wide")

st.title("📊 Store-Level Stockout Prediction & Replenishment Planner")

# -----------------------------
# Sample Data
# -----------------------------
data = {
    "SKU": ["TSHIRT1", "TSHIRT2", "TSHIRT3", "TSHIRT4", "TSHIRT5", "TSHIRT6"],
    "Current_Stock": [20, 9, 11, 56, 45, 10],
    "Last_30_Days_Sales": [100, 43, 59, 11, 233, 98],
    "Lead_Time": [5, 9, 5, 4, 3, 3],
    "Seasonality_Index": [1.2, 1.3, 1.1, 1.4, 1.0, 1.5]
}

df = pd.DataFrame(data)

# -----------------------------
# Sidebar Controls
# -----------------------------
st.sidebar.header("⚙️ Business Parameters")

safety_stock_percent = st.sidebar.slider(
    "Safety Stock % of Lead Time Demand",
    min_value=0,
    max_value=50,
    value=20
)

# -----------------------------
# Core Calculations
# -----------------------------

# Daily Adjusted Sales
df["DAS"] = (df["Last_30_Days_Sales"] / 30) * df["Seasonality_Index"]

# Days of Cover
df["DOC"] = df["Current_Stock"] / df["DAS"]

# Lead Time Demand
df["Lead_Time_Demand"] = df["DAS"] * df["Lead_Time"]

# Safety Stock
df["Safety_Stock"] = df["Lead_Time_Demand"] * (safety_stock_percent / 100)

# Reorder Point
df["Reorder_Point"] = df["Lead_Time_Demand"] + df["Safety_Stock"]

# Replenishment Qty
df["Replenishment_Qty"] = np.maximum(df["Reorder_Point"] - df["Current_Stock"], 0).round(0)

# Risk Classification
def classify_risk(row):
    if row["DOC"] < row["Lead_Time"]:
        return "🔴 High Risk"
    elif row["DOC"] < row["Lead_Time"] + 2:
        return "🟠 Medium Risk"
    else:
        return "🟢 Safe"

df["Risk"] = df.apply(classify_risk, axis=1)

# Round for display
df_display = df.copy()
df_display = df_display.round({
    "DAS": 2,
    "DOC": 2,
    "Lead_Time_Demand": 2,
    "Safety_Stock": 2,
    "Reorder_Point": 2
})

# -----------------------------
# Dashboard Metrics
# -----------------------------
st.subheader("📈 Overview Metrics")

col1, col2, col3 = st.columns(3)

high_risk_count = df[df["Risk"] == "🔴 High Risk"].shape[0]
medium_risk_count = df[df["Risk"] == "🟠 Medium Risk"].shape[0]
total_replenishment = int(df["Replenishment_Qty"].sum())

col1.metric("🔴 High Risk SKUs", high_risk_count)
col2.metric("🟠 Medium Risk SKUs", medium_risk_count)
col3.metric("📦 Total Suggested Replenishment", total_replenishment)

# -----------------------------
# SKU Table
# -----------------------------
st.subheader("📋 SKU-Level Analysis")

st.dataframe(df_display, use_container_width=True)

# -----------------------------
# Risk Distribution Chart
# -----------------------------
st.subheader("📊 Risk Distribution")

risk_counts = df["Risk"].value_counts()
st.bar_chart(risk_counts)

# -----------------------------
# High Risk Highlight Section
# -----------------------------
st.subheader("🚨 Immediate Attention Required")

high_risk_df = df_display[df_display["Risk"] == "🔴 High Risk"]

if not high_risk_df.empty:
    st.dataframe(high_risk_df, use_container_width=True)
else:
    st.success("No High Risk SKUs 🎉")
