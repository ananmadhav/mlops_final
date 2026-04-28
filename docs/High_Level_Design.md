# High-Level Design Document

## 1. Introduction
The Green-Flow project provides an automated, observable framework for forecasting household electricity consumption. The design addresses the non-stationarity of energy data by integrating retraining and monitoring.

## 2. Design Principles
* **Modularity:** Decoupled services (Ingestion, Preprocessing, Training) for independent scalability.
* **Reproducibility:** Versioning of data, code, and models via MLflow and Docker.
* **Observability:** Real-time metrics and alerting via Prometheus and Grafana.

## 3. Technology Choices and Rationale

### 3.1. Ridge Regression (L2 Regularization)
Chosen for its balance between interpretability and robustness. It prevents overfitting to sensor noise while providing low-latency inference. 
*Objective:* $||y - Xw||^2_2 + \alpha||w||^2_2$

### 3.2. Apache Airflow
Selected for robust task orchestration. It provides state management, dependency tracking, and automated retry logic that simple scripting cannot offer.

### 3.3. MLflow Tracking
Serves as the Model Registry. It ensures that every retraining cycle is audited, allowing for performance comparison and automated rollback strategies.

## 4. Data Architecture
The system uses a **Shared Volume Strategy** within a Dockerized environment. 
1. **Ingest:** Fetches data to `/app/data/raw`.
2. **Preprocess:** Creates lag features and stores to `/app/data/processed`.
3. **Train:** Reads processed features and logs metrics to the remote MLflow server.

## 5. Resilience & Monitoring
The design incorporates a **Feedback Loop**:
* **Prometheus:** Scrapes real-time statistics.
* **Grafana:** Monitors for Data Drift.
* **Action:** Alerts trigger the Airflow DAG for model maintenance.
