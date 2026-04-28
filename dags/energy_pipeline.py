import os
import importlib
import logging
import inspect
from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.models import Pool
from airflow.utils.session import create_session

try:
    with create_session() as session:
        if not session.query(Pool).filter(Pool.pool == 'model_training_pool').first():
            new_pool = Pool(
                pool='model_training_pool', 
                slots=1, 
                description="Limit concurrent model training tasks",
                include_deferred=False 
            )
            session.add(new_pool)
            session.commit()
except Exception as e:
    logging.warning(f"Could not auto-create pool: {str(e)}")

def run_task(module_name, function_name, **kwargs):
    try:
        module = importlib.import_module(module_name)
        func = getattr(module, function_name)
        sig = inspect.signature(func)
        params = sig.parameters
        has_kwargs = any(p.kind == p.VAR_KEYWORD for p in params.values())
        if has_kwargs:
            return func(**kwargs)
        filtered_kwargs = {k: v for k, v in kwargs.items() if k in params}
        return func(**filtered_kwargs)
    except Exception as e:
        logging.error(f"Task Execution Failed: {str(e)}")
        raise

default_args = {
    'owner': 'anan',
    'start_date': datetime(2025, 1, 1),
    'retries': 0,
    'retry_delay': timedelta(minutes=5),
}

with DAG(
    'green_flow_energy_pipeline',
    default_args=default_args,
    schedule_interval='@weekly', 
    catchup=False,
    tags=['mlops', 'energy'],
) as dag:

    ingest_data = PythonOperator(
        task_id='ingest_data',
        python_callable=run_task,
        op_kwargs={
            'module_name': 'src.ingestion.ingest_pipeline',
            'function_name': 'run_ingestion'
        },
    )

    preprocess_task = PythonOperator(
        task_id='preprocess_data',
        python_callable=run_task,
        op_kwargs={
            'module_name': 'src.preprocessing.preprocess',
            'function_name': 'preprocess_data',
            'input_path': '/app/data/raw/train_baseline.csv',
            'output_path': '/app/data/processed/train_processed.csv'
        },
    )

    model_training = PythonOperator(
        task_id='model_training',
        python_callable=run_task,
        op_kwargs={
            'module_name': 'src.models.train',
            'function_name': 'train_model'
        },
        pool='model_training_pool'
    )

    ingest_data >> preprocess_task >> model_training