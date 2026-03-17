CREATE DATABASE IF NOT EXISTS water_management_system;
USE water_management_system;

CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL,
    domain VARCHAR(50) NOT NULL
);

CREATE TABLE IF NOT EXISTS agriculture_predictions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    crop_type VARCHAR(50),
    crop_area FLOAT,
    rainfall FLOAT,
    temperature FLOAT,
    soil_moisture FLOAT,
    available_water FLOAT,
    predicted_requirement FLOAT,
    scarcity_percentage FLOAT,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS industry_predictions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    industrial_zone VARCHAR(50),
    production_units FLOAT,
    water_per_unit FLOAT,
    recycled_water FLOAT,
    industry_type VARCHAR(50),
    predicted_usage FLOAT,
    net_demand FLOAT,
    recycling_efficiency FLOAT,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS municipal_water_source (
    id INT AUTO_INCREMENT PRIMARY KEY,
    reservoir_level FLOAT,
    treatment_plant_output FLOAT,
    groundwater_contribution FLOAT,
    tanker_supply FLOAT,
    total_water_available FLOAT,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS municipal_zone_allocation (
    id INT AUTO_INCREMENT PRIMARY KEY,
    zone_name VARCHAR(50),
    population INT,
    per_capita_requirement FLOAT,
    allocated_water FLOAT,
    required_water FLOAT,
    allocation_status VARCHAR(50),
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS municipal_quality_monitoring (
    id INT AUTO_INCREMENT PRIMARY KEY,
    zone VARCHAR(50),
    ph_level FLOAT,
    turbidity FLOAT,
    chlorine_level FLOAT,
    quality_status VARCHAR(50),
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Default admin user
INSERT INTO users (username, password, domain) VALUES ('admin', 'admin123', 'agriculture');
INSERT INTO users (username, password, domain) VALUES ('admin_industry', 'admin123', 'industry');
INSERT INTO users (username, password, domain) VALUES ('admin_municipal', 'admin123', 'municipal');
