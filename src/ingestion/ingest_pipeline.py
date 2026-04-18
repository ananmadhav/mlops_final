import pandas as pd
import os

def run_ingestion():
 
    input_file = 'household_power_consumption.txt'
    output_dir = 'data/raw'
    os.makedirs(output_dir, exist_ok=True)

    print("Reading original dataset...")
    df = pd.read_csv(input_file, sep=';', low_memory=False, 
                     na_values=['?'], nrows=100000)


    df = df.dropna() 

    train_baseline = df.iloc[:70000]
    drift_test = df.iloc[70000:].copy()
    
    drift_test['Global_active_power'] = drift_test['Global_active_power'] * 1.4

    train_baseline.to_csv(f'{output_dir}/train_baseline.csv', index=False)
    drift_test.to_csv(f'{output_dir}/drifted_test.csv', index=False)
    
    print(f"Data saved to {output_dir}")

if __name__ == "__main__":
    run_ingestion()