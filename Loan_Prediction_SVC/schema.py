"""The model's input fields, shared by training and the web app.

Gender is deliberately not used: a lending decision should not depend on it.
"""

# Two-value fields are listed with the value that counts as 1 last.
CATEGORICAL = {
    "Married": ["No", "Yes"],
    "Education": ["Not Graduate", "Graduate"],
    "Self_Employed": ["No", "Yes"],
    "Property_Area": ["Rural", "Semiurban", "Urban"],
}

# column: (minimum, maximum) accepted by the app
NUMERIC = {
    "Dependents": (0, 3),  # 3 means "3 or more"
    "ApplicantIncome": (1, 1_000_000),
    "CoapplicantIncome": (0, 1_000_000),
    "LoanAmount": (1, 10_000),  # thousands
    "Loan_Amount_Term": (12, 480),  # months
    "Credit_History": (0, 1),
}

FEATURES = list(CATEGORICAL) + list(NUMERIC)

LABELS = {
    "Married": "Married",
    "Education": "Graduate",
    "Self_Employed": "Self-employed",
    "Property_Area": "Property area",
    "Dependents": "Dependents",
    "ApplicantIncome": "Applicant income",
    "CoapplicantIncome": "Co-applicant income",
    "LoanAmount": "Loan amount",
    "Loan_Amount_Term": "Loan term",
    "Credit_History": "Credit history",
}
