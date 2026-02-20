import secrets
from flask import Blueprint, jsonify, request
from werkzeug.security import generate_password_hash, check_password_hash

from models import db, Registered
from api._auth import login_required

auth_bp = Blueprint("auth", __name__)

@auth_bp.route("/register", methods=["POST"])
def register():
    data = request.get_json(silent=True) or {}
    email = (data.get("email") or "").strip().lower()
    name = (data.get("name") or "").strip()
    lastname = (data.get("lastname") or "").strip() or None
    password = data.get("password")

    if not email or not name or not password:
        return jsonify({"error": "Missing required fields: email, name, password"}), 400

    existing = Registered.query.filter_by(email=email).first()
    if existing:
        return jsonify({"message": "User already registered", "user": existing.to_dict()}), 200

    user = Registered(
        email=email,
        name=name,
        last_name=lastname,
        password_hash=generate_password_hash(password),
        token=secrets.token_hex(32),
        email_verified=False,
    )

    db.session.add(user)
    db.session.commit()

    return jsonify({
        "message": "Registered successfully.",
        "user": user.to_dict(),
        "register_token": user.token,
    }), 201

@auth_bp.route("/signin", methods=["POST"])
def signin():
    data = request.get_json(silent=True) or {}
    email = (data.get("email") or "").strip().lower()
    password = data.get("password")

    if not email or not password:
        return jsonify({"error": "Missing required fields: email, password"}), 400

    user = Registered.query.filter_by(email=email).first()
    if not user or not check_password_hash(user.password_hash, password):
        return jsonify({"error": "Invalid credentials"}), 401

    user.auth_token = secrets.token_hex(32)
    db.session.commit()

    return jsonify({"message": "Signed in successfully.", "token": user.auth_token, "user": user.to_dict()}), 200

@auth_bp.get("/me")
@login_required
def me(user):
    return jsonify({"user": user.to_dict()}), 200
