from flask import Flask,render_template,request,redirect,url_for,flash,session
from models import *
from werkzeug.security import generate_password_hash,check_password_hash
from datetime import datetime

app = Flask(__name__)

app.secret_key = "trekking_management_secret"

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///trekking.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
"""
print(app.config.get("SQLALCHEMY_DATABASE_URI"))
"""
db.init_app(app)

def admin():
    print("admin() function is running")
    admin_exist=User.query.filter_by(role='admin').first()   
    if admin_exist is None:
        admin_new=User(username='admin',full_name='admin',email='admin@gmail.com',phone_number='1234567890',password=generate_password_hash("admin123"),role='admin')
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
    
    if not user.is_active:
        flash("Your account has been deactivated. Please contact the administrator.")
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
    if session.get("role") != "admin":
        flash("Access Denied")
        return redirect(url_for("login"))
    
    total_users=User.query.filter_by(role='user').count()
    total_staff=User.query.filter_by(role='staff').count()
    total_treks=Trek.query.count()
    total_bookings=Bookings.query.count()

    return render_template("admin_dashboard.html",total_users=total_users,total_staff=total_staff,total_treks=total_treks,total_bookings=total_bookings)

@app.route("/staff") 
def staff_dashboard():
    if "user_id" not in session:
        flash("Please login first")
        return redirect(url_for("login"))
    if session.get("role") != "staff":
        flash("Access Denied")
        return redirect(url_for("login"))

    assigned_treks = Trek.query.filter_by(
        assigned_staff_id=session["user_id"]
    ).all()

    assigned_trek_count = len(assigned_treks)

    registered_trekkers = 0

    for trek in assigned_treks:
        registered_trekkers += Bookings.query.filter_by(
            trek_id=trek.trek_id
        ).count()

    return render_template(
        "staff_dashboard.html",
        assigned_trek_count=assigned_trek_count,
        registered_trekkers=registered_trekkers
    )

@app.route("/user") 
def user_dashboard():
    if "user_id" not in session:
        flash("please login first")
        return redirect(url_for("login"))
    if session.get("role") != "user":
        flash("Access Denied")
        return redirect(url_for("login"))

    total_bookings = Bookings.query.filter_by(
    user_id=session["user_id"]
    ).count()

    available_treks = Trek.query.count()

    return render_template(
        "user_dashboard.html",
        total_bookings=total_bookings,
        available_treks=available_treks
    )
    
@app.route("/logout")
def logout():
    session.clear()
    flash("logged out successfully")
    return redirect(url_for("homepage"))

@app.route("/admin/treks")
def manage_treks():
    if "user_id" not in session:
        flash("please login first")
        return redirect(url_for("login"))
    
    if session.get("role") != "admin":
        flash("Access Denied")
        return redirect(url_for("login"))
    
    treks=Trek.query.all()
    return render_template("manage_treks.html",treks=treks)

@app.route("/admin/add_trek",methods=["GET","POST"])
def add_trek():
    if "user_id" not in session:
        flash("please login first")
        return redirect(url_for("login"))
    if session.get("role") != "admin":
        flash("Access Denied")
        return redirect(url_for("login"))
    if request.method=="POST":
        start_date=datetime.strptime(request.form["start_date"], "%Y-%m-%d").date()
        end_date = datetime.strptime(request.form["end_date"], "%Y-%m-%d").date()

        existing_trek = Trek.query.filter_by(trek_name=request.form["trek_name"]).first()

        if existing_trek:
            flash("Trek already exists")
            return redirect(url_for("add_trek"))

        if end_date < start_date:
            flash("End date cannot be before start date")
            return redirect(url_for("add_trek"))

        if int(request.form["available_slots"]) <= 0:
            flash("Available slots must be greater than 0")
            return redirect(url_for("add_trek"))

        trek=Trek(trek_name=request.form["trek_name"],
                  location=request.form["location"],
                  difficulty=request.form["difficulty"],
                  duration=request.form["duration"],
                  available_slots=request.form["available_slots"],
                  start_date=start_date,
                  end_date=end_date,
                  description=request.form["description"],
                  status="Open")

        db.session.add(trek)
        db.session.commit()

        flash("trek added successfully")

        return redirect(url_for("manage_treks"))
    return render_template("add_trek.html")

@app.route("/admin/edit_trek/<int:trek_id>",methods=["GET","POST"])
def edit_trek(trek_id):
    if "user_id" not in session:
        flash("please login first")
        return redirect(url_for("login"))
    if session.get("role") != "admin":
        flash("Access Denied")
        return redirect(url_for("login"))
    
    trek=Trek.query.get_or_404(trek_id)
    if request.method=="POST":
        start_date=datetime.strptime(request.form["start_date"], "%Y-%m-%d").date()
        end_date = datetime.strptime(request.form["end_date"], "%Y-%m-%d").date()

        if end_date < start_date:
            flash("End date cannot be before start date")
            return redirect(url_for("edit_trek", trek_id=trek_id))

        if int(request.form["available_slots"]) <= 0:
            flash("Available slots must be greater than 0")
            return redirect(url_for("edit_trek", trek_id=trek_id))
       
        trek.trek_name=request.form["trek_name"]
        trek.location=request.form["location"]
        trek.difficulty=request.form["difficulty"]
        trek.duration=request.form["duration"]
        trek.available_slots=request.form["available_slots"]
        trek.start_date = start_date
        trek.end_date = end_date
        trek.description=request.form["description"]
        
        db.session.add(trek)
        db.session.commit()

        flash("trek updated successfully")

        return redirect(url_for("manage_treks"))
    return render_template("edit_trek.html",trek=trek)
        
@app.route("/admin/delete_trek/<int:trek_id>")
def delete_trek(trek_id): 
    if "user_id" not in session:
        flash("please login first")
        return redirect(url_for("login"))
    if session.get("role") != "admin":
        flash("Access Denied")
        return redirect(url_for("login"))
    trek = Trek.query.get_or_404(trek_id)

    if trek.bookings:
        flash("Cannot delete trek because bookings already exist.")
        return redirect(url_for("manage_treks"))

    db.session.delete(trek)
    db.session.commit()

    flash("Trek deleted successfully")

    return redirect(url_for("manage_treks"))      

@app.route("/admin/staff")
def manage_staff():

    if "user_id" not in session:
        flash("Please login first")
        return redirect(url_for("login"))
    if session.get("role") != "admin":
        flash("Access Denied")
        return redirect(url_for("login"))

    staffs = User.query.filter_by(role="staff").all()

    return render_template(
        "manage_staff.html",
        staffs=staffs
    )

@app.route("/admin/add_staff", methods=["GET","POST"])
def add_staff():
    if "user_id" not in session:
        flash("Please login first")
        return redirect(url_for("login"))
    if session.get("role") != "admin":
        flash("Access Denied")
        return redirect(url_for("login"))

    if request.method == "POST":
        if User.query.filter_by(username=request.form["username"]).first():
            flash("Username already exists")
            return redirect(url_for("add_staff"))

        if User.query.filter_by(email=request.form["email"]).first():
            flash("Email already exists")
            return redirect(url_for("add_staff"))
        
        if User.query.filter_by(phone_number=request.form["phone_number"]).first():
            flash("Phone number already exists")
            return redirect(url_for("add_staff"))

        user = User(
            username=request.form["username"],
            full_name=request.form["full_name"],
            email=request.form["email"],
            phone_number=request.form["phone_number"],
            password=generate_password_hash(request.form["password"]),
            role="staff",
        )

        db.session.add(user)
        db.session.commit()

        dob = None
        if request.form["date_of_birth"]:
            dob = datetime.strptime(
                request.form["date_of_birth"],
                "%Y-%m-%d"
            ).date()

        profile = StaffProfile(
            user_id=user.id,
            date_of_birth=dob,
            gender=request.form["gender"],
            experience=request.form["experience"],
            specialization=request.form["specialization"]
        )

        db.session.add(profile)
        db.session.commit()

        flash("Staff Added Successfully")

        return redirect(url_for("manage_staff"))

    return render_template("add_staff.html")


@app.route("/admin/edit_staff/<int:id>", methods=["GET","POST"])
def edit_staff(id):

    if "user_id" not in session:
        flash("Please login first")
        return redirect(url_for("login"))
    if session.get("role") != "admin":
        flash("Access Denied")
        return redirect(url_for("login"))

    staff = User.query.get_or_404(id)

    profile = staff.staffProfile

    if request.method == "POST":
        staff.username = request.form["username"]
        staff.full_name = request.form["full_name"]
        staff.email = request.form["email"]
        staff.phone_number = request.form["phone_number"]

        if request.form["password"] != "":
            staff.password = generate_password_hash(request.form["password"])
        profile.gender = request.form["gender"]
        profile.experience = request.form["experience"]
        profile.specialization = request.form["specialization"]

        if request.form["date_of_birth"]:
            profile.date_of_birth = datetime.strptime(
                request.form["date_of_birth"],
                "%Y-%m-%d"
            ).date()
        db.session.commit()
        flash("Staff Updated Successfully")
        return redirect(url_for("manage_staff"))
    return render_template(
        "edit_staff.html",
        staff=staff,
        profile=profile
    )

@app.route("/admin/delete_staff/<int:id>")
def delete_staff(id):
    if "user_id" not in session:
        flash("Please login first")
        return redirect(url_for("login"))
    if session.get("role") != "admin":
        flash("Access Denied")
        return redirect(url_for("login"))
    staff = User.query.get_or_404(id)
    assigned_trek = Trek.query.filter_by(assigned_staff_id=id).first()
    if assigned_trek:
        flash("Cannot delete staff because they are assigned to a trek.")
        return redirect(url_for("manage_staff"))
    if staff.staffProfile:
        db.session.delete(staff.staffProfile)
    db.session.delete(staff)
    db.session.commit()
    flash("Staff Deleted Successfully")
    return redirect(url_for("manage_staff"))

@app.route("/admin/assign_staff/<int:trek_id>", methods=["GET", "POST"])
def assign_staff(trek_id):

    if "user_id" not in session:
        flash("Please login first")
        return redirect(url_for("login"))
    if session.get("role") != "admin":
        flash("Access Denied")
        return redirect(url_for("login"))
    trek = Trek.query.get_or_404(trek_id)
    staff_members = User.query.filter_by(role="staff").all()
    if request.method == "POST":
        trek.assigned_staff_id = request.form["staff_id"]
        db.session.commit()
        flash("Staff Assigned Successfully")
        return redirect(url_for("manage_treks"))
    return render_template(
        "assign_staff.html",
        trek=trek,
        staff_members=staff_members
    )

@app.route("/admin/users")
def manage_users():
    if "user_id" not in session:
        flash("Please login first")
        return redirect(url_for("login"))
    if session.get("role") != "admin":
        flash("Access Denied")
        return redirect(url_for("login"))
    users = User.query.filter(User.role == "user").all()
    return render_template(
        "manage_users.html",
        users=users
    )

@app.route("/admin/deactivate_user/<int:user_id>")
def deactivate_user(user_id):
    if "user_id" not in session:
        flash("Please login first")
        return redirect(url_for("login"))
    if session.get("role") != "admin":
        flash("Access Denied")
        return redirect(url_for("login"))
    user = User.query.get_or_404(user_id)
    user.is_active = False
    db.session.commit()
    flash("User Deactivated Successfully")
    return redirect(url_for("manage_users"))

@app.route("/admin/bookings")
def booking_records():
    if "user_id" not in session:
        flash("Please login first")
        return redirect(url_for("login"))
    if session.get("role") != "admin":
        flash("Access Denied")
        return redirect(url_for("login"))
    bookings = Bookings.query.all()
    return render_template(
        "booking_records.html",
        bookings=bookings
    )

@app.route("/user/treks")
def browse_treks():
    if "user_id" not in session:
        flash("Please login first")
        return redirect(url_for("login"))
    if session.get("role") != "user":
        flash("Access Denied")
        return redirect(url_for("login"))

    search = request.args.get("search", "")
    location = request.args.get("location", "")
    difficulty = request.args.get("difficulty", "")

    treks = Trek.query

    if search:
        treks = treks.filter(Trek.trek_name.ilike(f"%{search}%"))

    if location:
        treks = treks.filter(Trek.location.ilike(f"%{location}%"))

    if difficulty:
        treks = treks.filter(Trek.difficulty == difficulty)

    treks = treks.all()

    return render_template(
        "browse_treks.html",
        treks=treks
    )

@app.route("/user/book/<int:trek_id>")
def book_trek(trek_id):
    if "user_id" not in session:
        flash("Please login first")
        return redirect(url_for("login"))
    if session.get("role") != "user":
        flash("Access Denied")
        return redirect(url_for("login"))

    trek = Trek.query.get_or_404(trek_id)

    if trek.status != "Open":
        flash("This trek is not open for booking.")
        return redirect(url_for("browse_treks"))

    if trek.available_slots <= 0:
        flash("No slots available.")
        return redirect(url_for("browse_treks"))

    existing_booking = Bookings.query.filter_by(
        user_id=session["user_id"],
        trek_id=trek.trek_id
    ).first()

    if existing_booking:
        flash("You have already booked this trek.")
        return redirect(url_for("browse_treks"))

    booking = Bookings(
        user_id=session["user_id"],
        trek_id=trek.trek_id,
        booking_date=datetime.today().date(),
        status="Booked",
        payment_status="Pending"
    )

    db.session.add(booking)
    trek.available_slots -= 1
    db.session.commit()
    flash("Booking Successful")
    return redirect(url_for("my_bookings"))

@app.route("/user/bookings")
def my_bookings():
    if "user_id" not in session:
        flash("Please login first")
        return redirect(url_for("login"))
    if session.get("role") != "user":
        flash("Access Denied")
        return redirect(url_for("login"))

    bookings = Bookings.query.filter_by(
        user_id=session["user_id"]
    ).all()

    return render_template(
        "my_bookings.html",
        bookings=bookings
    )

@app.route("/user/profile")
def user_profile():
    if "user_id" not in session:
        flash("Please login first")
        return redirect(url_for("login"))
    if session.get("role") != "user":
        flash("Access Denied")
        return redirect(url_for("login"))
    user = User.query.get_or_404(session["user_id"])

    return render_template("profile.html",user=user)

@app.route("/user/edit_profile", methods=["GET", "POST"])
def edit_profile():
    if "user_id" not in session:
        flash("Please login first")
        return redirect(url_for("login"))
    if session.get("role") != "user":
        flash("Access Denied")
        return redirect(url_for("login"))

    user = User.query.get_or_404(session["user_id"])

    if request.method == "POST":
        existing_email = User.query.filter_by(email=request.form["email"]).first()
        if existing_email and existing_email.id != user.id:
            flash("Email already exists")
            return redirect(url_for("edit_profile"))
        existing_phone = User.query.filter_by(phone_number=request.form["phone_number"]).first()
        if existing_phone and existing_phone.id != user.id:
            flash("Phone number already exists")
            return redirect(url_for("edit_profile"))
        user.full_name = request.form["full_name"]
        user.email = request.form["email"]
        user.phone_number = request.form["phone_number"]

        db.session.commit()
        flash("Profile Updated Successfully")
        return redirect(url_for("user_profile"))

    return render_template(
        "edit_profile.html",
        user=user
    )

@app.route("/staff/treks")
def view_assigned_treks():
    if "user_id" not in session:
        flash("Please login first")
        return redirect(url_for("login"))
    if session.get("role") != "staff":
        flash("Access Denied")
        return redirect(url_for("login"))

    treks = Trek.query.filter_by(
        assigned_staff_id=session["user_id"]
    ).all()

    return render_template(
        "assigned_treks.html",
        treks=treks
    )

@app.route("/staff/participants/<int:trek_id>")
def view_participants(trek_id):
    if "user_id" not in session:
        flash("Please login first")
        return redirect(url_for("login"))
    if session.get("role") != "staff":
        flash("Access Denied")
        return redirect(url_for("login"))
    trek = Trek.query.get_or_404(trek_id)
  
    if trek.assigned_staff_id != session["user_id"]:
        flash("You are not authorized to view this trek.")
        return redirect(url_for("view_assigned_treks"))
    bookings = Bookings.query.filter_by(
        trek_id=trek_id
    ).all()
    return render_template(
        "participants.html",
        trek=trek,
        bookings=bookings
    )

@app.route("/staff/update_trek/<int:trek_id>", methods=["GET", "POST"])
def update_trek(trek_id):
    if "user_id" not in session:
        flash("Please login first")
        return redirect(url_for("login"))
    if session.get("role") != "staff":
        flash("Access Denied")
        return redirect(url_for("login"))
    trek = Trek.query.get_or_404(trek_id)
    if trek.assigned_staff_id != session["user_id"]:
        flash("Unauthorized Access")
        return redirect(url_for("view_assigned_treks"))
    if request.method == "POST":
        if int(request.form["available_slots"]) < 0:
            flash("Available slots cannot be negative")
            return redirect(url_for("update_trek", trek_id=trek_id))
        trek.available_slots = int(request.form["available_slots"])
        trek.status = request.form["status"]
        db.session.commit()
        flash("Trek updated successfully!")
        return redirect(url_for("view_assigned_treks"))

    return render_template("update_trek.html", trek=trek)

@app.route("/staff/booking/<int:booking_id>", methods=["GET", "POST"])
def update_booking_status(booking_id):
    if "user_id" not in session:
        flash("Please login first")
        return redirect(url_for("login"))
    if session.get("role") != "staff":
        flash("Access Denied")
        return redirect(url_for("login"))

    booking = Bookings.query.get_or_404(booking_id)
    trek = Trek.query.get_or_404(booking.trek_id)
    if trek.assigned_staff_id != session["user_id"]:
        flash("Unauthorized Access")
        return redirect(url_for("view_assigned_treks"))
    if request.method == "POST":
        booking.status = request.form["status"]
        db.session.commit()
        flash("Booking Status Updated")
        return redirect(url_for("view_participants",trek_id=trek.trek_id))

    return render_template(
        "update_booking.html",
        booking=booking
    )

@app.route("/staff/profile")
def staff_profile():
    if "user_id" not in session:
        flash("Please login first")
        return redirect(url_for("login"))
    if session["role"] != "staff":
        flash("Unauthorized Access")
        return redirect(url_for("login"))
    user = User.query.get(session["user_id"])
    return render_template("staff_profile.html", user=user)

@app.route("/staff/edit_profile", methods=["GET", "POST"])
def edit_staff_profile():
    if "user_id" not in session:
        flash("Please login first")
        return redirect(url_for("login"))
    if session["role"] != "staff":
        flash("Unauthorized Access")
        return redirect(url_for("login"))

    user = User.query.get(session["user_id"])

    if request.method == "POST":
        existing_email = User.query.filter(
        User.email == request.form["email"],
        User.id != user.id).first()

        if existing_email:
            flash("Email already exists")
            return redirect(url_for("edit_staff_profile"))

        existing_phone = User.query.filter(
        User.phone_number == request.form["phone_number"],
        User.id != user.id
        ).first()

        if existing_phone:
            flash("Phone number already exists")
            return redirect(url_for("edit_staff_profile"))

        user.full_name = request.form["full_name"]
        user.email = request.form["email"]
        user.phone_number = request.form["phone_number"]

        db.session.commit()

        flash("Profile Updated Successfully")
        return redirect(url_for("staff_profile"))
    return render_template("edit_staff_profile.html", user=user)

if __name__ == "__main__":
    app.run(debug=True)









