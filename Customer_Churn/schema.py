"""The model's input fields, shared by training and the web app."""

YES_NO = ["No", "Yes"]
INTERNET_ADD_ON = ["No", "Yes", "No internet service"]

CATEGORICAL = {
    "gender": ["Female", "Male"],
    "SeniorCitizen": [0, 1],
    "Partner": YES_NO,
    "Dependents": YES_NO,
    "PhoneService": YES_NO,
    "MultipleLines": ["No", "Yes", "No phone service"],
    "InternetService": ["DSL", "Fiber optic", "No"],
    "OnlineSecurity": INTERNET_ADD_ON,
    "OnlineBackup": INTERNET_ADD_ON,
    "DeviceProtection": INTERNET_ADD_ON,
    "TechSupport": INTERNET_ADD_ON,
    "StreamingTV": INTERNET_ADD_ON,
    "StreamingMovies": INTERNET_ADD_ON,
    "Contract": ["Month-to-month", "One year", "Two year"],
    "PaperlessBilling": YES_NO,
    "PaymentMethod": [
        "Electronic check",
        "Mailed check",
        "Bank transfer (automatic)",
        "Credit card (automatic)",
    ],
}

INTERNET_ADD_ONS = [name for name, values in CATEGORICAL.items() if values is INTERNET_ADD_ON]

# field: (minimum, maximum) accepted by the app
NUMERIC = {
    "tenure": (0, 72),
    "MonthlyCharges": (0, 1000),
    "TotalCharges": (0, 100000),
}

FEATURES = list(CATEGORICAL) + list(NUMERIC)
