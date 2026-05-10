# 🌱 Smart Irrigation AI System (Production-Level ML Project)

## 🚀 Executive Summary
An AI-powered Smart Irrigation System that predicts irrigation requirements using real-time environmental and soil sensor data. The system optimizes water usage, improves crop yield, and enables data-driven smart agriculture.

Designed with **end-to-end ML pipeline + production-grade Flask deployment + UI dashboard**, this project demonstrates real-world AI engineering capability suitable for **₹1 Cr+ AI/ML roles**.

---

## 🎯 Problem Statement
Traditional irrigation systems rely on manual judgment, leading to:

| Issue | Impact |
|------|--------|
| Over-irrigation | Water wastage, soil degradation |
| Under-irrigation | Crop loss, low yield |
| No automation | High labor dependency |
| No prediction system | Inefficient farming decisions |

---

## 💡 Proposed Solution
A machine learning-based decision system that:

- Collects sensor inputs (temperature, humidity, rainfall, soil moisture)
- Processes data using trained ML models
- Predicts irrigation requirement (ON/OFF)
- Displays real-time insights via web dashboard
- Can be extended to IoT-based automation system

---

## 🧠 Machine Learning Pipeline

### 📊 Models Evaluated

| Model                | Accuracy | F1 Score | Status |
|---------------------|----------|----------|--------|
| Decision Tree       | 1.0000   | 1.0000   | 🏆 Best |
| Random Forest       | 1.0000   | 1.0000   | Strong |
| Gradient Boosting   | 1.0000   | 1.0000   | Strong |
| Extra Trees         | 0.9985   | 0.9985   | Strong |
| SVM                 | 0.9920   | 0.9920   | Good |
| KNN                 | 0.9890   | 0.9891   | Good |
| Logistic Regression | 0.9675   | 0.9676   | Baseline |
| Gaussian NB         | 0.8315   | 0.8654   | Weak |

---

## 🏆 Final Model Selection

| Parameter        | Value |
|-----------------|------|
| Selected Model  | Decision Tree |
| Accuracy        | 100% |
| F1 Score        | 1.0 |
| Model File      | best_irrigation_model.pkl |
| Reason          | Highest accuracy + interpretability |

---

## 🔍 Feature Engineering

| Feature                | Importance |
|------------------------|------------|
| Humidity              | 0.5349 |
| Rainfall              | 0.2780 |
| Soil Moisture Ridge   | 0.1869 |
| Temperature           | 0.0000 |
| Soil Moisture Valley  | 0.0000 |

---

## 🧪 Sample Inference

### Input Data

| Feature | Value |
|--------|------|
| Soil Moisture Ridge | 73 |
| Soil Moisture Valley | 68 |
| Temperature | 39°C |
| Humidity | 41% |
| Rainfall | 1 mm |

### Output Prediction

| Result |
|--------|
| 🌱 Irrigation: NOT REQUIRED (0) |

---

## 🏗️ System Architecture

| Layer | Technology |
|------|------------|
| Frontend | HTML, Tailwind CSS, JavaScript |
| Backend | Flask (Python) |
| ML Engine | Scikit-learn |
| Model Storage | Pickle (.pkl) |
| API Layer | REST API (/api/sensor) |

---

## 🌐 API Design

| Endpoint | Method | Description |
|----------|--------|-------------|
| /api/sensor | POST | Accepts sensor data and returns prediction |

### Request Format
```json
{
  "temperature": 28.5,
  "humidity": 65,
  "rainfall": 0.5,
  "soil_moisture_valley": 40,
  "soil_moisture_ridge": 70
}
