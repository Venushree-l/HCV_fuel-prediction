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
app=Flask(__name__, template_folder='templates', static_folder='static')
app.config['MYSQL_HOST']='localhost'
app.config['MYSQL_USER']='root'
app.config['MYSQL_PASSWORD']='Venulokesh@475'
app.config['MYSQL_DB']='test'
app.config['MYSQL_CURSORCLASS']='DictCursor'
app.config['TEMPLATES_AUTO_RELOAD']=True
mysql=MySQL(app)     

@app.route('/login',methods=['POST','GET'])
def login():
    status=True
    if request.method=='POST':
        email=request.form["email"]
        pwd=request.form["upass"]
        cur=mysql.connection.cursor()
        cur.execute("select * from user where email=%s and password=%s",(email,ct.md5(pwd)))
        data=cur.fetchone()
        if data:
            session['logged_in']=True
            session['username']=data["username"]
            flash('Login Successfully','success')
            return redirect('home')
        else:
            flash('Invalid Login. Try Again','danger')
    return render_template("login.html",url = url)

def is_logged_in(f):
	@wraps(f)
	def wrap(*args,**kwargs):
		if 'logged_in' in session:
			return f(*args,**kwargs)
		else:
			flash('Unauthorized, Please Login','danger')
			return redirect(url_for('login'))
	return wrap
global output_file

@app.route('/')
def index():
    return render_template('register.html',url=url)

@app.route('/predict', methods=['GET', 'POST'])
@is_logged_in
def predict():
    global output_file
    if request.method == 'POST':
        # Get the file from post request
        
        weather = request.form['weather']
        weight = request.form['weight']
        distance = request.form['distance']
        vehicle_type = request.form['vehicle_type']
        road_difficulty = request.form['road_difficulty']
        average_speed = request.form['average_speed']
        driver_skill = request.form['driver_skill']
        average_kmpl = request.form['average_kmpl']
        rated_kmpl = request.form['rated_kmpl']
        print(weather,weight,distance,vehicle_type,road_difficulty,average_speed,driver_skill,average_kmpl,rated_kmpl)
        output_file = {
             "Weather": weather,
             "Weight" : int(weight),
             "Distance" : int(distance),
             "Vehicle Type": vehicle_type,
             "Road Difficulty": road_difficulty,
             "Average Speed": int(average_speed),
             "Driver Skill" : driver_skill,
             "Average kmpl" : int(average_kmpl),
             "Rated Kmpl": int(rated_kmpl)
        }
    return render_template('demo.html',url=url,filename = output_file,data = session['username'])

@app.route('/upload', methods=['POST'])
def upload():
    file = request.files['file']
    # Process the file and generate a result
    result = process_file(file)
    return result

@app.route('/reg',methods=['POST','GET'])
def reg():
    status=False
    if request.method=='POST':
        name=request.form["uname"]
        print(name)
        email=request.form["email"]
        print(email)
        pwd=request.form["upass"]
        print(pwd)
        cur=mysql.connection.cursor()
        cur.execute("insert into user(username,password,email) values(%s,%s,%s)",(name,ct.md5(pwd),email))
        mysql.connection.commit()
        cur.close()
        log = 'Registration Successfully. Login Now...'
        flash('Registration Successfully. Login Now...','success')
        return redirect('login')
    return render_template("login.html",status=log,url = url,data = session['username'])

def process_file(file):
    # Perform processing on the file
    # For demonstration purposes, let's assume the file is a text file and we're counting the number of lines
    line_count = 0
    for line in file:
        line_count += 1
    return str(line_count)


  
#Registration  
@app.route('/get_result', methods=['GET'])
def get_image():
    global output_file
    output = ct.predict(output_file)
    # Replace 'path_to_image' with the actual path to your image file
    #print(output)
    return jsonify(output)

#Home page
@app.route("/home",methods=['POST','GET'])
@is_logged_in
def home():
    global url
    if request.method == 'POST':
        if request.form.get("submit") == "Start Testing":
            return redirect(url_for('tests'))
               
    return render_template('index.html',data = session['username'],url = url)
@app.route("/logout")
def logout():
	session.clear()
	flash('You are now logged out','success')
	return redirect(url_for('login'))

if __name__ == '__main__':
    global url
    app.secret_key='secret123'
    myIP = ct.get_ip_address_of_host()
    url = 'http://' + myIP + ':5000'
    app.run(debug=False, host='0.0.0.0',port = 5000)

 
