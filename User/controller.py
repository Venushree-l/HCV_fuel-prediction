import cv2 
import os
import sys
import gc
#import librosa
from scipy.stats import zscore
import numpy as np
from sklearn.model_selection import train_test_split
import pandas as pd
from IPython.display import display
import matplotlib.pyplot as plt
import hashlib
import socket
from flask_mysqldb import MySQL
from flask import *
import numpy as np
import os
from functools import wraps
import webbrowser
import ctypes
from werkzeug.utils import secure_filename
import numpy as np
from PIL import Image
from flask_mysqldb import MySQL
from tqdm import tqdm
import hashlib
import controller as ct
import cv2
import mysql.connector as mssql
weather_conditions = ["Clear", "Sunny", "Cloudy", "Foggy", "Rainy", "Snowy"]
vehicle_types = ["SUV", "Van", "Bus", "Truck", "RV"]
road_difficulties = ["Easy", "Moderate", "Difficult", "Challenging", "Treacherous", "Extreme"]
driver_skills = ["Low", "Medium", "High"]
def getMachine_addr():
    os_type = sys.platform.lower()
    command = "wmic bios get serialnumber"
    return os.popen(command).read().replace("\n","").replace("	","").replace(" ","")

def getUUID_addr():
	os_type = sys.platform.lower()
	command = "wmic path win32_computersystemproduct get uuid"
	return os.popen(command).read().replace("\n","").replace("	","").replace(" ","")

def extract_command_result(key,string):
    substring = key
    index = string.find(substring)
    result = string[index + len(substring):]
    result = result.replace(" ","")
    result = result.replace("-","")
    return result
def key_validate(str):
    conn = mssql.connect(
        user='root', password='root', host='localhost', database='fuel'
        )
    cur = conn.cursor()
    private_key = extract_command_result("SerialNumber",getMachine_addr()) + extract_command_result("UUID",getUUID_addr())
    if private_key in str:
        cur.execute("select * from SOFTKEY where private_key = %s and public_key = %s",(md5(private_key),md5(extract_command_result(private_key,str))))
        data=cur.fetchone()
        if data:
            return True
        else:
            return False
    else:
        return False
    
##def predict(input_values):
##    import pickle
##    with open('../Models/random_forest_model.pkl', 'rb') as file:
##        loaded_model = pickle.load(file)
##
##    row = list(input_values.values())
##    row[0] = weather_conditions.index(row[0])
##    row[3] = vehicle_types.index(row[3])
##    row[4] = road_difficulties.index(row[4])
##    row[6] = driver_skills.index(row[6])
##    # Convert the input row to a numpy array
##    row = np.array([row])
##    prediction = loaded_model.predict(row)
##    # Print the prediction
##    value = str(prediction[0])
##    return value

def predict(input_values):
    import pickle
    import numpy as np

    # Encoding mappings
    weather_conditions = ["Clear", "Sunny", "Cloudy", "Foggy", "Rainy", "Snowy"]
    vehicle_types = ["Bike", "Motorcycle", "Car", "Taxi", "SUV", "Van", "Bus", "Truck", "RV"]
    road_difficulties = ["Easy", "Moderate", "Difficult", "Challenging", "Treacherous", "Extreme"]
    driver_skills = ["Low", "Medium", "High"]
    import os

    
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    model_path = os.path.join(base_dir, "Models", "random_forest_model.pkl")

    print("Model Path:", model_path)

    with open(model_path, 'rb') as file:
        loaded_model = pickle.load(file)

    # Prepare the input
    row = list(input_values.values())
    input_weather = row[0]
    input_vehicle_type = row[3]
    input_road_difficulty = row[4]
    input_driver_skill = row[6]

    # Encode inputs
    row[0] = weather_conditions.index(input_weather)
    row[3] = vehicle_types.index(input_vehicle_type)
    row[4] = road_difficulties.index(input_road_difficulty)
    row[6] = driver_skills.index(input_driver_skill)
    distance = row[7]
    row = np.array([row])
    prediction = loaded_model.predict(row)
    predicted_fuel = prediction[0]

    # 1. Calculate fuel efficiency
    fuel_efficiency = distance / predicted_fuel

    # 2. Rating
    if fuel_efficiency > 20:
        efficiency = "Excellent 🚀"
    elif 15 < fuel_efficiency <= 20:
        efficiency = "Good 👍"
    elif 10 < fuel_efficiency <= 15:
        efficiency = "Average 😐"
    else:
        efficiency = "Poor ⚠️"

    # 2. Estimated Fuel Cost (Assume ₹100 per liter)
    fuel_price_per_liter = 100
    estimated_cost = predicted_fuel * fuel_price_per_liter

    # 3. Environmental Impact (Approximate CO₂ emission = 2.3 kg CO₂ per liter)
    co2_emission = predicted_fuel * 2.3

    # 4. Suggested Fuel-Saving Tips (Static list)
    fuel_saving_tips = [
        "Maintain steady speeds to improve fuel efficiency.",
        "Reduce excess load to minimize fuel consumption.",
        "Check tire pressure regularly to prevent fuel wastage.",
        "Avoid harsh acceleration and sudden braking."
    ]

    # 5. Impact of Road Conditions on Fuel Consumption
    if input_road_difficulty in ["Challenging", "Difficult", "Treacherous", "Extreme"]:
        road_impact = "Higher fuel consumption due to rough terrain."
    elif input_road_difficulty == "Moderate":
        road_impact = "Moderate fuel efficiency observed."
    else:  # Easy
        road_impact = "Optimal fuel efficiency conditions."

    # 6. Weather Influence on Fuel Consumption
    if input_weather in ["Rainy", "Cloudy", "Foggy", "Snowy"]:
        weather_impact = "Fuel efficiency is slightly lower due to wet or poor weather conditions."
    elif input_weather == "Clear":
        weather_impact = "Ideal conditions for better fuel efficiency."
    else:  # Sunny
        weather_impact = "Good conditions for stable fuel efficiency."

    # 7. Driver Skill and Fuel Efficiency Relationship
    if input_driver_skill == "High":
        driver_impact = "Experienced drivers may improve fuel efficiency."
    else:  # Low or Medium
        driver_impact = "Improving driving habits may enhance fuel savings."

    # Prepare final output
    output = {
        "Predicted Fuel Consumption (liters)": round(predicted_fuel, 2),
        "Fuel Efficiency Rating": efficiency,
        "Estimated Fuel Cost (₹)": round(estimated_cost, 2),
        "Approximate CO₂ Emissions (kg)": round(co2_emission, 2),
        "Environmental Tip": "Reducing unnecessary idling can lower emissions and fuel consumption.",
        "Fuel-Saving Tips": fuel_saving_tips,
        "Impact of Road Conditions": road_impact,
        "Weather Influence on Fuel Consumption": weather_impact,
        "Driver Skill and Fuel Efficiency": driver_impact
    }

    return output

    

def md5(input_string):
    md5_hash = hashlib.md5()
    md5_hash.update(input_string.encode('utf-8'))
    return md5_hash.hexdigest()

def get_ip_address_of_host():
    mySocket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        mySocket.connect(('10.255.255.255', 1))
        myIPLAN = mySocket.getsockname()[0]
    except:
        myIPLAN = '127.0.0.1'
    finally:
        mySocket.close()
    return myIPLAN

