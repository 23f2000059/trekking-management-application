from flask import Flask,render_template,request,redirect,url_for,flash,session
from models import db,User
from werkzeug.security import generate_password_hash,check_password_hash

app = Flask(__name__)

app.secret_key = "trekking_management_secret"

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///trekking.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
"""
print(app.config.get("SQLALCHEMY_DATABASE_URI"))
"""
db.init_app(app)

def admin():
    admin_exist=User.query.filter_by(role='admin').first()
    if admin_exist is None:
        admin_new=User(username='admin',full_name='admin',email='admin@gmail.com',phone_number='1234567890',password='admin',role='admin')
        db.session.add(admin_new)
        db.session.commit()
        print("new admin created")

with app.app_context():
    db.create_all()
    admin()


@app.route('/')
def homepage():
    return render_template("home.html")

@app.route('/register',methods=["GET","POST"])
def register():
    print("Request Method:", request.method)
    print("Form Data:", request.form)

    if request.method=="GET":
        return render_template("register.html")
    username=request.form["username"]
    full_name=request.form["full_name"]
    email=request.form["email"]
    phone_number=request.form["phone_number"]
    password=request.form["password"]
    role=request.form["role"]

    existing_username=User.query.filter_by(username=username).first()

    if existing_username:
        flash("username already exists")
        return redirect(url_for("register"))
    
    existing_email=User.query.filter_by(email=email).first()
    if existing_email:
        flash("email id already exist")
        return redirect(url_for("register"))
    
    existing_phone_number=User.query.filter_by(phone_number=phone_number).first()
    if existing_phone_number:
        flash("phone number already exists")
        return redirect(url_for("register"))
              
    
    if len(password)<8:
        flash("password must be atleast 8 chatacters")
        return redirect(url_for("register"))
    

    hashed_password=generate_password_hash(password)

    new_user=User(username=username,full_name=full_name,email=email,phone_number=phone_number,password=hashed_password,role=role)

    db.session.add(new_user)
    db.session.commit()

    flash("registration sucessful")
    return redirect(url_for("homepage")) #testing main login 


@app.route("/login",methods=["GET","POST"])
def login():
    if request.method=="GET":
        return render_template("login.html")
    
    username=request.form["username"]
    password=request.form["password"]

    user=User.query.filter_by(username=username).first()

    if user is None:
        flash("username does not exist")
        return redirect(url_for("login"))
    
    if not check_password_hash(user.password, password):
        flash("incorrect password")
        return redirect(url_for("login"))
    
    session["user_id"]=user.id
    session["username"]=user.username
    session["role"]=user.role
    
    flash("Login Sucessful")

    if user.role=="admin":
        return redirect(url_for("admin_dashboard"))
    elif user.role=="staff":
        return redirect(url_for("staff_dashboard"))
    else:
        return redirect(url_for("user_dashboard"))

@app.route("/admin")    
def admin_dashboard():
    if "user_id" not in session:
        flash("please login first")
        return redirect(url_for("login"))
    
    return render_template("admin_dashboard.html")

@app.route("/staff") 
def staff_dashboard():
    if "user_id" not in session:
        flash("please login first")
        return redirect(url_for("login"))
    
    return render_template("staff_dashboard.html")

@app.route("/user") 
def user_dashboard():
    if "user_id" not in session:
        flash("please login first")
        return redirect(url_for("login"))
    
    return render_template("user_dashboard.html")

@app.route("/logout")
def logout():
    session.clear()
    flash("logged out successfully")
    return redirect(url_for("homepage"))

if __name__ == "__main__":
    app.run(debug=True)









