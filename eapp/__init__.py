from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager

app = Flask(__name__)
app.secret_key = 'CNPM_OU_2026_Kindergarten_Secret_Key'
# Đổi root:123456 thành user:mật_khẩu MySQL máy bạn
app.config["SQLALCHEMY_DATABASE_URI"] = "mysql+pymysql://root:123456@localhost/kindergartendb?charset=utf8mb4"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["PAGE_SIZE"] = 10

db = SQLAlchemy(app=app)
login = LoginManager(app=app)
login.login_view = 'login_view'
