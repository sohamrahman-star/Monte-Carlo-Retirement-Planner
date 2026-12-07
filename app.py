
import streamlit as st

st.set_page_config(
    page_title="Monte Carlo Retirement Planner",
    layout="wide"
)

st.title("Monte Carlo Retirement Planner")
st.subheader("Retirement Planning & Risk Analysis")

st.success("Environment setup successful!")

st.write("Estimate your probability of retirement success through Monte Carlo simulations.")

age = st.slider("Current Age", 18, 80, 25)
retirement_age = st.slider("Retirement Age", 40, 85, 65)

st.metric("Years Until Retirement", retirement_age - age)
