# Test Plan & Test Cases

## 1. Introduction
This document outlines the testing strategy for the Green-Flow energy forecasting system. The plan ensures the integrity of the data pipeline, model accuracy tracking, and system-wide observability.

## 2. Test Strategy
* **Unit Tests:** Individual function verification (Data cleaning, shift logic).
* **Integration Tests:** Inter-service communication (Airflow -> MLflow, Prometheus -> FastAPI).
* **ML Tests:** Validation of $R^2$ and MSE thresholds.
* **Resilience Tests:** Data drift and recovery scenarios.

## 3. Test Cases

### 3.1. Data Ingestion & Preprocessing
| ID | Title | Expected Result |
| :--- | :--- | :--- |
| **TC_01** | CSV Path Validation | Task finds file at `/app/data/raw/train_baseline.csv`. |
| **TC_02** | Lag Feature Logic | `power_lag_1` matches shifted value of target. |
| **TC_03** | Missing Data | Preprocessor handles NaNs without pipeline crash. |

### 3.2. Infrastructure & MLOps
| ID | Title | Expected Result |
| :--- | :--- | :--- |
| **TC_04** | MLflow Connectivity | Successful connection to `http://mlflow:5000` (No 403 error). |
| **TC_05** | Metric Logging | $R^2$ and MSE visible in MLflow dashboard after training. |
| **TC_06** | Artifact Persistence | Model files persist after container restart via volumes. |

### 3.3. Observability
| ID | Title | Expected Result |
| :--- | :--- | :--- |
| **TC_07** | Prometheus Scraping | Backend endpoint status is 'UP' in Prometheus UI. |
| **TC_08** | Drift Alert Trigger | Outlier data increments drift counters in Grafana. |
| **TC_09** | Email Notification | Alert email delivered to `clan2439@gmail.com` during drift. |

## 4. Performance Benchmarks
* **Inference Latency:** < 100ms (P95).
* **Retraining Time:** < 5 minutes for baseline dataset.
* **System Recovery:** Automated DAG retry on transient volume failures.


