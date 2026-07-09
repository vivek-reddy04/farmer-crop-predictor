import os
import pandas as pd
import numpy as np
import joblib
from flask import Flask, request, jsonify, render_template

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
csv_path = os.path.join(BASE_DIR, "static", "mlproject.csv")

print("CSV Path:", csv_path)
print("Exists:", os.path.exists(csv_path))

df = pd.read_csv(csv_path)

app = Flask(__name__)

# 1. Load the trained ML model
try:
    model = joblib.load('model.pkl')
except Exception as e:
    print(f"Error loading model: {e}. Please run train_model.py first.")

# 2. DYNAMIC CSV DATA LOADER
print("Generating Financial Profiles directly from mlproject.csv...")


# Base visual/agronomic traits (things not found in the CSV dataset)
base_profiles = {
    'Soybean': {'img': '/static/images/soyabeans.webp', 'pests': 'Girdle Beetle', 'diseases': 'Rust', 'machinery': 'Harvester', 'subsidy': 'Yes', 'msp': 4600},
    'Gram': {'img': '/static/images/Gram.avif', 'pests': 'Pod Borer', 'diseases': 'Wilt', 'machinery': 'Minimal', 'subsidy': 'Yes', 'msp': 5335},
    'Turmeric': {'img': '/static/images/turmeric.jpg', 'pests': 'Shoot Borer', 'diseases': 'Leaf Spot', 'machinery': 'Boilers', 'subsidy': 'Yes', 'msp': 'N/A'},
    'Cotton': {'img': '/static/images/cotton.jpg', 'pests': 'Bollworm', 'diseases': 'Leaf Curl', 'machinery': 'Sprayers', 'subsidy': 'Yes', 'msp': 6620},
    'Chillies': {'img': '/static/images/chillies.jpg', 'pests': 'Thrips, Mites', 'diseases': 'Leaf Curl Virus', 'machinery': 'Dryers', 'subsidy': 'No', 'msp': 'N/A'},
    'Sugarcane': {'img': '/static/images/sugarcane.jpg', 'pests': 'Root Borer', 'diseases': 'Red Rot', 'machinery': 'Heavy Tractors', 'subsidy': 'Yes', 'msp': 3150},
    'Rice': {'img': '/static/images/rice.jpg', 'pests': 'Stem Borer', 'diseases': 'Blast', 'machinery': 'Transplanter', 'subsidy': 'Yes', 'msp': 2183},
    'Maize': {'img': '/static/images/maize.jpg', 'pests': 'Fall Armyworm', 'diseases': 'Stalk Rot', 'machinery': 'Harvester', 'subsidy': 'Yes', 'msp': 2090},
    'Wheat': {'img': '/static/images/wheat.jpg', 'pests': 'Aphids, Termites', 'diseases': 'Rust, Smut', 'machinery': 'Tractor, Harvester', 'subsidy': 'Yes', 'msp': 2275},
    'Onion': {'img': '/static/images/onion.webp', 'pests': 'Thrips', 'diseases': 'Purple Blotch', 'machinery': 'Minimal', 'subsidy': 'No', 'msp': 'N/A'}
}

# Dynamically calculate the averages from the CSV for every crop
dynamic_financials = {}
for crop in df['Output_Recommended_Crop'].unique():
    clean_name = str(crop).strip().title()
    crop_data = df[df['Output_Recommended_Crop'] == crop]
    
    # Calculate CSV Averages for this specific crop
    avg_yield = round(crop_data['Output_Expected_Yield_Quintals_per_Acre'].mean(), 2)
    avg_duration = int(round(crop_data['Output_Expected_Crop_Life_Cycle_Days'].mean()))
    avg_price = int(round(crop_data['Output_Expected_Open_Market_Price'].mean()))
    avg_seed_cost = int(round(crop_data['Output_Estimated_Seed_Cost_per_Acre'].mean()))
    avg_demand = int(round(crop_data['Output_Market_Demand_Index_1_100'].mean()))
    avg_temp = round(crop_data['Input_Soil_Temp_C'].mean(), 1)
    weather_sense = crop_data['Output_Weather_Sensitivity'].mode()[0]
    
    # Build the profile by combining CSV Data + Base Image Data
    profile = {
        'expected_yield': f"{avg_yield} quintals/acre",
        'duration': f"{avg_duration} days",
        'market_price': avg_price,
        'seed_cost': avg_seed_cost,
        'demand': f"{avg_demand}/100",
        'temperature': f"~ {avg_temp} °C",
        'weather_sensitivity': weather_sense,
        'labour': 'Standard', 'soil_depletion': 'Moderate', 'fertilizers': 'Standard NPK', 'volatility': 'Varies'
    }
    
    # Inject images and pests from the base profile if it exists
    if clean_name in base_profiles:
        profile.update(base_profiles[clean_name])
    
    dynamic_financials[clean_name] = profile


@app.route('/')
def home():
    return render_template('index.html')

@app.route('/predict', methods=['POST'])
def predict():
    try:
        data = request.get_json()
        
        # We only pass the 13 features that actually exist in the CSV to the ML Model
        # (We safely ignore the 'pest_disease_risk' and 'crop_duration_days' from the UI)
        features = [
            float(data['nitrogen']), 
            float(data['phosphorus']), 
            float(data['potassium']),
            int(data['soil_type']),    
            float(data['ph_level']), 
            float(data['temperature']), 
            float(data['humidity']),
            float(data['rainfall']), 
            int(data['topography']),
            int(data['crop_rotation_history']), 
            float(data['distance_to_market']), 
            int(data['water_necessity']), 
            int(data['cold_storage_available'])
        ]
        
        # Get top 5 crop probabilities
        probabilities = model.predict_proba([np.array(features)])[0]
        top_indices = probabilities.argsort()[-5:][::-1]
        classes = model.classes_
        
        results = []
        for idx in top_indices:
            raw_crop_name = classes[idx]
            clean_name = str(raw_crop_name).strip().title()
            
            # Fetch the dynamically generated CSV data for this crop!
            info = dynamic_financials.get(clean_name, dynamic_financials['Wheat']) 
            
            results.append({
                'name': clean_name,
                'image': info.get('img', '/static/images/wheat.jpg'),
                'financials': info
            })
            
        return jsonify({'status': 'success', 'predictions': results})
        
    except Exception as e:
        return jsonify({'error': str(e), 'status': 'error'})

if __name__ == "__main__":
    app.run(debug=True)