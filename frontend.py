import streamlit as st
import requests
import plotly.express as px
import pandas as pd

# Configuration
st.set_page_config(page_title="AI Financial Advisor", layout="wide")

# Header & Architecture Image
st.title("🤖 AI Financial Advisor")
st.markdown("Powered by Google Gemini & FastAPI")

with st.expander("View System Architecture"):
    try:
        st.image("image_1e6a00.png", caption="System Architecture Diagram", use_container_width=True)
    except FileNotFoundError:
        st.warning("Architecture image 'image_1e6a00.png' not found in the directory.")

st.divider()

# Input Modules
st.sidebar.header("Your Financial Profile")
profile_type = st.sidebar.selectbox("Profile Stage", ["Student", "Working Professional", "Retiree"])
income = st.sidebar.number_input("Monthly Income (₹)", min_value=0.0, value=60000.0, step=1000.0)
expenses = st.sidebar.number_input("Monthly Expenses (₹)", min_value=0.0, value=35000.0, step=1000.0)
savings = st.sidebar.number_input("Current Savings (₹)", min_value=0.0, value=50000.0, step=1000.0)
debts = st.sidebar.number_input("Outstanding Debt (₹)", min_value=0.0, value=10000.0, step=1000.0)
goals = st.sidebar.text_area("Financial Goals", "Pay off debt and start investing in SIPs.")

if st.sidebar.button("Generate Financial Plan"):
    with st.spinner("Analyzing your finances with Gemini AI..."):
        # Prepare payload for FastAPI
        payload = {
            "profile_type": profile_type,
            "income": income,
            "expenses": expenses,
            "savings": savings,
            "debts": debts,
            "goals": goals
        }
        
        # Call FastAPI Backend
        try:
            response = requests.post("http://localhost:8000/analyze", json=payload)
            response.raise_for_status()
            data = response.json()
            
            metrics = data["metrics"]
            advice = data["advice"]

            # Visualizations & Metrics Dashboard
            col1, col2, col3 = st.columns(3)
            col1.metric("Savings Rate", f"{metrics['savings_rate']}%")
            col2.metric("Debt-to-Income (Monthly)", f"{metrics['dti_ratio']}%")
            col3.metric("Net Cash Flow", f"₹{metrics['net_cash_flow']}")

            st.divider()

            # Data Visualization using Plotly
            st.subheader("📊 Financial Breakdown")
            chart_col1, chart_col2 = st.columns(2)
            
            with chart_col1:
                # Income Allocation Pie Chart
                labels = ['Expenses', 'Savings/Surplus']
                values = [expenses, metrics['net_cash_flow']]
                fig_pie = px.pie(names=labels, values=values, title="Monthly Income Allocation", hole=0.4)
                st.plotly_chart(fig_pie, use_container_width=True)

            with chart_col2:
                # Current Wealth vs Debt Bar Chart
                df_bar = pd.DataFrame({
                    "Category": ["Current Savings", "Outstanding Debt"],
                    "Amount (₹)": [savings, debts]
                })
                fig_bar = px.bar(df_bar, x="Category", y="Amount (₹)", title="Savings vs Debt", color="Category")
                st.plotly_chart(fig_bar, use_container_width=True)

            st.divider()

            # Display AI Advice
            st.subheader("🧠 Personalized AI Strategy")
            st.markdown(advice)

        except requests.exceptions.RequestException as e:
            st.error(f"Error connecting to backend API: {e}. Ensure FastAPI is running on port 8000.")
