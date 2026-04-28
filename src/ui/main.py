import streamlit as st
import requests

st.set_page_config(page_title="Green-Flow Energy", layout="wide")

st.title("Green-Flow: Residential Energy Forecasting")
st.markdown("---")

tab1, tab2 = st.tabs(["Forecasting & Feedback", "MLOps Pipeline Console"])

with tab1:
    col1, col2 = st.columns(2)

    with col1:
        with st.form("prediction_form"):
            st.subheader("Generate Forecast")
            voltage = st.number_input("Voltage (V)", value=240.0, step=0.1)
            intensity = st.number_input("Global Intensity (A)", value=5.0, step=0.1)
            sub_1 = st.number_input("Kitchen Reading (kW)", value=0.0, step=0.1)
            submit = st.form_submit_button("Predict Consumption")

        if submit:
            backend_url = "http://backend:8000/predict"
            try:
                requests.get("http://backend:8000/health", timeout=1)
            except:
                backend_url = "http://localhost:8000/predict"

            try:
                res = requests.post(backend_url, 
                                   json={"sub_1": sub_1, "Voltage": voltage, "Global_intensity": intensity})
                if res.status_code == 200:
                    out = res.json()
                    st.success(f"Predicted Power: {out['prediction_kw']:.4f} kW")
                    st.info(f"Model ID: {out['model_run_id']}")
                    st.caption(f"Inference Latency: {out['latency_ms']:.2f}ms")
                else:
                    st.error(f"Backend Error: {res.text}")
            except Exception as e:
                st.error(f"Connection Failed: {e}")

    with col2:
        with st.form("feedback_form"):
            st.subheader("Ground Truth Feedback")
            st.write("Submit actual consumption to monitor performance decay.")
            actual = st.number_input("Actual Consumption (kW)", min_value=0.0, step=0.1)
            fb_submit = st.form_submit_button("Submit Feedback")

        if fb_submit:
            fb_url = "http://backend:8000/feedback"
            try:
                requests.get("http://backend:8000/health", timeout=1)
            except:
                fb_url = "http://localhost:8000/feedback"

            try:
                fb_res = requests.post(fb_url, json={"actual_kw": actual})
                st.success("Feedback recorded successfully.")
            except Exception as e:
                st.error(f"Failed to log feedback: {e}")

with tab2:
    st.subheader("Pipeline Management & Infrastructure")
    
    col_status, col_links = st.columns(2)
    
    with col_status:
        st.write("**Infrastructure Health**")
        try:
            health_res = requests.get("http://backend:8000/health", timeout=2).json()
            st.write(f"Backend: :green[Healthy]")
            st.write(f"Active Model: `{health_res['run_id']}`")
        except:
            st.write(f"Backend: :red[Unreachable]")

    with col_links:
        st.write("**Orchestration Links**")
        st.markdown("[Open Airflow DAG Console](http://localhost:8080)")
        st.markdown("[Open MLflow Tracking](http://localhost:5000)")
        st.markdown("[Open Grafana Dashboard](http://localhost:3000)")