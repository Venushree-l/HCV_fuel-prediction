import cv2 
import os, sys
import random
import string
import os

import gc
import mysql.connector as mssql
import numpy as np
from sklearn.model_selection import train_test_split
import pandas as pd
from IPython.display import display
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import hashlib
import socket
global model
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix
import matplotlib.pyplot as plt
import seaborn as sns
import pickle
#import librosa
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
def train():
    import pandas as pd
    from sklearn.ensemble import RandomForestRegressor
    from sklearn.metrics import mean_squared_error
    import pickle
    # Load the CSV dataset using Pandas
    data = pd.read_csv('../Dataset/dataset.csv')
    weather_conditions = ["Clear", "Sunny", "Cloudy", "Foggy", "Rainy", "Snowy"]
    vehicle_types = ["SUV", "Van", "Bus", "Truck", "RV"]
    road_difficulties = ["Easy", "Moderate", "Difficult", "Challenging", "Treacherous", "Extreme"]
    driver_skills = ["Low", "Medium", "High"]
    weather_conditions = {value: index for index, value in enumerate(weather_conditions)}
    vehicle_types = {value: index for index, value in enumerate(vehicle_types)}
    road_difficulties = {value: index for index, value in enumerate(road_difficulties)}
    driver_skills = {value: index for index, value in enumerate(driver_skills)}
    X = data.drop('required_fuel', axis=1)  # Input features
    X['weather'] = X['weather'].map(weather_conditions)
    X['vehicle_type'] = X['vehicle_type'].map(vehicle_types)
    X['road_difficulty'] = X['road_difficulty'].map(road_difficulties)
    X['driver_skill'] = X['driver_skill'].map(driver_skills)
    y = data['required_fuel']  # Target variable
    rf = RandomForestRegressor(n_estimators=100, random_state=42)
    rf.fit(X, y)
    y_pred = rf.predict(X)

    # Evaluate the model using a suitable metric, such as mean squared error (MSE)
    mse = mean_squared_error(y, y_pred)
    print('Mean Squared Error:', mse)
    with open('../Models/random_forest_model.pkl', 'wb') as file:
        pickle.dump(rf, file)

    def save_model():
        with open('Models/random_forest_model.pkl', 'rb') as file:
            loaded_model = pickle.load(file)
            if(loaded_model):
                return True
            else:
                return False


    




    
    
def save_model():
    with open('../Models/random_forest_model.pkl', 'rb') as file:
        saved_model = pickle.load(file)
        k = True
    #loaded_model = load_model('../Models/lstm_model.h5')
    if(saved_model):
        return True
    else:
        return False


def plot_accuracy():
    image = cv2.imread('../Plots/loss.png')
    return image

def plot_loss():
    image = cv2.imread('../Plots/loss.png')
    return image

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

