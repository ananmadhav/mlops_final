import pandas as pd
import os
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def preprocess_data(input_path, output_path, **kwargs):
    try:
        logging.info(f"Loading data from {input_path}")
        df = pd.read_csv(input_path)


        df['power_lag_1'] = df['Global_active_power'].shift(1)
        df = df.dropna()

        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        df.to_csv(output_path, index=False)
        logging.info(f"Processed data saved to {output_path}")

    except Exception as e:
        logging.error(f"Preprocessing failed: {e}")
        raise

if __name__ == "__main__":
    preprocess_data('data/raw/train_baseline.csv', 'data/processed/train_processed.csv')