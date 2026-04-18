import os

import requests
import streamlit as st


DEFAULT_API_BASE_URL = os.getenv("API_BASE_URL", "http://127.0.0.1:8000")


def predict_insurance_cost(payload: dict, api_base_url: str) -> dict:
	response = requests.post(
		f"{api_base_url.rstrip('/')}/predict",
		json=payload,
		timeout=15,
	)
	response.raise_for_status()
	return response.json()


st.set_page_config(page_title="Insurance Cost Predictor", page_icon="💳", layout="centered")

st.title("Medical Insurance Cost Predictor")
st.caption("Enter the details below to estimate annual insurance charges.")

api_base_url = st.text_input("FastAPI Base URL", value=DEFAULT_API_BASE_URL)

with st.form("prediction_form"):
	age = st.number_input("Age", min_value=0, max_value=120, value=30, step=1)
	sex = st.selectbox("Sex", options=["female", "male"])
	bmi = st.number_input("BMI", min_value=0.1, max_value=100.0, value=25.0, step=0.1, format="%.1f")
	children = st.number_input("Children", min_value=0, max_value=20, value=0, step=1)
	smoker = st.selectbox("Smoker", options=["no", "yes"])
	region = st.selectbox(
		"Region",
		options=["northeast", "northwest", "southeast", "southwest"],
	)

	submitted = st.form_submit_button("Predict Insurance Cost")

if submitted:
	payload = {
		"age": int(age),
		"sex": sex,
		"bmi": float(bmi),
		"children": int(children),
		"smoker": smoker,
		"region": region,
	}

	try:
		with st.spinner("Getting prediction..."):
			result = predict_insurance_cost(payload, api_base_url)

		predicted = result.get("predicted_charges_usd")
		if predicted is None:
			st.error("API response did not include 'predicted_charges_usd'.")
		else:
			st.success("Prediction generated successfully")
			st.metric("Estimated Charges (USD)", f"${predicted:,.2f}")
	except requests.exceptions.RequestException as exc:
		st.error(
			"Could not reach the FastAPI backend. "
			"Ensure it is running and the URL is correct. "
			f"Details: {exc}"
		)
