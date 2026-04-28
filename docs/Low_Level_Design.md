# Low-Level Design Document

## 1. REST API Specification (FastAPI)

### /predict (POST)
Inference endpoint for real-time energy forecasting.
* **Input Schema:**
    ```json
    {
      "Voltage": 234.8,
      "Global_intensity": 18.2,
      "power_lag_1": 4.15
    }
    ```
* **Output Schema:**
    ```json
    {
      "prediction": 4.22,
      "status": "success"
    }
    ```

### /health (GET)
Basic health check for container orchestration.
* **Output:** `{"status": "healthy"}`

---

## 2. Airflow Task I/O

| Task | Input | Output | Details |
| :--- | :--- | :--- | :--- |
| **Ingest** | External CSV | `data/raw/train_baseline.csv` | Initial data download. |
| **Preprocess** | `data/raw/train_baseline.csv` | `data/processed/train_processed.csv` | Feature engineering. |
| **Train** | `data/processed/train_processed.csv` | MLflow SQLite/Artifacts | Model training and logging. |

---

## 3. Data Definitions

### Raw Data (CSV)
Columns: `Date`, `Time`, `Global_active_power`, `Voltage`, `Global_intensity`, `Global_reactive_power`, `Sub_metering_1`, `Sub_metering_2`, `Sub_metering_3`.

### Processed Features
* `power_lag_1`: Created via `df['Global_active_power'].shift(1)`.
* Target Variable: `Global_active_power`.

---

## 4. Environment Variables
* `MLFLOW_TRACKING_URI`: `http://mlflow:5000`
* `_PIP_ADDITIONAL_REQUIREMENTS`: Package list for Airflow workers.
* `PYTHONPATH`: `/app`
