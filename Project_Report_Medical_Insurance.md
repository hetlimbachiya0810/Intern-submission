# Project Report: Medical Insurance Cost Prediction

## 1. Project Overview
This project focuses on predicting medical insurance costs based on various factors such as age, BMI, smoker status, and region. It was developed during an internship at TechnoHacks Solutions and encompasses the complete machine learning lifecycle, from data analysis and model training to API deployment and user interface creation.

## 2. Dataset Description
The dataset (insurance.csv) consists of 1338 records with 7 columns:
- **age**: Age of primary beneficiary
- **sex**: Insurance contractor gender (female, male)
- **bmi**: Body Mass Index (kg / m^2)
- **children**: Number of children covered by health insurance / Number of dependents
- **smoker**: Smoking status (yes, no)
- **region**: The beneficiary's residential area in the US (northeast, northwest, southeast, southwest)
- **charges**: Individual medical costs billed by health insurance (Target Variable)

### Exploratory Data Analysis (EDA)
- **Age Distribution**: A uniform distribution with a spike in the young adult category (~18-20 years).
- **BMI Analysis**: The average BMI is ~30.6, indicating that the typical person in the dataset is borderline obese.
- **Smoker Impact**: Smoking is the most significant factor impacting insurance costs.
- **Target Variable (Charges)**: Initially, the 'charges' variable showed a skewness of **1.52**, which was addressed using a **log transformation** to normalize the distribution for better model performance.

> [SPACE FOR SCREENSHOT: Distribution of Charges vs. Log-transformed Charges]
> [SPACE FOR SCREENSHOT: Correlation Matrix of Numerical Features]
> [SPACE FOR SCREENSHOT: Boxplot of BMI with Outliers]

## 3. Data Preprocessing
To prepare the data for the machine learning models, several preprocessing steps were performed:
- **Encoding**:
    - `sex` and `smoker` were encoded using `LabelEncoder`.
    - `region` was transformed using **one-hot encoding** (`get_dummies`).
- **Splitting**: The dataset was split into 80% training and 20% testing sets.
- **Scaling**: All features were scaled using `StandardScaler` to ensure that no single feature dominates the model due to its scale.

## 4. Model Training and Selection
Three regression models were evaluated based on their Mean Cross-Validation R2 scores:
1. **Linear Regression**: Mean R2 ~0.7638
2. **Decision Tree Regressor**: Mean R2 ~0.6659
3. **Random Forest Regressor**: Mean R2 ~0.7940

### Hyperparameter Tuning (GridSearchCV)
The **Random Forest Regressor** was selected as the best-performing model. Its hyperparameters were further optimized using `GridSearchCV` with the following optimal results:
- `n_estimators`: 200
- `max_depth`: 10
- `min_samples_leaf`: 4
- `min_samples_split`: 10

**Final Performance**: The optimized model achieved a **Final Unbiased Test R2 Score of 0.8507**.

> [SPACE FOR SCREENSHOT: GridSearchCV Parameters and Results]

## 5. Model Deployment Architecture
The final model and scaler were serialized into a single `insurance_model.pkl` file using the `pickle` library.

### Backend: FastAPI
The backend is built with **FastAPI**, providing a robust REST API for predictions.
- **Data Validation**: Uses Pydantic (`InsuranceInput`) to enforce type checking and value ranges (e.g., age 0-120).
- **Endpoint (/predict)**: Preprocesses incoming user data (encoding/scaling), reverse-transforms the log prediction back to USD, and returns the result.

### Frontend: Streamlit GUI
A user-friendly web interface built with **Streamlit** allows users to:
- Input personal details (age, sex, BMI, etc.).
- Connect to the FastAPI backend dynamically.
- View estimated insurance charges instantly.

> [SPACE FOR SCREENSHOT: Streamlit GUI Interface with Prediction Result]

## 6. Containerization (Docker)
The entire ecosystem is containerized using **Docker** for consistent deployment.
- **Dockerfile**: A multi-stage-ready build that installs dependencies and copies the model artifacts.
- **Docker Compose**: Orchestrates two services:
    1. `api`: Running the FastAPI server on port 8000.
    2. `ui`: Running the Streamlit dashboard on port 8501, depending on the `api` service being healthy.

## 7. Conclusion
The project successfully demonstrates the integration of advanced machine learning techniques with modern software development practices. By addressing data skewness and optimizing the Random Forest model, high predictive accuracy was achieved. The use of FastAPI and Docker ensures that the system is scalable and ready for production environments.
