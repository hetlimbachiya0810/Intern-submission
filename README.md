# Medical Insurance Cost Predictor

This project predicts medical insurance charges using a trained Random Forest model served through FastAPI, with a Streamlit user interface.

## 1. Project Overview

### What this project does
- Accepts user inputs: age, sex, bmi, children, smoker, region.
- Applies the same preprocessing used in training:
  - sex: female=0, male=1
  - smoker: no=0, yes=1
  - region one-hot encoding with northeast as baseline
  - feature scaling using saved StandardScaler
- Uses saved RandomForestRegressor to predict log(charges).
- Converts prediction back to dollar space using exponential transform.

### Main files
- app.py: FastAPI backend with:
  - GET /health
  - GET /metadata
  - POST /predict
- GUI.py: Streamlit frontend calling FastAPI.
- schema/user_input.py: request schema validation.
- model/insurance_model.pkl: trained model + scaler artifact.
- Dockerfile: container build instructions.
- docker-compose.yml: runs API and UI together.

## 2. API Endpoints

### GET /health
Purpose: confirm backend status and model load.

### GET /metadata
Purpose: return model metadata.
Response includes:
- model_version
- feature_list
- training_timestamp

### POST /predict
Purpose: predict insurance charge in USD.
Input JSON:
- age: integer
- sex: female or male
- bmi: float
- children: integer
- smoker: yes or no
- region: northeast, northwest, southeast, southwest

Output JSON:
- status
- predicted_charges_usd

## 3. Run Locally Without Docker

## Prerequisites
- Python 3.13+
- pip

## Step 1: Create and activate virtual environment
Windows (PowerShell):

python -m venv .venv
.\.venv\Scripts\Activate.ps1

Windows (Git Bash):

python -m venv .venv
source .venv/Scripts/activate

## Step 2: Install dependencies

pip install -r requirements.txt

## Step 3: Start FastAPI backend

uvicorn app:app --reload

Backend URLs:
- API base: http://127.0.0.1:8000
- Swagger docs: http://127.0.0.1:8000/docs

## Step 4: Start Streamlit UI (new terminal)

streamlit run GUI.py

UI URL:
- http://127.0.0.1:8501

## Step 5: Use the app
- Open Streamlit page.
- Keep FastAPI Base URL as http://127.0.0.1:8000.
- Enter inputs and submit.

## 4. Run With Docker Compose

## Prerequisites
- Docker Desktop installed and running.
- docker compose command available.

## Step 1: Build and start containers

docker compose up --build

Services:
- API: http://localhost:8000
- API docs: http://localhost:8000/docs
- UI: http://localhost:8501

## Step 2: Stop containers

docker compose down

## 5. Verify API Quickly

PowerShell example:

Invoke-RestMethod -Method Get -Uri http://localhost:8000/health

Invoke-RestMethod -Method Get -Uri http://localhost:8000/metadata

Invoke-RestMethod -Method Post -Uri http://localhost:8000/predict -ContentType "application/json" -Body '{"age":30,"sex":"male","bmi":27.5,"children":1,"smoker":"no","region":"northwest"}'

## 6. Publish Image to Docker Hub

Below steps publish one image for the API service. You can publish UI separately if needed.

## Step 1: Create Docker Hub repository
- Log in at https://hub.docker.com
- Create a new repository, for example: insurance-api

## Step 2: Login from terminal

docker login

Enter Docker Hub username and password/token.

## Step 3: Build API image locally

docker build -t insurance-api:latest .

## Step 4: Tag image with Docker Hub namespace
Replace YOUR_DOCKERHUB_USERNAME with your account name:

docker tag insurance-api:latest YOUR_DOCKERHUB_USERNAME/insurance-api:latest

docker tag insurance-api:latest YOUR_DOCKERHUB_USERNAME/insurance-api:v1

## Step 5: Push image

docker push YOUR_DOCKERHUB_USERNAME/insurance-api:latest

docker push YOUR_DOCKERHUB_USERNAME/insurance-api:v1

## Step 6: Pull and run anywhere

docker pull YOUR_DOCKERHUB_USERNAME/insurance-api:latest

docker run -p 8000:8000 YOUR_DOCKERHUB_USERNAME/insurance-api:latest uvicorn app:app --host 0.0.0.0 --port 8000

## Optional: Publish a full compose-ready setup
- Keep repository on GitHub with Dockerfile + docker-compose.yml.
- Users can clone and run docker compose up --build.

## 7. Environment Variables

- MODEL_VERSION: used by GET /metadata.
  - default: 1.0.0
- API_BASE_URL: used by Streamlit UI to call backend.
  - local default: http://127.0.0.1:8000
  - docker compose uses: http://api:8000

## 8. Troubleshooting

### Virtual environment activation fails in Git Bash
Use this command:

source .venv/Scripts/activate

If policy blocks activation in PowerShell, run:

Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

### Model load warnings about sklearn version
You may see warning that pickle was created with a different sklearn version.
Options:
- retrain and re-export model using current sklearn
- pin sklearn to the model training version

### Streamlit cannot reach API
Check:
- FastAPI is running.
- Correct API_BASE_URL in UI.
- In Docker, UI must use http://api:8000 (already set in compose).

## 9. Suggested Release Process

1. Update code and test endpoints.
2. Bump MODEL_VERSION.
3. Build image and test locally.
4. Tag image with semantic version.
5. Push to Docker Hub.
6. Update this README with latest version/tag.
