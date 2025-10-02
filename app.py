import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="Lab Test Visualizer", layout="wide")
st.title("🧪 Lab Test Visualizer")

st.markdown("Upload a CSV file (columns: PatientID, PatientName, TestDate, TestName, Value, Unit, RefLow, RefHigh)")

uploaded = st.file_uploader("Upload CSV file", type=["csv"])
if uploaded:
    df = pd.read_csv(uploaded, parse_dates=["TestDate"])
else:
    st.info("Using sample data.")
    df = pd.read_csv("sample_data.csv", parse_dates=["TestDate"])

df = df.dropna(subset=["PatientID", "TestDate", "TestName", "Value"])
df["TestDate"] = pd.to_datetime(df["TestDate"])

col1, col2, col3 = st.columns([1.5, 1, 2])
with col1:
    patient = st.selectbox("Select Patient", ["All"] + sorted(df["PatientName"].unique().tolist()))
with col2:
    test = st.selectbox("Select Test", ["All"] + sorted(df["TestName"].unique().tolist()))
with col3:
    date_range = st.date_input("Select Date Range", [df["TestDate"].min().date(), df["TestDate"].max().date()])

filtered = df.copy()
if patient != "All":
    filtered = filtered[filtered["PatientName"] == patient]
if test != "All":
    filtered = filtered[filtered["TestName"] == test]
filtered = filtered[(filtered["TestDate"] >= pd.to_datetime(date_range[0])) & (filtered["TestDate"] <= pd.to_datetime(date_range[1]))]

st.markdown(f"**Total Rows:** {len(filtered)}")
st.dataframe(filtered.sort_values(["PatientID","TestDate"]).reset_index(drop=True), use_container_width=True)

def mark_out_of_range(row):
    try:
        low = float(row["RefLow"])
        high = float(row["RefHigh"])
        val = float(row["Value"])
        return val < low or val > high
    except:
        return False

filtered["OutOfRange"] = filtered.apply(mark_out_of_range, axis=1)
st.subheader("⚠️ Out-of-Range Results")
st.dataframe(filtered[filtered["OutOfRange"]==True].reset_index(drop=True), use_container_width=True)

if (test != "All") or (patient != "All" and len(filtered["TestName"].unique())==1):
    fig = px.line(filtered.sort_values("TestDate"), x="TestDate", y="Value", color="PatientName", markers=True,
                  title="Test Trend Over Time")
    st.plotly_chart(fig, use_container_width=True)
else:
    st.info("Select a Patient or Test to view the trend chart.")

csv = filtered.to_csv(index=False)
st.download_button("📥 Download Filtered CSV", csv, file_name="filtered_lab_results.csv", mime="text/csv")
