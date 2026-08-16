# 🌱 Smart Irrigation AI System

## 🚀 Executive Summary

An intelligent AI-powered irrigation management system designed to make **data-driven irrigation decisions** using soil and environmental conditions. The system analyzes real-time sensor inputs such as soil moisture, temperature, humidity, and rainfall to determine whether irrigation should be **ON or OFF**.

The system combines **Machine Learning, Flask REST APIs, real-time sensor integration, and a web-based dashboard** to provide an automated and scalable smart agriculture solution.

---

## 🎯 Problem Statement

Conventional irrigation practices often depend on fixed schedules or manual decisions. This can result in inefficient water usage and inconsistent crop conditions.

| Issue | Impact |
|------|--------|
| Over-irrigation | Excessive water consumption |
| Under-irrigation | Crop stress and reduced productivity |
| Manual irrigation | Increased labor requirements |
| Fixed irrigation schedules | Cannot adapt to changing weather |
| Lack of soil monitoring | Poor understanding of actual water requirements |
| No intelligent prediction | Irrigation decisions are less accurate |
| Uneven field conditions | Different areas may require different amounts of water |

---

## 💡 Proposed Solution

The proposed system uses an **AI-based irrigation prediction engine** to analyze multiple sensor parameters and determine the irrigation requirement.

The system:

- Collects soil moisture from different field locations
- Monitors temperature and atmospheric humidity
- Detects rainfall conditions
- Calculates additional soil-moisture features
- Sends sensor data to a Flask REST API
- Processes the data through a trained ML pipeline
- Predicts whether water is required
- Provides an irrigation ON/OFF decision
- Displays results through a web dashboard
- Can be connected to a relay and water pump for automation

---

## 🧠 Machine Learning Pipeline

### 📊 Models Evaluated

| Model | Accuracy | Weighted F1 Score | Status |
|------|----------|-------------------|--------|
| Logistic Regression | 97.20% | 97.20% | 🏆 Best |
| SVM | 97.10% | 97.10% | Strong |
| Gradient Boosting | 97.05% | 97.05% | Strong |
| Random Forest | 96.90% | 96.90% | Strong |
| Gaussian NB | 96.75% | 96.75% | Good |
| Extra Trees | 96.75% | 96.75% | Good |
| KNN | 96.70% | 96.70% | Good |
| Decision Tree | 95.70% | 95.70% | Baseline |

---

## 🏆 Final Model Selection

| Parameter | Value |
|----------|-------|
| Selected Model | Logistic Regression |
| Accuracy | 97.20% |
| Weighted Precision | 97.20% |
| Weighted Recall | 97.20% |
| Weighted F1 Score | 97.20% |
| Water Precision | 97.29% |
| Water Recall | 97.10% |
| Water F1 Score | 97.20% |
| Model File | `best_irrigation_model.pkl` |
| Prediction Type | Binary Classification |
| Class 0 | Irrigation NOT Required |
| Class 1 | Irrigation Required |

---

## 🔍 Input Features

| Feature | Description |
|--------|-------------|
| Soil Moisture Ridge | Moisture percentage measured in ridge area |
| Soil Moisture Valley | Moisture percentage measured in valley area |
| Temperature | Current environmental temperature |
| Humidity | Relative atmospheric humidity |
| Rainfall | Current/recent rainfall measurement |
| Moisture Difference | Difference between valley and ridge moisture |
| Average Soil Moisture | Average moisture across measured locations |

---

## ⚙️ Feature Engineering

### Moisture Difference

```python
moisture_diff = soil_moisture_valley - soil_moisture_ridge
