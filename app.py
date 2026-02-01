from flask import Flask,render_template,request,redirect,session
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import pandas as pd
doctors={
    "diseases":[
    "Cardiovascular",
    "Chronic_water",
    "Diabetes",
    "Cancers",
    "Chronic",
    "Hypertension",
    "Acute",
    "Water",
    "Skin",
    "Typhaide"
],
#assiging random doctors name
"Doctors":["Pranay","Rajan","Shishir","Samir","Shivam","Dinesh","Methun","Ajay","Bijay","Pramod"],
#assiging random admit_charge
"Admit_charge":[2000,1500,2500,1000,500,250,4000,5000,1300,12000],
#assiging random per day charge
"Per_day":[500,300,400,250,250,450,250,300,400,100]


}
doctors_data=pd.DataFrame(doctors)
#set diseases as the index of doctors data
doctors_data=doctors_data.set_index("diseases")

 

app=Flask(__name__)
app.secret_key="supersecretkey"

app.config["SQLALCHEMY_DATABASE_URI"] = r"sqlite:///C:/Users/dell/OneDrive/Desktop/Projects/Hospital Management/Add.db"

app.config["SQLALCHEMY_TRACK_MODIFICATIONS"]=False


db=SQLAlchemy(app)

class Add(db.Model):
    sno=db.Column(db.Integer)
    #extracting data from the form
    patientname=db.Column(db.String(200),nullable=False)
    address=db.Column(db.String(200),nullable=False)
    age=db.Column(db.Integer,nullable=False)
    diseasesname=db.Column(db.String(200),nullable=False)
    admitdate=db.Column(db.Date,nullable=False)
    #making phone no as a primary key
    phone = db.Column(db.String(15), nullable=False,primary_key=True)
    #these data data coming from the pandas  
    doctor_name=db.Column(db.String(200),nullable=False)
    admit_charge=db.Column(db.Integer,nullable=False)
    day_charge=db.Column(db.Integer,nullable=False)
    
    #how I want to see the data
    def __repr__(self)->str:
        return f"{self.sno}-{self.patientname} "
#this code is for the home page
@app.route("/")
def home():
    #base.html called when we are oing into the home page
    return render_template("base.html")
#this is for the add.html its called when we are going to into the add
@app.route("/add",methods=["GET","POST"])
def add():
    if request.method=="POST":
        #data from the form
        patientname=request.form["patientname"]
        address=request.form["address"]
        age=int(request.form["age"])
        diseasesname=request.form["diseasesname"]
        admitdate_str=request.form["date"]
        #converting the admit date into actual data format
        admitdate=datetime.strptime(admitdate_str, "%Y-%m-%d").date()
        phone = request.form['phone']
        if diseasesname in doctors_data.index:
            doctor_name=doctors_data.loc[diseasesname,"Doctors"]
            admit_charge=int(doctors_data.loc[diseasesname,"Admit_charge"])
            day_charge=int(doctors_data.loc[diseasesname,"Per_day"])
        else:
            doctor_name="Shivam Sah"
            admit_charge=2000
            day_charge=500
             

        user=Add(patientname=patientname,address=address,age=age,diseasesname=diseasesname,admitdate=admitdate,doctor_name=doctor_name,admit_charge=admit_charge,day_charge=day_charge,phone=phone)
        db.session.add(user)
        db.session.commit()
        return redirect("/add")
    return render_template("add.html")
@app.route("/show", methods=["GET", "POST"])
def show():
    if request.method == "POST":
        patientname = request.form.get("patientname")
        phone = request.form.get("phone")

        user = Add.query.filter_by(phone=phone).first()

        if user:
            
            return render_template("show.html", user=user)
        else:
            return "Invalid"

    # GET request
    return render_template("show.html")
@app.route("/discharge",methods =["GET","POST"])
def discharge():
    if request.method=="POST":
        patientname=request.form.get("patientname")
        phone=request.form.get("phone")
        discharge_date_str=request.form.get("date")
        discharge_date=datetime.strptime(discharge_date_str,"%Y-%m-%d").date()
        user=Add.query.filter_by(phone=phone).first()
        if user:
            days=(discharge_date-user.admitdate).days
            days=max(days,1)
            bill=user.admit_charge+(days*user.day_charge)
            #delete this data from the database 
            db.session.delete(user)
            db.session.commit()
            return render_template("discharge.html",bill=bill,discharge_date=discharge_date)
        else:
            return "No this name any patient is exist"
        
    return render_template("discharge.html")

with app.app_context():
    db.create_all()
    
if __name__=="__main__":
    app.run(debug=True)