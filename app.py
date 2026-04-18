from pathlib import Path
from datetime import datetime, timezone
import os
import pickle

import numpy as np
import pandas as pd
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from schema.user_input import InsuranceInput


BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / "model" / "insurance_model.pkl"
MODEL_VERSION = os.getenv("MODEL_VERSION", "1.0.0")

FEATURE_COLUMNS = [
	"age",
	"sex",
	"bmi",
	"children",
	"smoker",
	"region_northwest",
	"region_southeast",
	"region_southwest",
]


class PredictionResponse(BaseModel):
	status: str
	predicted_charges_usd: float


class ModelMetadataResponse(BaseModel):
	model_version: str
	feature_list: list[str]
	training_timestamp: str


def load_artifacts(model_path: Path):
	if not model_path.exists():
		raise FileNotFoundError(f"Model artifact not found: {model_path}")

	with model_path.open("rb") as file:
		model_data = pickle.load(file)

	if "model" not in model_data or "scaler" not in model_data:
		raise KeyError("Model artifact must contain 'model' and 'scaler' keys")

	return model_data["model"], model_data["scaler"]


model, scaler = load_artifacts(MODEL_PATH)


def get_training_timestamp(model_path: Path) -> str:
	modified_ts = model_path.stat().st_mtime
	return datetime.fromtimestamp(modified_ts, tz=timezone.utc).isoformat()

app = FastAPI(title="Medical Insurance Cost Predictor", version="1.0.0")

app.add_middleware(
	CORSMiddleware,
	allow_origins=["*"],
	allow_credentials=True,
	allow_methods=["*"],
	allow_headers=["*"],
)


def preprocess_input(data: InsuranceInput) -> pd.DataFrame:
	input_dict = {
		"age": data.age,
		"sex": 1 if data.sex == "male" else 0,
		"bmi": data.bmi,
		"children": data.children,
		"smoker": 1 if data.smoker == "yes" else 0,
		"region_northwest": 1 if data.region == "northwest" else 0,
		"region_southeast": 1 if data.region == "southeast" else 0,
		"region_southwest": 1 if data.region == "southwest" else 0,
	}

	return pd.DataFrame([input_dict], columns=FEATURE_COLUMNS)


@app.get("/health")
def health_check() -> dict:
	return {
		"status": "ok",
		"model_loaded": True,
		"model_path": str(MODEL_PATH),
	}


@app.get("/metadata", response_model=ModelMetadataResponse)
def model_metadata() -> ModelMetadataResponse:
	return ModelMetadataResponse(
		model_version=MODEL_VERSION,
		feature_list=FEATURE_COLUMNS,
		training_timestamp=get_training_timestamp(MODEL_PATH),
	)


@app.post("/predict", response_model=PredictionResponse)
def predict_charges(data: InsuranceInput) -> PredictionResponse:
	try:
		input_df = preprocess_input(data)
		scaled_input = scaler.transform(input_df)
		log_prediction = model.predict(scaled_input)
		actual_prediction = float(np.exp(log_prediction)[0])

		return PredictionResponse(
			status="success",
			predicted_charges_usd=round(actual_prediction, 2),
		)
	except Exception as exc:
		raise HTTPException(
			status_code=500,
			detail=f"Prediction failed: {exc}",
		) from exc
