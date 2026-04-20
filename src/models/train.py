import pandas as pd
import mlflow
import mlflow.sklearn
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_squared_error, r2_score
import logging
import os

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def train_model():
    try:
        mlflow.set_experiment("Green-Flow-Forecasting")
        
        with mlflow.start_run():
            logging.info("Loading processed data...")
            train_df = pd.read_csv('data/processed/train_processed.csv')
            
            X = train_df[['power_lag_1', 'Voltage', 'Global_intensity']]
            y = train_df['Global_active_power']
            
    
            alpha = 1.0
            model = Ridge(alpha=alpha)
            model.fit(X, y)
            
            predictions = model.predict(X)
            mse = mean_squared_error(y, predictions)
            r2 = r2_score(y, predictions)
            
            mlflow.log_param("alpha", alpha)
            mlflow.log_metric("mse", mse)
            mlflow.log_metric("r2", r2)
            mlflow.sklearn.log_model(model, "energy_model")
            
            logging.info(f"Training complete. MSE: {mse:.4f}, R2: {r2:.4f}")

    except Exception as e:
        logging.error(f"Training failed: {e}") 

if __name__ == "__main__":
    train_model()