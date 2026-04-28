# Green-Flow: Household Energy Forecasting Pipeline

Name: Anan Madhav T V

Roll No: MM22B013

## 1. Project Overview
**Green-Flow** is an end-to-end MLOps infrastructure designed to automate the lifecycle of a household electricity consumption forecasting model. The system addresses the challenge of non-stationary energy data by integrating automated orchestration, experiment tracking, and proactive monitoring to detect data drift and trigger retraining cycles.

### Key Features:
* **Automated Orchestration:** Uses Apache Airflow to manage data ingestion, preprocessing, and model training.
* **Experiment Tracking:** Utilizes MLflow to log model parameters, metrics (MSE, $R^2$), and versioned artifacts.
* **Observability & Alerting:** Real-time monitoring via Prometheus and Grafana, with SMTP alerts for data drift detection.
* **Containerized Deployment:** Fully dockerized microservices architecture for environmental consistency.
* **Data Versioning:** Integrated with DVC (Data Version Control) for tracking dataset changes.

---

## 2. System Architecture
The system follows a decoupled microservices architecture, ensuring modularity and resilience. 

![Architecture Diagram](./docs/Architecture_Design.md)

* **Orchestration:** Airflow DAGs schedule the pipeline tasks in a strict sequence.
* **Tracking:** MLflow serves as the central repository for all experiment metadata and model artifacts.
* **Monitoring:** Prometheus scrapes metrics from the inference engine to detect statistical shifts.
* **Inference:** A Streamlit-based frontend allows users to interact with the model and visualize historical trends.

---

## 3. Project Structure
The repository is organized according to standard MLOps best practices, as shown in the project explorer:

```text
MLOPS_FINAL/
├── .dvc/               # Data Version Control configuration
├── config/             # Monitoring and baseline configurations
│   ├── baseline_stats.json
│   └── prometheus.yml
├── dags/               # Airflow Directed Acyclic Graphs
│   └── energy_pipeline.py
├── data/               # Persistent data storage (Raw & Processed)
│   ├── processed/
│   └── raw/
├── docker/             # Container definitions
│   ├── Dockerfile.backend
│   └── Dockerfile.frontend
├── docs/               # Technical and user documentation
│   ├── Architecture_Design.md
│   ├── High_Level_Design.md
│   ├── Low_Level_Design.md
│   ├── Test_Plan_Test_Cases.md
│   └── User_Manual.md
├── mlruns/             # Persistent MLflow experiment logs
├── src/                # Core application logic
│   ├── ingestion/      # Data acquisition pipeline
│   ├── models/         # Training and API logic (train.py, app.py)
│   ├── preprocessing/  # Feature engineering and cleaning
│   └── ui/             # Streamlit interface (main.py)
├── tests/              # Automated unit and integration tests
├── docker-compose.yml  # Multi-container orchestration
├── dvc.yaml            # Data pipeline orchestration
├── mlflow.db           # MLflow tracking database
├── MLproject           # MLflow project specification
└── requirements.txt    # Python environment dependencies
```

---

## 4. Documentation
Comprehensive documentation for the Green-Flow system is available in the `docs/` directory:

* [**Architecture Design**](./docs/Architecture_Design.md): Detailed explanation of system blocks and communication protocols.
* [**High-Level Design (HLD)**](./docs/High_Level_Design.md): Strategic rationale, design choices, and architectural trade-offs.
* [**Low-Level Design (LLD)**](./docs/Low_Level_Design.md): Endpoint definitions, I/O specifications, and data schemas.
* [**Test Plan & Test Cases**](./docs/Test_Plan_Test_Cases.md): QA strategy, unit tests, and resilience verification.
* [**User Manual**](./docs/User_Manual.md): Operational guide for navigating the dashboard and interpreting alerts.

---

## 5. Deployment & Usage

### Prerequisites
* Docker and Docker Compose
* DVC (for data management)

### Installation & Execution
1.  **Start the Infrastructure:**
    ```bash
    docker-compose up -d
    ```

2.  **Access Dashboards:**
    * **Airflow:** `http://localhost:8080` (Default: admin/admin)
    * **MLflow:** `http://localhost:5000`
    * **Streamlit (User UI):** `http://localhost:8501`
    * **Grafana:** `http://localhost:3000`

---

## 6. MLOps Workflow
1.  **Ingest:** New data is collected and versioned via DVC.
2.  **Preprocess:** Temporal lag features ($P_{t-1}$) are generated.
3.  **Train:** Airflow triggers a training run; metrics are logged to MLflow.
4.  **Monitor:** Prometheus monitors real-time stats for drift.
5.  **Retrain:** Alerts trigger the DAG to update the model on the latest data distribution.

