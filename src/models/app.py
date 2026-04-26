import os
import time
import logging
import pandas as pd
import mlflow.sklearn
from fastapi import FastAPI, HTTPException
from prometheus_client import Counter, Histogram, make_asgi_app


logging.basicConfig(
    level=logging.INFO, 
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


RUN_ID = "21b0b293ebaa45a69b2f8fdba92b7735"
MODEL_PATH = "/app/mlruns/1/models/m-3b45abcc62d1477698161832be17b10f/artifacts"

app = FastAPI(title="Green-Flow Residential Energy Forecasting")


PREDICTION_COUNT = Counter("prediction_count", "Total number of energy forecasts made")
LATENCY = Histogram("prediction_latency_seconds", "Time taken for model inference")


if os.path.exists("/app/mlflow.db"):
    db_path = "sqlite:////app/mlflow.db"
    logger.info("Environment: Docker container detected.")
else:
    db_path = f"sqlite:///{os.path.join(os.getcwd(), 'mlflow.db')}"
    logger.info("Environment: Local development detected.")

mlflow.set_tracking_uri(db_path)


try:
    model = mlflow.sklearn.load_model(MODEL_PATH)
    logger.info(f"Model successfully loaded from direct path: {MODEL_PATH}")
except Exception as e:
    logger.error(f"Failed to load model at {MODEL_PATH}: {e}")
    model = None


@app.get("/health")
def health_check():
    if model is None:
        raise HTTPException(status_code=503, detail="Model not loaded")
    return {"status": "healthy", "timestamp": time.time()}


@app.post("/predict")
def predict(data: dict):

    if model is None:
        raise HTTPException(status_code=503, detail="Model not loaded")

    start_time = time.time()
    try:
        processed_data = {
            "power_lag_1": float(data.get("power_lag_1", data.get("sub_1", 0.0))),
            "Voltage": float(data.get("Voltage", 0.0)),
            "Global_intensity": float(data.get("Global_intensity", 0.0))
        }
        
        input_df = pd.DataFrame([processed_data])
        input_df = input_df[["power_lag_1", "Voltage", "Global_intensity"]]
  
        prediction = model.predict(input_df)
        
        PREDICTION_COUNT.inc()
        duration = time.time() - start_time
        LATENCY.observe(duration)
        
        return {
            "prediction_kw": float(prediction[0]),
            "model_run_id": RUN_ID,
            "latency_ms": duration * 1000
        }
    
    except Exception as e:
        logger.error(f"Inference Failure: {e}")
        raise HTTPException(status_code=500, detail=str(e))


metrics_app = make_asgi_app()
app.mount("/metrics", metrics_app)