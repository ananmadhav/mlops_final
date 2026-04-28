import pandas as pd
import mlflow
import mlflow.sklearn
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_squared_error, r2_score
import logging
import os

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def train_model(**kwargs):
    try:
        # Get URI from environment or default to service name
        tracking_uri = os.getenv("MLFLOW_TRACKING_URI", "http://mlflow:5000")
        logging.info(f"Using MLflow Tracking URI: {tracking_uri}")
        mlflow.set_tracking_uri(tracking_uri)
        
        mlflow.set_experiment("Green-Flow-Forecasting")
        
        with mlflow.start_run():
            logging.info("Loading processed data...")
            train_df = pd.read_csv('/app/data/processed/train_processed.csv')
            
            X = train_df[['power_lag_1', 'Voltage', 'Global_intensity']]
            y = train_df['Global_active_power']
            
            model = Ridge(alpha=1.0)
            model.fit(X, y)
            
            mse = mean_squared_error(y, model.predict(X))
            r2 = r2_score(y, model.predict(X))
            
            mlflow.log_param("alpha", 1.0)
            mlflow.log_metric("mse", mse)
            mlflow.log_metric("r2", r2)
            mlflow.sklearn.log_model(model, "energy_model")
            
            logging.info(f"Training complete. MSE: {mse:.4f}")

    except Exception as e:
        logging.error(f"Training failed: {e}")
        raise

if __name__ == "__main__":
    train_model()