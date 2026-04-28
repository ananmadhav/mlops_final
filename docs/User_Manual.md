# Green-Flow: User Manual

Welcome to **Green-Flow**, your intelligent home energy assistant. This guide will help you navigate the application and understand how to manage your household electricity forecasts.

---

## 1. Accessing the Dashboard
To start monitoring your energy, open your web browser and go to:
`http://localhost:8501`

---

## 2. Using the Prediction Tool
The Prediction Tool helps you estimate upcoming energy costs.
1. **Navigate** to the 'Energy Prediction' tab in the sidebar.
2. **Adjust the Sliders** to match your current household activity (e.g., if many lights are on, Intensity will be higher).
3. **Click Predict** to see the estimated energy usage in Kilowatts (kW).

---

## 3. Maintenance and Accuracy
The system stays accurate by constantly checking its predictions against reality.

### Critical Data Drift Alerts
If the system detects that your energy habits have changed significantly (for example, during summer when AC usage spikes), it will trigger an alert.
* **Email Notification:** You may receive a notice to your registered email.
* **Automatic Update:** The system will automatically "retrain" itself to learn your new habits. No manual action is required from the user during this time.

---

## 4. Troubleshooting
* **Dashboard won't load:** Ensure the Green-Flow "Docker" services are running on your main computer.
* **Inaccurate Predictions:** Check if the system has recently been retrained. Accuracy usually improves 24 hours after a "Data Drift" alert.

---
*Developed for the MLOps Final Project - IIT Madras (2026)*
