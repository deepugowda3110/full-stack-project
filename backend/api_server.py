"""
FastAPI server for Student Performance Prediction
Serves the trained ML model via REST API
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List
from database import predictions_collection

import pickle
import json
import numpy as np
import uvicorn

# -----------------------------
# Initialize FastAPI App
# -----------------------------
app = FastAPI(
    title="EduPredict API",
    description="Student Performance Prediction API using Machine Learning",
    version="1.0.0"
)

# -----------------------------
# CORS Middleware
# -----------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# -----------------------------
# Load Model Files
# -----------------------------
def load_artifacts():
    try:
        with open("model.pkl", "rb") as f:
            model = pickle.load(f)

        with open("scaler.pkl", "rb") as f:
            scaler = pickle.load(f)

        with open("feature_columns.pkl", "rb") as f:
            feature_columns = pickle.load(f)

        with open("model_info.json", "r") as f:
            model_info = json.load(f)

        return model, scaler, feature_columns, model_info

    except Exception as e:
        print("Error loading model files:", e)
        return None, None, None, None


model, scaler, feature_columns, model_info = load_artifacts()

# -----------------------------
# Request / Response Models
# -----------------------------
class StudentData(BaseModel):
    attendance: float = Field(..., ge=0, le=100)
    assignment_score: float = Field(..., ge=0, le=100)
    quiz_score: float = Field(..., ge=0, le=100)
    midterm_score: float = Field(..., ge=0, le=100)
    previous_result: float = Field(..., ge=0, le=100)
    study_hours_per_day: float = Field(..., ge=0, le=24)
    extracurricular_activities: int = Field(..., ge=0, le=10)


class PredictionResponse(BaseModel):
    predicted_score: float
    grade: str
    risk_level: str
    confidence_score: float
    recommendations: List[str]
    strengths: List[str]
    areas_of_improvement: List[str]
    model_used: str


class BulkStudentData(BaseModel):
    students: List[StudentData]

# -----------------------------
# Helper Functions
# -----------------------------
def calculate_grade(score):
    if score >= 90:
        return "A+"
    elif score >= 80:
        return "A"
    elif score >= 70:
        return "B"
    elif score >= 60:
        return "C"
    elif score >= 50:
        return "D"
    return "F"


def calculate_risk(score):
    if score >= 70:
        return "Low"
    elif score >= 50:
        return "Medium"
    return "High"


def recommendations(data):
    rec = []

    if data.attendance < 75:
        rec.append("Improve attendance to above 85%.")

    if data.assignment_score < 70:
        rec.append("Focus more on assignments.")

    if data.quiz_score < 70:
        rec.append("Practice quiz topics regularly.")

    if data.study_hours_per_day < 3:
        rec.append("Increase study time to 4-5 hours.")

    if not rec:
        rec.append("Maintain your current performance.")

    return rec


def strengths(data):
    arr = []

    if data.attendance >= 85:
        arr.append("Excellent attendance")

    if data.assignment_score >= 80:
        arr.append("Strong assignments")

    if data.quiz_score >= 80:
        arr.append("Good quiz performance")

    if not arr:
        arr.append("Consistent learner")

    return arr


def improvements(data):
    arr = []

    if data.attendance < 75:
        arr.append("Attendance")

    if data.assignment_score < 70:
        arr.append("Assignments")

    if data.quiz_score < 70:
        arr.append("Quiz preparation")

    if not arr:
        arr.append("Keep improving")

    return arr

# -----------------------------
# Routes
# -----------------------------
@app.post("/api/predict", response_model=PredictionResponse)
def predict(student_data: StudentData):
    try:
        input_data = np.array([[
            student_data.attendance,
            student_data.assignment_score,
            student_data.quiz_score,
            student_data.midterm_score,
            student_data.previous_result,
            student_data.study_hours_per_day,
            student_data.extracurricular_activities
        ]])

        input_scaled = scaler.transform(input_data)

        predicted_score = float(model.predict(input_scaled)[0])

        grade = calculate_grade(predicted_score)
        risk_level = calculate_risk(predicted_score)

        print("Saving data to MongoDB...")

        predictions_collection.insert_one({
            "attendance": student_data.attendance,
            "assignment_score": student_data.assignment_score,
            "quiz_score": student_data.quiz_score,
            "midterm_score": student_data.midterm_score,
            "previous_result": student_data.previous_result,
            "study_hours_per_day": student_data.study_hours_per_day,
            "extracurricular_activities": student_data.extracurricular_activities,
            "predicted_score": predicted_score,
            "grade": grade,
            "risk_level": risk_level
        })

        print("Saved successfully")

        return PredictionResponse(
            predicted_score=round(predicted_score, 2),
            grade=grade,
            risk_level=risk_level,
            confidence_score=90.0,
            recommendations=[],
            strengths=[],
            areas_of_improvement=[],
            model_used="Linear Regression"
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))