from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import sqlite3
import joblib
import os
import secrets
from datetime import datetime
import requests
import random

app = Flask(__name__, static_folder='../frontend', static_url_path='')
CORS(app)

# Database Setup (SQLite for demonstration, matches MySQL schema)
DB_PATH = 'backend/database/water_management.db'

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    if not os.path.exists('backend/database'):
        os.makedirs('backend/database')
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Create tables based on schema.sql
    cursor.executescript('''
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT NOT NULL UNIQUE,
        password TEXT NOT NULL,
        domain TEXT NOT NULL
    );

    CREATE TABLE IF NOT EXISTS agriculture_predictions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        crop_type TEXT,
        soil_type TEXT,
        soil_moisture REAL,
        temperature REAL,
        rainfall REAL,
        field_area REAL,
        irrigation_method TEXT,
        water_requirement REAL,
        irrigation_timing TEXT,
        next_irrigation TEXT,
        rain_impact_alert TEXT,
        crop_water_stress TEXT,
        total_water_used REAL,
        water_saved REAL,
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE IF NOT EXISTS industry_predictions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        industrial_zone TEXT,
        production_units REAL,
        water_per_unit REAL,
        recycled_water REAL,
        industry_type TEXT,
        predicted_usage REAL,
        net_demand REAL,
        recycling_efficiency REAL,
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE IF NOT EXISTS industry_water_usage (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        industry_type TEXT,
        production_level REAL,
        total_water_intake REAL,
        cooling_water_usage REAL,
        predicted_demand REAL,
        efficiency_score REAL,
        water_per_unit REAL,
        excess_usage REAL,
        recommendation TEXT,
        future_demand REAL,
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE IF NOT EXISTS industry_wastewater (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        ph_level REAL,
        bod REAL,
        cod REAL,
        tss REAL,
        quality_status TEXT,
        pollution_risk TEXT,
        severity_level TEXT,
        compliance_status TEXT,
        treatment_cost REAL,
        discharge_safety TEXT,
        treatment_recommendation TEXT,
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE IF NOT EXISTS industry_water_recycling (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        recycled_water_volume REAL,
        treatment_plant_capacity REAL,
        recycling_efficiency REAL,
        reuse_potential REAL,
        water_savings REAL,
        performance_score REAL,
        utilization_rate REAL,
        sustainability_index TEXT,
        improvement_suggestion TEXT,
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE IF NOT EXISTS municipal_water_source (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        reservoir_level REAL,
        treatment_plant_output REAL,
        groundwater_contribution REAL,
        tanker_supply REAL,
        total_water_available REAL,
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE IF NOT EXISTS municipal_zone_allocation (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        zone_name TEXT,
        population INTEGER,
        per_capita_requirement REAL,
        allocated_water REAL,
        required_water REAL,
        allocation_status TEXT,
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE IF NOT EXISTS municipal_quality_monitoring (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        zone TEXT,
        ph_level REAL,
        turbidity REAL,
        chlorine_level REAL,
        quality_status TEXT,
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE IF NOT EXISTS municipal_water_shortage_prediction (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        reservoir_level REAL,
        total_water_available REAL,
        total_city_demand REAL,
        rainfall REAL,
        temperature REAL,
        population_growth_rate REAL,
        current_supply REAL,
        predicted_demand REAL,
        shortage_percentage REAL,
        shortage_duration REAL,
        gap_value REAL,
        risk_level TEXT,
        recommendation TEXT,
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
    );
    ''')
    
    # Add default admin users if not present
    cursor.execute("SELECT * FROM users WHERE username = ?", ('admin',))
    if not cursor.fetchone():
        cursor.execute("INSERT INTO users (username, password, domain) VALUES (?, ?, ?)", ('admin', 'admin123', 'agriculture'))
        cursor.execute("INSERT INTO users (username, password, domain) VALUES (?, ?, ?)", ('admin_industry', 'admin123', 'industry'))
        cursor.execute("INSERT INTO users (username, password, domain) VALUES (?, ?, ?)", ('admin_municipal', 'admin123', 'municipal'))
        cursor.execute("INSERT INTO users (username, password, domain) VALUES (?, ?, ?)", ('officer', 'officer123', 'agriculture'))
    
    conn.commit()
    conn.close()

init_db()

# Load ML Models
try:
    agri_model = joblib.load('backend/models/agriculture_model.pkl')
    industry_model = joblib.load('backend/models/industry_model.pkl')
    municipal_model = joblib.load('backend/models/municipal_model.pkl')
except Exception as e:
    print(f"Error loading models: {e}")
    agri_model = industry_model = municipal_model = None

# Authentication
@app.route('/api/login', methods=['POST'])
def login():
    data = request.json
    username = data.get('username')
    password = data.get('password')
    domain = data.get('domain')
    
    conn = get_db_connection()
    user = conn.execute("SELECT * FROM users WHERE username = ? AND password = ? AND domain = ?", 
                       (username, password, domain)).fetchone()
    conn.close()
    
    if user:
        token = secrets.token_hex(16)
        return jsonify({"success": True, "token": token, "message": "Login successful"})
    else:
        return jsonify({"success": False, "message": "Invalid credentials"}), 401

# Agriculture Prediction
@app.route('/api/agriculture/predict', methods=['POST'])
def agriculture_predict():
    try:
        data = request.json
        
        # Mappings
        crop_mapping = {'Rice': 0, 'Wheat': 1, 'Maize': 2, 'Cotton': 3, 'Sugarcane': 4}
        soil_mapping = {'Sandy': 0, 'Clay': 1, 'Loamy': 2}
        irrigation_mapping = {'Drip Irrigation': 0, 'Sprinkler Irrigation': 1, 'Flood Irrigation': 2}
        
        # Get inputs
        crop_type = data.get('crop_type')
        soil_type = data.get('soil_type')
        soil_moisture = float(data.get('soil_moisture', 0))
        temperature = float(data.get('temperature') or 25)  # default if not provided
        rainfall = float(data.get('rainfall') or 0)
        field_area = float(data.get('field_area', 1))
        irrigation_method = data.get('irrigation_method')
        
        # Fetch real-time data if location provided
        location = data.get('location', 'Vijayawada')  # default location
        if location:
            try:
                # OpenWeather API
                api_key = '6a0668083b7f17ea528723e3b471e739'
                weather_url = f'http://api.openweathermap.org/data/2.5/weather?q={location}&appid={api_key}&units=metric'
                weather_response = requests.get(weather_url)
                if weather_response.status_code == 200:
                    weather_data = weather_response.json()
                    temperature = weather_data['main']['temp']
                    # For rainfall, OpenWeather has rain data, but for simplicity, use current rain or forecast
                    # Assuming we have rainfall from input or set to 0
                    pass  # Keep input rainfall
            except:
                pass  # Use provided values
        
        # Encode categorical
        crop_val = crop_mapping.get(crop_type, 0)
        soil_val = soil_mapping.get(soil_type, 0)
        irr_val = irrigation_mapping.get(irrigation_method, 0)
        
        features = [[crop_val, soil_val, soil_moisture, temperature, rainfall, field_area, irr_val]]
        
        # Predict water requirement per acre
        if agri_model:
            water_req_per_acre = agri_model.predict(features)[0]
        else:
            water_req_per_acre = 1000  # fallback
        
        total_water_req = water_req_per_acre * field_area

        # Irrigation duration estimation
        flow_rate = 1000  # liters per hour pump capacity
        irrigation_duration = round(total_water_req / flow_rate, 2)

        # Recommended irrigation method
        if soil_type == "Sandy":
            recommended_method = "Drip Irrigation"
        elif soil_type == "Clay":
            recommended_method = "Flood Irrigation"
        else:
            recommended_method = "Sprinkler Irrigation"

        # Water saving recommendation
        if irrigation_method != "Drip Irrigation":
            water_saving_tip = "Switch to drip irrigation to save up to 30% water"
        else:
            water_saving_tip = "Current irrigation method is efficient"

        # Generate outputs
        irrigation_timing = "Today evening" if soil_moisture < 40 else "Tomorrow morning"
        next_irrigation = "After 2 days" if rainfall < 10 else "After 3 days"
        rain_impact = "Rain expected tomorrow. Irrigation postponed." if rainfall > 20 else "No rain impact."

        # Stress level based on moisture
        if soil_moisture < 30:
            stress = "High - Immediate irrigation recommended"
        elif soil_moisture < 50:
            stress = "Medium - Monitor closely"
        else:
            stress = "Low - Optimal conditions"

        # Water usage report (synthetic)
        total_used_week = random.uniform(5000, 15000)
        water_saved = total_water_req * 0.2

        # Save to database
        conn = get_db_connection()
        conn.execute('''
            INSERT INTO agriculture_predictions 
            (crop_type, soil_type, soil_moisture, temperature, rainfall, field_area, irrigation_method, 
             water_requirement, irrigation_timing, next_irrigation, rain_impact_alert, crop_water_stress, 
             total_water_used, water_saved)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            crop_type, soil_type, soil_moisture, temperature, rainfall, field_area, irrigation_method,
            total_water_req, irrigation_timing, next_irrigation, rain_impact, stress,
            total_used_week, water_saved
        ))
        conn.commit()
        conn.close()

        return jsonify({
            "water_requirement": round(total_water_req, 2),
            "irrigation_timing": irrigation_timing,
            "next_irrigation": next_irrigation,
            "rain_impact_alert": rain_impact,
            "crop_water_stress": stress,
            "total_water_used": round(total_used_week, 2),
            "water_saved": round(water_saved, 2),
            "irrigation_duration": irrigation_duration,
            "recommended_method": recommended_method,
            "water_saving_tip": water_saving_tip
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# Industry Prediction (Legacy)
@app.route('/api/industry/predict', methods=['POST'])
def industry_predict():
    data = request.json
    # industrial_zone (Zone A: 0, Zone B: 1, Zone C: 2)
    zone_mapping = {'Zone A': 0, 'Zone B': 1, 'Zone C': 2}
    zone_val = zone_mapping.get(data.get('industrial_zone'), 0)
    
    features = [[
        zone_val,
        float(data.get('production_units')),
        float(data.get('water_per_unit')),
        float(data.get('recycled_water'))
    ]]
    
    prediction = 2000
    net_demand = max(0, prediction - float(data.get('recycled_water')))
    efficiency = (float(data.get('recycled_water')) / prediction * 100) if prediction > 0 else 0
    
    # Save to database
    conn = get_db_connection()
    conn.execute('''
        INSERT INTO industry_predictions 
        (industrial_zone, production_units, water_per_unit, recycled_water, industry_type, predicted_usage, net_demand, recycling_efficiency)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', (data.get('industrial_zone'), data.get('production_units'), data.get('water_per_unit'), 
          data.get('recycled_water'), data.get('industry_type'), prediction, net_demand, efficiency))
    conn.commit()
    conn.close()
    
    return jsonify({
        "predicted_water_usage": round(prediction, 2),
        "net_demand": round(net_demand, 2),
        "recycling_efficiency": round(efficiency, 2)
    })

# Industry Water Usage
@app.route('/api/industry/water-usage', methods=['POST'])
def industry_water_usage():
    data = request.json
    try:
        industry_type = data.get('industry_type', 'Manufacturing')
        production_level = float(data.get('production_level', 1000))  # units/day
        total_water_intake = float(data.get('total_water_intake', 50))  # MLD
        cooling_water_usage = float(data.get('cooling_water_usage', 20))  # MLD
        
        # Calculate predicted demand (with 5% safety margin)
        predicted_demand = total_water_intake * 1.05
        
        # Calculate efficiency (lower is better, max should be 100)
        # Efficiency = (Useful water output / Total intake) * 100
        # Estimate useful output at 80% of intake
        efficiency_score = min(100, (0.8 * total_water_intake / total_water_intake) * 100)
        if cooling_water_usage < total_water_intake * 0.5:
            efficiency_score = min(100, efficiency_score + 10)
        
        # Water per unit production
        water_per_unit = (total_water_intake * 1000000) / production_level if production_level > 0 else 0
        
        # Excess water usage (%)
        # If cooling is more than 30% of intake, it's excess
        excess_percentage = max(0, ((cooling_water_usage - (total_water_intake * 0.3)) / total_water_intake) * 100)
        
        # Recommendation based on efficiency
        if efficiency_score >= 85:
            recommendation = "System is efficient. Continue optimizing cooling system."
        elif efficiency_score >= 70:
            recommendation = "Optimize cooling system and reduce leakage. Consider water recycling for non-critical uses."
        else:
            recommendation = "Urgent: Overhaul cooling system. Implement water recycling. Review production processes for water efficiency."
        
        # Future demand forecast (next day) - assume 3% increase due to temperature/production
        future_demand = round(predicted_demand * 1.03, 2)
        
        # Save to database
        conn = get_db_connection()
        conn.execute('''
            INSERT INTO industry_water_usage 
            (industry_type, production_level, total_water_intake, cooling_water_usage, predicted_demand, efficiency_score, water_per_unit, excess_usage, recommendation, future_demand)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (industry_type, production_level, total_water_intake, cooling_water_usage, predicted_demand, efficiency_score, water_per_unit, excess_percentage, recommendation, future_demand))
        conn.commit()
        conn.close()
        
        return jsonify({
            "predicted_demand": round(predicted_demand, 2),
            "efficiency_score": round(efficiency_score, 1),
            "water_per_unit": round(water_per_unit, 1),
            "excess_usage": round(excess_percentage, 1),
            "recommendation": recommendation,
            "future_demand": future_demand
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# Wastewater Monitoring
@app.route('/api/industry/wastewater-monitoring', methods=['POST'])
def wastewater_monitoring():
    data = request.json
    try:
        ph_level = float(data.get('ph_level', 7))
        bod = float(data.get('bod', 180))  # Biological Oxygen Demand
        cod = float(data.get('cod', 400))  # Chemical Oxygen Demand
        tss = float(data.get('tss', 150))  # Total Suspended Solids
        
        # Determine quality status and risk level
        # Safe limits: pH 6.5-8.5, BOD < 30, COD < 100, TSS < 50
        quality_safe = True
        risk_score = 0
        severity_issues = []
        
        # pH check
        if ph_level < 6.5 or ph_level > 8.5:
            quality_safe = False
            risk_score += 2
            severity_issues.append("pH out of safe range")
        
        # BOD check
        if bod > 300:
            quality_safe = False
            risk_score += 3
            severity_issues.append("Critical BOD level")
        elif bod > 100:
            risk_score += 2
            severity_issues.append("High BOD level")
        elif bod > 30:
            risk_score += 1
            severity_issues.append("Moderate BOD level")
        
        # COD check
        if cod > 600:
            quality_safe = False
            risk_score += 3
            severity_issues.append("Critical COD level")
        elif cod > 300:
            risk_score += 2
            severity_issues.append("High COD level")
        elif cod > 100:
            risk_score += 1
            severity_issues.append("Moderate COD level")
        
        # TSS check
        if tss > 300:
            quality_safe = False
            risk_score += 2
            severity_issues.append("Critical TSS level")
        elif tss > 100:
            risk_score += 1.5
            severity_issues.append("High TSS level")
        elif tss > 50:
            risk_score += 0.5
            severity_issues.append("Moderate TSS level")
        
        # Determine overall status
        quality_status = "Safe" if quality_safe else "Unsafe"
        
        # Determine pollution risk
        if risk_score >= 5:
            pollution_risk = "High"
        elif risk_score >= 2.5:
            pollution_risk = "Medium"
        else:
            pollution_risk = "Low"
        
        # Severity level
        if severity_issues:
            severity_level = " | ".join(severity_issues[:2])
        else:
            severity_level = "Normal"
        
        # Compliance status
        if quality_safe and risk_score < 1:
            compliance_status = "Fully Compliant"
        elif quality_safe or risk_score < 2.5:
            compliance_status = "Not Fully Compliant"
        else:
            compliance_status = "Non-Compliant"
        
        # Treatment cost estimation (₹ per day)
        # Base cost + variable based on contamination
        base_cost = 5000
        contamination_factor = (bod + cod + tss) / 730  # normalize
        treatment_cost = base_cost + (contamination_factor * 100)
        
        # Discharge safety
        discharge_safety = "Safe to discharge" if quality_safe else "Unsafe - Requires treatment"
        
        # Treatment recommendation
        if bod > 300 or cod > 600:
            treatment_recommendation = "Increase Filtration and Aeration - Critical contamination detected"
        elif bod > 100 or cod > 300:
            treatment_recommendation = "Increase Filtration and Aeration - High contamination levels"
        elif ph_level < 6.5 or ph_level > 8.5:
            treatment_recommendation = "Increase Chlorination and pH adjustment"
        elif tss > 100:
            treatment_recommendation = "Increase Filtration - High TSS levels"
        else:
            treatment_recommendation = "Standard treatment - Continue routine monitoring"
        
        # Save to database
        conn = get_db_connection()
        conn.execute('''
            INSERT INTO industry_wastewater 
            (ph_level, bod, cod, tss, quality_status, pollution_risk, severity_level, compliance_status, treatment_cost, discharge_safety, treatment_recommendation)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (ph_level, bod, cod, tss, quality_status, pollution_risk, severity_level, compliance_status, treatment_cost, discharge_safety, treatment_recommendation))
        conn.commit()
        conn.close()
        
        return jsonify({
            "quality_status": quality_status,
            "pollution_risk": pollution_risk,
            "severity_level": severity_level,
            "compliance_status": compliance_status,
            "treatment_cost": round(treatment_cost, 2),
            "discharge_safety": discharge_safety,
            "treatment_recommendation": treatment_recommendation
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# Water Recycling Optimization
@app.route('/api/industry/water-recycling', methods=['POST'])
def water_recycling_optimization():
    data = request.json
    try:
        recycled_water_volume = float(data.get('recycled_water_volume', 15))  # MLD
        treatment_plant_capacity = float(data.get('treatment_plant_capacity', 25))  # MLD
        recycling_efficiency = float(data.get('recycling_efficiency', 75))  # percentage
        
        # Ensure efficiency is valid
        recycling_efficiency = min(100, max(0, recycling_efficiency))
        
        # Calculate reuse potential
        # Based on treatment plant capacity and efficiency
        reuse_potential = min(recycled_water_volume, treatment_plant_capacity * (recycling_efficiency / 100))
        
        # Water savings percentage (assume 25% reduction from recycling)
        water_savings = (reuse_potential / recycled_water_volume * 100) if recycled_water_volume > 0 else 0
        
        # Performance score (0-100)
        # Based on efficiency and utilization
        utilization_rate = (recycled_water_volume / treatment_plant_capacity * 100) if treatment_plant_capacity > 0 else 0
        utilization_rate = min(100, utilization_rate)
        
        performance_score = (recycling_efficiency * 0.6) + (utilization_rate * 0.4)
        
        # Sustainability index
        if performance_score >= 80:
            sustainability_index = "Excellent"
        elif performance_score >= 70:
            sustainability_index = "Good"
        elif performance_score >= 60:
            sustainability_index = "Moderate"
        else:
            sustainability_index = "Poor"
        
        # Improvement suggestion
        if utilization_rate < 50:
            improvement_suggestion = "Increase water recycling capacity. Consider expanding treatment plant or reducing water intake."
        elif recycling_efficiency < 70:
            improvement_suggestion = "Improve treatment efficiency. Upgrade filtration system and increase aeration cycles."
        elif performance_score >= 85:
            improvement_suggestion = "System is performing optimally. Maintain current protocols and monitor for any anomalies."
        else:
            improvement_suggestion = "Optimize treatment cycles and consider advanced treatment technologies like membrane filtration."
        
        # Save to database
        conn = get_db_connection()
        conn.execute('''
            INSERT INTO industry_water_recycling 
            (recycled_water_volume, treatment_plant_capacity, recycling_efficiency, reuse_potential, water_savings, performance_score, utilization_rate, sustainability_index, improvement_suggestion)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (recycled_water_volume, treatment_plant_capacity, recycling_efficiency, reuse_potential, water_savings, performance_score, utilization_rate, sustainability_index, improvement_suggestion))
        conn.commit()
        conn.close()
        
        return jsonify({
            "recycling_efficiency": round(recycling_efficiency, 1),
            "reuse_potential": round(reuse_potential, 2),
            "water_savings": round(water_savings, 1),
            "performance_score": round(performance_score, 1),
            "utilization_rate": round(utilization_rate, 1),
            "sustainability_index": sustainability_index,
            "improvement_suggestion": improvement_suggestion
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# Municipal Endpoints
@app.route('/api/municipal/water-source', methods=['POST'])
def municipal_water_source():
    data = request.json
    try:
        # Get input values
        reservoir_level_pct = float(data.get('reservoir_level', 50))  # percentage
        river_flow_rate = float(data.get('river_flow_rate', 100))  # m³/hr
        groundwater_level = float(data.get('groundwater_level', 25))  # meters
        rainfall = float(data.get('rainfall', 0))  # mm
        storage_tank_level = float(data.get('storage_tank_level', 60))  # percentage
        
        # Calculate total water availability in MLD
        # Conversion: m³/hr = 0.024 MLD
        river_contribution = river_flow_rate * 0.024
        
        # Reservoir contribution (based on percentage)
        # Assume max capacity of 500 MLD at 100%
        reservoir_contribution = (reservoir_level_pct / 100) * 200
        
        # Groundwater contribution (meters to MLD conversion)
        # Assume 1 meter depth can supply 5 MLD
        groundwater_contribution = (groundwater_level / 100) * 50
        
        # Storage tank (percentage based on 50 MLD capacity)
        storage_contribution = (storage_tank_level / 100) * 50
        
        # Rainfall recharge effect (mm to MLD)
        # Assume 1mm rainfall adds 0.5 MLD
        rainfall_contribution = rainfall * 0.5
        
        total_availability = river_contribution + reservoir_contribution + groundwater_contribution + storage_contribution + rainfall_contribution
        
        # Determine water source status
        if total_availability >= 400:
            status = "Good"
            status_notes = "Abundant water availability. Continue monitoring."
        elif total_availability >= 250:
            status = "Moderate"
            status_notes = "Adequate water availability with caution on usage."
        else:
            status = "Low"
            status_notes = "Critical water shortage. Implement emergency measures."
        
        # Supply recommendation based on availability
        # Conservative: recommend 80% of available
        supply_recommendation = round(total_availability * 0.8, 2)
        
        conn = get_db_connection()
        conn.execute('''
            INSERT INTO municipal_water_source 
            (reservoir_level, treatment_plant_output, groundwater_contribution, tanker_supply, total_water_available)
            VALUES (?, ?, ?, ?, ?)
        ''', (reservoir_level_pct, river_flow_rate, groundwater_level, storage_tank_level, total_availability))
        conn.commit()
        conn.close()
        
        return jsonify({
            "total_water_availability": round(total_availability, 2),
            "water_source_status": status,
            "supply_recommendation": supply_recommendation,
            "supply_notes": status_notes
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/municipal/zone-allocation', methods=['POST'])
def municipal_zone_allocation():
    data = request.json
    try:
        zone_name = data.get('zone_name', 'Unknown')
        population = int(data.get('population', 0))
        daily_water_demand = float(data.get('daily_water_demand', 0))  # MLD
        current_supply = float(data.get('current_supply', 0))  # MLD
        temperature = float(data.get('temperature', 25))  # °C
        
        # Calculate predicted demand considering temperature
        # Higher temperature increases water demand
        # Assume 2% increase per degree above 25°C
        temp_factor = 1 + (max(0, temperature - 25) * 0.02)
        predicted_demand = daily_water_demand * temp_factor
        
        # Calculate shortage risk
        shortage = predicted_demand - current_supply
        shortage_percentage = (shortage / predicted_demand * 100) if predicted_demand > 0 else 0
        
        # Determine risk level
        if shortage_percentage >= 15:
            risk = "High"
        elif shortage_percentage >= 5:
            risk = "Medium"
        else:
            risk = "Low"
        
        # Recommended allocation (ensure we meet at least 90% of predicted demand)
        recommended = max(predicted_demand * 0.9, current_supply)
        
        conn = get_db_connection()
        conn.execute('''
            INSERT INTO municipal_zone_allocation 
            (zone_name, population, per_capita_requirement, allocated_water, required_water, allocation_status)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (zone_name, population, daily_water_demand, current_supply, predicted_demand, risk))
        conn.commit()
        conn.close()
        
        return jsonify({
            "predicted_demand": round(predicted_demand, 2),
            "recommended_allocation": round(recommended, 2),
            "shortage_risk": risk,
            "shortage_percentage": round(shortage_percentage, 2)
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/municipal/quality-monitoring', methods=['POST'])
def municipal_quality_monitoring():
    data = request.json
    try:
        ph_level = float(data.get('ph_level', 7))
        turbidity = float(data.get('turbidity', 0))
        dissolved_oxygen = float(data.get('dissolved_oxygen', 6.5))
        contamination_index = data.get('contamination_index', 'Low')
        treatment_status = data.get('treatment_plant_status', 'Active')
        
        # Assess water quality based on parameters
        quality_safe = True
        issues = []
        
        # pH check (safe: 6.5 - 8.5)
        if ph_level < 6.5 or ph_level > 8.5:
            quality_safe = False
            issues.append("pH level out of safe range")
        
        # Turbidity check (safe: < 5 NTU)
        if turbidity >= 5:
            quality_safe = False
            issues.append("Turbidity too high")
        
        # Dissolved oxygen check (safe: > 4 mg/L)
        if dissolved_oxygen < 4:
            quality_safe = False
            issues.append("Dissolved oxygen critically low")
        
        # Contamination check
        if contamination_index == "High":
            quality_safe = False
            issues.append("High contamination detected")
        elif contamination_index == "Medium":
            if quality_safe:
                quality_safe = True  # Other parameters ok
        
        # Treatment plant status
        if treatment_status == "Maintenance":
            quality_safe = False
            issues.append("Treatment plant under maintenance")
        
        # Determine overall status
        if quality_safe:
            status = "Safe"
        else:
            status = "Unsafe"
        
        # Calculate health risk level
        risk_score = 0
        if ph_level < 6.5 or ph_level > 8.5:
            risk_score += 2
        if turbidity >= 5:
            risk_score += 2
        if dissolved_oxygen < 4:
            risk_score += 3
        if contamination_index == "High":
            risk_score += 3
        elif contamination_index == "Medium":
            risk_score += 1
        if treatment_status == "Maintenance":
            risk_score += 2
        
        if risk_score >= 6:
            health_risk = "High"
        elif risk_score >= 3:
            health_risk = "Medium"
        else:
            health_risk = "Low"
        
        # Treatment recommendation based on findings
        if contamination_index == "High" or turbidity >= 5:
            recommendation = "Increase Filtration"
        elif ph_level < 6.5 or ph_level > 8.5:
            recommendation = "Increase Chlorination and pH adjustment"
        elif dissolved_oxygen < 4:
            recommendation = "Aeration treatment required"
        else:
            recommendation = "Normal Supply"
        
        # Save to database
        conn = get_db_connection()
        conn.execute('''
            INSERT INTO municipal_quality_monitoring 
            (zone, ph_level, turbidity, chlorine_level, quality_status)
            VALUES (?, ?, ?, ?, ?)
        ''', ('Quality Assessment', ph_level, turbidity, dissolved_oxygen, status))
        conn.commit()
        conn.close()
        
        return jsonify({
            "water_quality_status": status,
            "health_risk_level": health_risk,
            "treatment_recommendation": recommendation
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/municipal/water-shortage-prediction', methods=['POST'])
def municipal_water_shortage_prediction():
    data = request.json
    try:
        reservoir_level = float(data.get('reservoir_level', 50))  # percentage
        total_water_available = float(data.get('total_water_available', 500))  # MLD
        total_city_demand = float(data.get('total_city_demand', 450))  # MLD
        rainfall = float(data.get('rainfall', 0))  # mm
        temperature = float(data.get('temperature', 25))  # C
        population_growth_rate = float(data.get('population_growth_rate', 2))  # percentage
        current_supply = float(data.get('current_supply', 480))  # MLD
        
        # Calculate predicted demand considering growth and temperature effects
        # Higher temperature increases demand, rainfall can reduce it
        temp_factor = 1 + (max(0, temperature - 25) * 0.02)  # 2% increase per degree above 25C
        growth_factor = 1 + (population_growth_rate / 100)  # Growth multiplier
        rainfall_factor = 1 - (min(rainfall, 100) / 500)  # Rainfall can reduce demand
        
        predicted_demand = total_city_demand * temp_factor * growth_factor * rainfall_factor
        
        # Calculate gap between available and demand
        available_after_reservoir = total_water_available * (reservoir_level / 100)
        gap_value = current_supply - predicted_demand
        shortage_percentage = max(0, ((predicted_demand - current_supply) / predicted_demand * 100)) if predicted_demand > 0 else 0
        
        # Determine shortage duration (simple rule-based logic)
        if gap_value < 0:
            shortage_duration = round(abs(gap_value) / 10, 1)  # Estimate days based on gap
        else:
            shortage_duration = 0
        
        # Determine risk level
        if shortage_percentage > 20:
            risk_level = "High"
            recommendation = "Immediate action required: Reduce supply in low-priority zones, increase groundwater extraction, and implement strict water rationing. Consider emergency water imports or tanker supplies."
        elif shortage_percentage > 10:
            risk_level = "Medium"
            recommendation = "Implement moderate water conservation measures, boost groundwater extraction, and prepare emergency protocols. Monitor demand patterns closely and increase recycling programs."
        else:
            risk_level = "Low"
            recommendation = "Maintain current supply policies. Continue monitoring rainfall patterns and implement routine maintenance on water infrastructure. Encourage voluntary conservation."
        
        # Save to database
        conn = get_db_connection()
        conn.execute('''
            INSERT INTO municipal_water_shortage_prediction 
            (reservoir_level, total_water_available, total_city_demand, rainfall, temperature, 
             population_growth_rate, current_supply, predicted_demand, shortage_percentage, 
             shortage_duration, gap_value, risk_level, recommendation)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (reservoir_level, total_water_available, total_city_demand, rainfall, temperature,
              population_growth_rate, current_supply, predicted_demand, shortage_percentage,
              shortage_duration, gap_value, risk_level, recommendation))
        conn.commit()
        conn.close()
        
        return jsonify({
            "predicted_demand": round(predicted_demand, 2),
            "shortage_percentage": round(shortage_percentage, 2),
            "shortage_duration": round(shortage_duration, 1),
            "gap_value": round(gap_value, 2),
            "risk_level": risk_level,
            "recommendation": recommendation
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# Get History for Database View
@app.route('/api/history/<domain>', methods=['GET'])
def get_history(domain):
    conn = get_db_connection()
    if domain == 'agriculture':
        rows = conn.execute("SELECT * FROM agriculture_predictions ORDER BY timestamp DESC LIMIT 10").fetchall()
    elif domain == 'industry':
        rows = conn.execute("SELECT * FROM industry_predictions ORDER BY timestamp DESC LIMIT 10").fetchall()
    elif domain == 'industry_water_usage':
        rows = conn.execute("SELECT * FROM industry_water_usage ORDER BY timestamp DESC LIMIT 10").fetchall()
    elif domain == 'industry_wastewater':
        rows = conn.execute("SELECT * FROM industry_wastewater ORDER BY timestamp DESC LIMIT 10").fetchall()
    elif domain == 'industry_recycling':
        rows = conn.execute("SELECT * FROM industry_water_recycling ORDER BY timestamp DESC LIMIT 10").fetchall()
    elif domain == 'municipal_source':
        rows = conn.execute("SELECT * FROM municipal_water_source ORDER BY timestamp DESC LIMIT 10").fetchall()
    elif domain == 'municipal_allocation':
        rows = conn.execute("SELECT * FROM municipal_zone_allocation ORDER BY timestamp DESC LIMIT 10").fetchall()
    elif domain == 'municipal_quality':
        rows = conn.execute("SELECT * FROM municipal_quality_monitoring ORDER BY timestamp DESC LIMIT 10").fetchall()
    elif domain == 'municipal_water_shortage_prediction':
        rows = conn.execute("SELECT * FROM municipal_water_shortage_prediction ORDER BY timestamp DESC LIMIT 10").fetchall()
    else:
        return jsonify({"error": "Invalid domain"}), 400
    
    conn.close()
    return jsonify([dict(row) for row in rows])

# Serve static files (HTML, CSS, JS)
@app.route('/')
def index():
    return send_from_directory('../frontend', 'index.html')

@app.route('/<path:filename>')
def serve_static(filename):
    if filename.endswith('.html'):
        return send_from_directory('../frontend', filename)
    elif filename.endswith('.css'):
        return send_from_directory('../frontend/css', filename)
    elif filename.endswith('.js'):
        return send_from_directory('../frontend/js', filename)
    else:
        return "File not found", 404

if __name__ == '__main__':
    app.run(debug=True, port=5000)
