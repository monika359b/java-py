from flask_sqlalchemy import SQLAlchemy 
from sqlalchemy import text
from flask import Flask, jsonify, request

app = Flask(__name__)

app.config['SQLALCHEMY_DATABASE_URI'] = \
    "mysql+pymysql://root:12345678@localhost:3306/myapp"

app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    age = db.Column(db.Integer, nullable=False)

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "age": self.age
        }
    
class Registered(db.Model):
    __tablename__ = "registered"

    id = db.Column(db.Integer, primary_key=True)

    email = db.Column(db.String(64), nullable=False, unique=True)
    name = db.Column(db.String(100), nullable=False)
    age = db.Column(db.Integer, nullable=False)

    def to_dict(self):
        return {
            "id": self.id,
            "email": self.email,
            "name": self.name,
            "age": self.age
        }



@app.route("/")
def home():
    return "Flask is running"

@app.route("/register", methods=["POST"])
def register():
    data = request.get_json()

    email = data.get("email")
    name = data.get("name")
    age = data.get("age")

    new_user = Registered(email=email, name=name, age=age)

    db.session.add(new_user)
    db.session.commit()

    return jsonify({
        "message": "Registered successfully",
        "user": new_user.to_dict()
    })


@app.route("/add-user", methods=["POST"])
def add_user():
    from flask import request

    data = request.get_json()

    name = data.get("name")
    age = data.get("age")

    new_user = User(name=name, age=age)
    db.session.add(new_user)
    db.session.commit()

    return jsonify({
        "message": "User added",
        "user": new_user.to_dict()
    })

@app.route("/users", methods=["GET"])
def get_users():
    users = User.query.all()
    return jsonify([user.to_dict() for user in users])


@app.route("/test-db", methods=["GET"])
def test_db():
    try:
        result = db.session.execute(text("SELECT 1")).scalar()
        return jsonify({
            "status": "Connected",
            "test_query_result": result
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True,port=5000)
