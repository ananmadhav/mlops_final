from fastapi import FastAPI, HTTPException
import mlflow.sklearn
import pandas as pd
import logging
from prometheus_client import Counter, Histogram, make_asgi_app
import time


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Green-Flow Energy Forecasting API")

PREDICTION_COUNT = Counter("prediction_count", "Total number of predictions")
LATENCY = Histogram("prediction_latency_seconds", "Time taken for prediction")


RUN_ID = "21b0b293ebaa45a69b2f8fdba92b7735" 
model_uri = f"runs:/{RUN_ID}/energy_model"
model = mlflow.sklearn.load_model(model_uri)

@app.get("/health") 
def health_check():
    return {"status": "healthy", "timestamp": time.time()}

@app.post("/predict")
def predict(data: dict):
    start_time = time.time()
    try:
        input_df = pd.DataFrame([data])
        prediction = model.predict(input_df)
        
        PREDICTION_COUNT.inc()
        LATENCY.observe(time.time() - start_time)
        
        return {"prediction": float(prediction[0]), "unit": "kW"}
    
    except Exception as e:
        logger.error(f"Inference error: {e}") 
        raise HTTPException(status_code=500, detail="Prediction failed")

metrics_app = make_asgi_app()
app.mount("/metrics", metrics_app)