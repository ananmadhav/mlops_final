import pandas as pd
import os

# Added **kwargs to ignore Airflow internal variables like 'conf' and 'inlets'
def run_ingestion(input_path='/app/household_power_consumption.txt', **kwargs):
    print(f"Starting ingestion for: {input_path}")
    
    # Check if file exists
    if not os.path.exists(input_path):
        raise FileNotFoundError(f"Missing input file: {input_path}")

    # Load data
    df = pd.read_csv(input_path, sep=';', low_memory=False, na_values=['?'])
    
    # 3. DIRECTORY PROTECTION: Ensure the raw data folder exists
    output_dir = "/app/data/raw"
    if not os.path.exists(output_dir):
        os.makedirs(output_dir, exist_ok=True)
        
    save_path = os.path.join(output_dir, "train_baseline.csv")
    
    # Save the file
    print(f"Saving ingested data to {save_path}...")
    df.to_csv(save_path, index=False)
    print("Ingestion Task Complete.")