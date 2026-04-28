# Architecture Design Document

## 1. System Overview
The Green-Flow Forecasting System is a containerized MLOps infrastructure designed to automate the lifecycle of an electricity consumption prediction model. The architecture is built on a decoupled microservices pattern using Docker, ensuring portability and isolation. It integrates automated orchestration, experiment tracking, and real-time monitoring to handle non-stationary household power data.

## 2. Architecture Diagram Description
The system consists of several interconnected modules running in isolated Docker containers:
* **Data Ingestion:** The entry point for raw CSV data.
* **Orchestration (Airflow):** Manages the sequence of tasks (Ingest -> Preprocess -> Train).
* **Tracking Server (MLflow):** Stores model versions, parameters, and metrics.
* **Monitoring (Prometheus/Grafana):** Tracks system health and data drift.
* **User Interface (Streamlit):** Handles user interactions and model inference.

## 3. Component Breakdown

### 3.1. Orchestration Layer (Apache Airflow)
The orchestration layer manages the Directed Acyclic Graph (DAG). It utilizes the `SequentialExecutor` to handle dependencies between stages. The Airflow worker executes Python-based tasks that interact with shared Docker volumes to pass data between pipeline stages.

### 3.2. Experiment Tracking (MLflow)
MLflow acts as a centralized tracking server. It records:
* **Hyperparameters:** e.g., alpha values for Ridge Regression.
* **Metrics:** Mean Squared Error (MSE) and R-Squared ($R^2$).
* **Artifacts:** Binary model files for versioning.

### 3.3. Monitoring and Alerting (Prometheus & Grafana)
Prometheus periodically scrapes metrics from the Streamlit engine. Grafana provides a visualization interface and implements alerting logic based on data drift detection. When statistical deviations are detected, an SMTP alert is triggered to initiate an automated retraining cycle.

## 4. Communication Protocols

| Source Service | Target Service | Protocol | Primary Payload |
| :--- | :--- | :--- | :--- |
| Airflow Worker | MLflow Server | REST / HTTP | Metrics & Model Artifacts |
| Prometheus | Streamlit/API | HTTP Scrape | System Performance Stats |
| Grafana | SMTP Server | SMTP (587) | Drift Alerts |
| Services | Shared Volume | POSIX I/O | CSV Datasets |
