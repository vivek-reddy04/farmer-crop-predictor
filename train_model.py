import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
csv_path = os.path.join(BASE_DIR, "static", "mlproject.csv")
print("BASE_DIR:", BASE_DIR)
print("CSV PATH:", csv_path)
print("Exists:", os.path.exists(csv_path))


import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score
import joblib

print("Loading dataset...")
# Make sure this path is correct for your PC!
file_path = 'mlproject.csv'

try:
    df = pd.read_csv(csv_path)
    print("Dataset loaded successfully!")
except FileNotFoundError:
    print(f"CRITICAL ERROR: Could not find the file at {csv_path}")
    exit()

# 1. Map the text in the CSV to match the numbers sent by your HTML dropdowns
soil_map = {'Alluvial': 1, 'Black': 2, 'Red': 3, 'Laterite': 4, 'Clay': 5, 'Loamy': 6}
topo_map = {'Plain': 1, 'Plateau': 2, 'Hilly': 3}
crop_map = {'Pulse': 1, 'Cereal': 2, 'Oilseed': 3, 'dont_know': 4}

df['Input_Soil_Type'] = df['Input_Soil_Type'].map(soil_map)
df['Input_Topography'] = df['Input_Topography'].map(topo_map)
df['Input_Previous_Crop_Family'] = df['Input_Previous_Crop_Family'].map(crop_map)

# 2. Grab ONLY the 13 Input Columns (No data leakage!)
X = df[[
    'Input_Nitrogen', 'Input_Phosphorous', 'Input_Potassium', 'Input_Soil_Type', 
    'Input_Soil_pH', 'Input_Soil_Temp_C', 'Input_Humidity_Percent', 'Input_Rainfall_mm', 
    'Input_Topography', 'Input_Previous_Crop_Family', 'Input_Distance_to_Markets_km', 
    'Input_Water_Availability_1_5', 'Input_Cold_Storage_Facility'
]]

y = df['Output_Recommended_Crop']

# 3. Split and Train
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

print("\nTraining the RandomForest model...")
model = RandomForestClassifier(n_estimators=150, random_state=42)
model.fit(X_train, y_train)

# 4. Evaluate and Save
predictions = model.predict(X_test)
accuracy = accuracy_score(y_test, predictions)
print(f"\nModel Accuracy Score: {accuracy * 100:.2f}%")

joblib.dump(model, 'model.pkl')
print("Model saved successfully as 'model.pkl'!")