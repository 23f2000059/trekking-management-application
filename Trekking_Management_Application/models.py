from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime

db=SQLAlchemy()

class User(UserMixin,db.Model):
    __tablename__="users"
    id=db.Column(db.Integer,primary_key=True)
    username=db.Column(db.String(100), unique=True,nullable=False)
    full_name=db.Column(db.String(100),nullable=False)
    email=db.Column(db.String(150),unique=True,nullable=False)
    phone_number=db.Column(db.String(15),unique=True,nullable=False)
    password=db.Column(db.String(300),nullable=False)
    role=db.Column(db.String(20),nullable=False,default='user')
    is_active=db.Column(db.Boolean,default=True)
    approved=db.Column(db.Boolean,default=False)
    bookings=db.relationship("Bookings",backref="user")
    staffProfile=db.relationship('StaffProfile',backref='user',uselist=False)

class Trek(db.Model):
    __tablename__="treks"
    trek_id=db.Column(db.Integer,primary_key=True)
    trek_name=db.Column(db.String(100),nullable=False)
    location=db.Column(db.String(80),nullable=False)
    difficulty=db.Column(db.String(20),nullable=False)
    duration=db.Column(db.Integer,nullable=False)
    available_slots=db.Column(db.Integer,nullable=False)
    assigned_staff_id=db.Column(db.Integer,db.ForeignKey('users.id'),nullable=True)
    status=db.Column(db.String(20),nullable=False,default="Pending")
    start_date=db.Column(db.Date,nullable=False)
    end_date=db.Column(db.Date,nullable=False)
    description=db.Column(db.String(150),nullable=True)
    bookings=db.relationship("Bookings",backref="trek")
    assigned_staff_id = db.Column(db.Integer,db.ForeignKey("users.id"),nullable=True)
    staff = db.relationship("User",foreign_keys=[assigned_staff_id])
    status = db.Column(db.String(20),nullable=False,default="Pending")


class Bookings(db.Model):
    __tablename__="bookings"
    booking_id=db.Column(db.Integer,primary_key=True)
    user_id=db.Column(db.Integer,db.ForeignKey('users.id'),nullable=False)
    trek_id=db.Column(db.Integer,db.ForeignKey('treks.trek_id'),nullable=False)
    booking_date=db.Column(db.Date,nullable=False)
    status=db.Column(db.String(20),nullable=False,default="Booked")
    payment_status=db.Column(db.String(20),nullable=False,default="Pending")

class StaffProfile(db.Model):
    __tablename__="staffprofiles"
    staff_profile_id=db.Column(db.Integer,primary_key=True)
    user_id=db.Column(db.Integer,db.ForeignKey('users.id'),nullable=False)
    date_of_birth=db.Column(db.Date,nullable=True)
    gender=db.Column(db.String(10),nullable=True)
    experience=db.Column(db.String(80),nullable=True)
    specialization=db.Column(db.String(80),nullable=True)
