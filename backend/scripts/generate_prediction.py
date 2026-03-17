import pandas as pd
import numpy as np
import random

# Number of rows
rows = 5000

# Possible values
locations = ["Vijayawada","Hyderabad","Delhi","Chennai","Bangalore","Mumbai","Pune"]
crops = ["Rice","Wheat","Maize","Cotton","Sugarcane"]
soils = ["Sandy","Clay","Loamy"]
irrigations = ["Drip Irrigation","Sprinkler Irrigation","Flood Irrigation"]

data = []

for i in range(rows):

    location = random.choice(locations)
    crop = random.choice(crops)
    soil = random.choice(soils)

    soil_moisture = random.randint(10,80)
    temperature = round(random.uniform(20,40),2)
    rainfall = round(random.uniform(0,30),2)
    humidity = random.randint(40,90)
    wind_speed = round(random.uniform(2,15),2)
    field_area = random.randint(1,10)
    irrigation = random.choice(irrigations)

    # Simple realistic water requirement logic
    base_water = field_area * 1000

    if crop == "Rice":
        base_water *= 1.4
    elif crop == "Sugarcane":
        base_water *= 1.3
    elif crop == "Cotton":
        base_water *= 1.2

    if soil == "Sandy":
        base_water *= 1.2
    elif soil == "Clay":
        base_water *= 0.9

    if rainfall > 20:
        base_water *= 0.7

    water_requirement = round(base_water,2)

    data.append([
        location,crop,soil,soil_moisture,temperature,rainfall,
        humidity,wind_speed,field_area,irrigation,water_requirement
    ])

columns = [
"location","crop_type","soil_type","soil_moisture","temperature",
"rainfall","humidity","wind_speed","field_area","irrigation_method",
"water_requirement"
]

df = pd.DataFrame(data,columns=columns)

df.to_csv("agriculture_dataset.csv",index=False)

print("Dataset generated successfully!")
print("Rows:",len(df))