from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime
import sys
import os
import inspect

# 1. Add src subdirectories to the system path
sys.path.append('/app/src/ingestion')
sys.path.append('/app/src/models')
sys.path.append('/app/src/preprocessing')

def run_task(**kwargs):
    import importlib
    
    # Extract management variables
    module_name = kwargs.pop('module_name')
    func_name = kwargs.pop('func_name')
    
    # Import the actual function
    module = importlib.import_module(module_name)
    func = getattr(module, func_name)
    
    # FIX: Only pass arguments that the function explicitly accepts in its signature
    # This automatically ignores 'conf', 'inlets', 'outlets', etc.
    sig = inspect.signature(func)
    filtered_kwargs = {k: v for k, v in kwargs.items() if k in sig.parameters}
    
    return func(**filtered_kwargs)

default_args = {
    'owner': 'anan',
    'start_date': datetime(2024, 1, 1),
}

with DAG(
    'green_flow_energy_pipeline',
    default_args=default_args,
    schedule_interval=None,
    catchup=False,
) as dag:

    ingest = PythonOperator(
        task_id='ingest_data',
        python_callable=run_task,
        op_kwargs={
            'module_name': 'ingest_pipeline', 
            'func_name': 'run_ingestion',
            'input_path': '/app/household_power_consumption.txt'
        }
    )

    preprocess = PythonOperator(
        task_id='preprocess_data',
        python_callable=run_task,
        op_kwargs={
            'module_name': 'preprocess', 
            'func_name': 'preprocess_data',
            'input_path': '/app/data/raw/train_baseline.csv',
            'output_path': '/app/data/processed/train_processed.csv'
        }
    )

    train = PythonOperator(
        task_id='model_training',
        python_callable=run_task,
        op_kwargs={'module_name': 'train', 'func_name': 'train_model'},
        pool='model_training_pool'
    )

    ingest >> preprocess >> train