import pandas as pd
import json
import os
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def compute_stats():
    try:
        df = pd.read_csv('data/raw/train_baseline.csv')
        
        features = ['Global_active_power', 'Voltage', 'Global_intensity']
        stats = {}

        for feat in features:
            stats[feat] = {
                "mean": float(df[feat].mean()),
                "std": float(df[feat].std()),
                "min": float(df[feat].min()),
                "max": float(df[feat].max())
            }
        
        os.makedirs('config', exist_ok=True)
        with open('config/baseline_stats.json', 'w') as f:
            json.dump(stats, f, indent=4)
            
        logging.info("Baseline statistics calculated and saved to config/baseline_stats.json")
    except Exception as e:
        logging.error(f"Error during baseline calculation: {e}") 

if __name__ == "__main__":
    compute_stats()