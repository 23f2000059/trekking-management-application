from flask import Flask
from models import db,User

app = Flask(__name__)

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

if __name__ == "__main__":
    app.run(debug=True)
