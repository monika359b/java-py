from flask import Flask
from config import Config
from models import db
from routes import api

app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)
app.register_blueprint(api)

@app.errorhandler(Exception)
def handle_error(error):
    return {"error": str(error)}, 500

if __name__ == "__main__":
    try:
        with app.app_context():
            db.create_all()
            print("✓ Database connected successfully!")
    except Exception as e:
        print(f"✗ Database connection failed: {e}")
        print("Check your MySQL credentials in config.py")
        exit(1)
    
    app.run(debug=True, port=5000)
