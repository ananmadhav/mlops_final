import os
import time
import json
import logging
import pandas as pd
import mlflow.sklearn
from fastapi import FastAPI, HTTPException, Request
from starlette.middleware.base import BaseHTTPMiddleware
from prometheus_client import Counter, Histogram, make_asgi_app

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class NoAuthMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        # We manually set the user state to bypass security checks
        request.scope["user"] = {"username": "admin", "role": "Admin"}
        response = await call_next(request)
        return response

app = FastAPI(title="Green-Flow: Automated Energy Forecasting")
app.add_middleware(NoAuthMiddleware)

# --- PROMETHEUS METRICS ---
# ADDED PREDICTION_COUNT HERE
PREDICTION_COUNT = Counter("prediction_total", "Total Number of Predictions")
LATENCY = Histogram("prediction_latency_seconds", "Inference latency")
DRIFT_COUNT = Counter("data_drift_total", "Total drift events detected")
CRITICAL_ALERT = Counter("system_critical_alert", "High-priority drift alerts")
FEEDBACK_COUNT = Counter("feedback_total", "Total feedback points received")

def get_latest_model_automated():
    if os.path.exists("/app"):
        base_dir = "/app/mlruns/1/models"
        config_path = "/app/config/baseline_stats.json"
    else:
        base_dir = os.path.join(os.getcwd(), "mlruns/1/models")
        config_path = os.path.join(os.getcwd(), "config/baseline_stats.json")

    try:
        model_dirs = [d for d in os.listdir(base_dir) if d.startswith('m-')]
        if not model_dirs:
            return None, "none", config_path

        model_dirs.sort(key=lambda x: os.path.getmtime(os.path.join(base_dir, x)), reverse=True)
        latest_folder = model_dirs[0]
        
        artifact_path = os.path.join(base_dir, latest_folder, "artifacts")
        mlmodel_file = os.path.join(artifact_path, "MLmodel")
        
        run_id = "unknown"
        if os.path.exists(mlmodel_file):
            with open(mlmodel_file, "r") as f:
                for line in f:
                    if "run_id:" in line:
                        run_id = line.split("run_id:")[1].strip().strip("'").strip('"')
                        break
        
        return artifact_path, run_id, config_path
    except Exception:
        return None, "error", config_path

MODEL_PATH, active_run_id, CONFIG_PATH = get_latest_model_automated()
model = None

if MODEL_PATH and os.path.exists(MODEL_PATH):
    try:
        model = mlflow.sklearn.load_model(MODEL_PATH)
        logger.info(f"Loaded Run ID [{active_run_id}]")
    except Exception as e:
        logger.error(f"Load Failure: {e}")

try:
    with open(CONFIG_PATH, "r") as f:
        baselines = json.load(f)
except Exception:
    baselines = {}

@app.get("/health")
def health():
    if model is None:
        raise HTTPException(status_code=503, detail="Model unavailable")
    return {"status": "healthy", "run_id": active_run_id}

@app.post("/predict")
def predict(data: dict):
    if not model:
        raise HTTPException(status_code=503)
    
    start = time.time()
    try:
        p_data = {
            "power_lag_1": float(data.get("sub_1", 0.0)),
            "Voltage": float(data.get("Voltage", 240.0)),
            "Global_intensity": float(data.get("Global_intensity", 5.0))
        }

        if baselines:
            diff = abs(p_data["Voltage"] - baselines["Voltage"]["mean"])
            if diff > (2 * baselines["Voltage"]["std"]):
                DRIFT_COUNT.inc()
            if diff > (3 * baselines["Voltage"]["std"]):
                CRITICAL_ALERT.inc()

        df = pd.DataFrame([p_data])[["power_lag_1", "Voltage", "Global_intensity"]]
        pred = model.predict(df)
        
        # This will now work because the variable is defined above
        PREDICTION_COUNT.inc()
        LATENCY.observe(time.time() - start)
        
        return {
            "prediction_kw": float(pred[0]),
            "model_run_id": active_run_id,
            "latency_ms": (time.time() - start) * 1000
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/feedback")
def feedback(data: dict):
    FEEDBACK_COUNT.inc()
    log_dir = "/app/data" if os.path.exists("/app") else "data"
    os.makedirs(log_dir, exist_ok=True)
    with open(os.path.join(log_dir, "feedback_log.csv"), "a") as f:
        f.write(f"{time.time()},{data.get('actual_kw', 0.0)}\n")
    return {"status": "recorded"}

app.mount("/metrics", make_asgi_app())

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)