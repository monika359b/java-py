import os

class Config:
    SQLALCHEMY_DATABASE_URI = os.getenv(
        "SQLALCHEMY_DATABASE_URI",
        "mysql+pymysql://root:12345678@localhost:3306/myplatform"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-change-me")
    BASE_URL = os.getenv("BASE_URL", "http://localhost:5000")
    API_PREFIX = os.getenv("API_PREFIX", "/api")


