import streamlit as st
import requests

st.set_page_config(page_title="Green-Flow Energy Forecast", layout="centered")

st.title("⚡ Green-Flow: Residential Energy Forecasting")
st.write("Predict household power consumption based on real-time metrics.")

with st.form("prediction_form"):
    st.subheader("Input Parameters")
    voltage = st.number_input("Voltage (V)", value=240.0)
    intensity = st.number_input("Global Intensity (A)", value=5.0)
    sub_1 = st.number_input("Kitchen (Sub Meter 1)", value=0.0)
    
    submit = st.form_submit_button("Predict Consumption")

if submit:
    backend_url = "http://backend:8000/predict"

    payload = {
        "sub_1": sub_1, 
        "Voltage": voltage,
        "Global_intensity": intensity
    }
        
    try:
        response = requests.post(backend_url, json=payload)
        if response.status_code == 200:
            result = response.json()
            st.success(f"Predicted Power: {result['prediction_kw']:.4f} kW")
            st.info(f"Model ID: {result['model_run_id']}")
        else:
            st.error(f"Backend Error: {response.text}")
    except Exception as e:
        st.error(f"Could not connect to backend: {e}")