import pandas as pd
import pickle
import os

from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import LabelEncoder

# Load dataset
df = pd.read_csv("dataset/50_Startups.csv")

# Encode State column
label_encoder = LabelEncoder()
df['State'] = label_encoder.fit_transform(df['State'])

# Features & target
X = df[['R&D Spend', 'Administration', 'Marketing Spend', 'State']]
y = df['Profit']

# Ensure models folder exists
os.makedirs("models", exist_ok=True)

# ---------- Linear Regression ----------
lr_model = LinearRegression()
lr_model.fit(X, y)

with open("models/linear_regression_model.pkl", "wb") as f:
    pickle.dump(lr_model, f)

print("✅ Linear Regression model saved")

# ---------- Random Forest ----------
rf_model = RandomForestRegressor(
    n_estimators=100,
    random_state=42
)
rf_model.fit(X, y)

with open("models/random_forest_model.pkl", "wb") as f:
    pickle.dump(rf_model, f)

print("✅ Random Forest model saved")
