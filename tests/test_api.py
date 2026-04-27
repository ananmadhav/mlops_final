import requests

def test_backend_health():
    response = requests.get("http://localhost:8000/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"

def test_prediction_logic():
    payload = {"sub_1": 0.0, "Voltage": 230.0, "Global_intensity": 10.0}
    response = requests.post("http://localhost:8000/predict", json=payload)
    assert response.status_code == 200
    assert "prediction_kw" in response.json()