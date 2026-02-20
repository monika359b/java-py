from flask import Blueprint, jsonify, request, current_app, render_template
from sqlalchemy import text
from sqlalchemy import or_
from sqlalchemy import func
from datetime import datetime
import secrets
from werkzeug.security import generate_password_hash, check_password_hash

from models import db, Registered
from models import Project, ProjectMember, Milestone, Notification
from models import Post
from models import PostVote, PostShare

api = Blueprint("api", __name__)

# --- Pages ---
@api.get("/")
def index_page():
    return render_template("index.html")

@api.get("/register")
def register_page():
    return render_template("register.html")

@api.get("/signin")
def signin_page():
    return render_template("signin.html")

@api.get("/dashboard")
def dashboard_page():
    return render_template("dashboard.html")

@api.get("/posts/<int:post_id>")
def post_page(post_id: int):
    return render_template("post.html", post_id=post_id)

# --- APIs ---

# NOTE: auth endpoints are implemented in /api/auth.py.
# Remove duplicates from this blueprint to avoid route conflicts.
# (deleted): POST /register
# (deleted): POST /signin
# (deleted): GET  /me


def _current_user_from_bearer():
    auth = request.headers.get("Authorization") or ""
    token = auth.removeprefix("Bearer ").strip() if auth.startswith("Bearer ") else ""
    if not token:
        return None
    return Registered.query.filter_by(auth_token=token).first()


@api.route("/register", methods=["POST"])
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

@api.route("/signin", methods=["POST"])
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

@api.get("/me")
def me():
    user = _current_user_from_bearer()
    if not user:
        return jsonify({"error": "Unauthorized"}), 401
    return jsonify({"user": user.to_dict()}), 200

# Optional: keep an /api/me alias if your dashboard JS is using that.
@api.get("/api/me")
def api_me_alias():
    user = _current_user_from_bearer()
    if not user:
        return jsonify({"error": "Unauthorized"}), 401
    return jsonify({"user": user.to_dict()}), 200

@api.get("/dashboard/summary")
def dashboard_summary():
    user = _current_user_from_bearer()
    if not user:
        return jsonify({"error": "Unauthorized"}), 401

    project_ids = [pm.project_id for pm in ProjectMember.query.filter_by(user_id=user.id).all()]

    projects_count = ProjectMember.query.filter_by(user_id=user.id).count()
    milestones_open = (Milestone.query
        .filter(Milestone.project_id.in_(project_ids) if project_ids else text("1=0"))
        .filter(Milestone.status != "done")
        .count()
    )
    unread_notifications = Notification.query.filter_by(user_id=user.id, read_at=None).count()

    recent_projects = (Project.query
        .join(ProjectMember, ProjectMember.project_id == Project.id)
        .filter(ProjectMember.user_id == user.id)
        .order_by(Project.created_at.desc())
        .limit(5)
        .all()
    )

    recent_milestones = (Milestone.query
        .filter(Milestone.project_id.in_(project_ids) if project_ids else text("1=0"))
        .order_by(Milestone.updated_at.desc())
        .limit(5)
        .all()
    )

    return jsonify({
        "counts": {
            "projects": projects_count,
            "openMilestones": milestones_open,
            "unreadNotifications": unread_notifications,
        },
        "recent": {
            "projects": [p.to_dict() for p in recent_projects],
            "milestones": [m.to_dict() for m in recent_milestones],
        }
    }), 200

@api.get("/projects")
def list_projects():
    user = _current_user_from_bearer()
    if not user:
        return jsonify({"error": "Unauthorized"}), 401

    projects = (Project.query
        .join(ProjectMember, ProjectMember.project_id == Project.id)
        .filter(ProjectMember.user_id == user.id)
        .order_by(Project.created_at.desc())
        .all()
    )
    return jsonify({"projects": [p.to_dict() for p in projects]}), 200

@api.post("/projects")
def create_project():
    user = _current_user_from_bearer()
    if not user:
        return jsonify({"error": "Unauthorized"}), 401

    data = request.get_json(silent=True) or {}
    title = (data.get("title") or "").strip()
    description = (data.get("description") or "").strip() or None
    visibility = (data.get("visibility") or "private").strip()

    tags = data.get("tags")
    if isinstance(tags, list):
        tags = ",".join([str(t).strip() for t in tags if str(t).strip()])
    tags = (tags or "").strip() or None

    institutions = data.get("institutions")
    if isinstance(institutions, list):
        institutions = ",".join([str(i).strip() for i in institutions if str(i).strip()])
    institutions = (institutions or "").strip() or None

    if not title:
        return jsonify({"error": "Missing required field: title"}), 400
    if visibility not in {"private", "public", "institution"}:
        return jsonify({"error": "Invalid visibility"}), 400

    p = Project(
        title=title,
        description=description,
        tags=tags,
        visibility=visibility,
        institutions=institutions,
        created_by=user.id,
    )
    db.session.add(p)
    db.session.flush()  # get p.id

    db.session.add(ProjectMember(project_id=p.id, user_id=user.id, role="owner"))
    db.session.commit()

    return jsonify({"project": p.to_dict()}), 201

@api.get("/feed")
def feed():
    user = _current_user_from_bearer()
    if not user:
        return jsonify({"error": "Unauthorized"}), 401

    q = (request.args.get("q") or "").strip()
    category = (request.args.get("category") or "").strip()
    topic = (request.args.get("topic") or "").strip()
    sort = (request.args.get("sort") or "new").strip()  # new|popular

    vote_count_sq = (
        db.session.query(PostVote.post_id, func.count(PostVote.id).label("upvotes"))
        .group_by(PostVote.post_id)
        .subquery()
    )

    query = (
        db.session.query(Post, func.coalesce(vote_count_sq.c.upvotes, 0).label("upvotes"))
        .outerjoin(vote_count_sq, vote_count_sq.c.post_id == Post.id)
    )

    if category:
        query = query.filter(Post.category == category)
    if topic:
        query = query.filter(Post.topic == topic)
    if q:
        like = f"%{q}%"
        query = query.filter(or_(Post.title.ilike(like), Post.body.ilike(like)))

    if sort == "popular":
        query = query.order_by(text("upvotes DESC"), Post.created_at.desc())
    else:
        query = query.order_by(Post.created_at.desc())

    rows = query.limit(30).all()

    items = []
    for p, upvotes in rows:
        d = p.to_dict()
        d["counts"] = {"upvotes": int(upvotes or 0), "comments": 0}
        items.append(d)

    return jsonify({"items": items}), 200

@api.post("/posts")
def create_post():
    user = _current_user_from_bearer()
    if not user:
        return jsonify({"error": "Unauthorized"}), 401

    data = request.get_json(silent=True) or {}
    title = (data.get("title") or "").strip()
    body = (data.get("body") or "").strip() or None
    topic = (data.get("topic") or "general").strip() or "general"
    category = (data.get("category") or "update").strip() or "update"  # FIXED: default should match model

    if not title:
        return jsonify({"error": "Missing required field: title"}), 400
    if len(title) > 240:
        return jsonify({"error": "Title too long (max 240)"}), 400
    if len(topic) > 64:
        return jsonify({"error": "Topic too long (max 64)"}), 400
    if len(category) > 64:
        return jsonify({"error": "Category too long (max 64)"}), 400

    p = Post(author_id=user.id, title=title, body=body, topic=topic, category=category)
    db.session.add(p)
    db.session.commit()

    return jsonify({"post": p.to_dict()}), 201

@api.get("/api/posts/<int:post_id>")
def get_post(post_id: int):
    user = _current_user_from_bearer()
    if not user:
        return jsonify({"error": "Unauthorized"}), 401

    vote_count_sq = (
        db.session.query(PostVote.post_id, func.count(PostVote.id).label("upvotes"))
        .group_by(PostVote.post_id)
        .subquery()
    )

    row = (
        db.session.query(Post, func.coalesce(vote_count_sq.c.upvotes, 0).label("upvotes"))
        .outerjoin(vote_count_sq, vote_count_sq.c.post_id == Post.id)
        .filter(Post.id == post_id)
        .first()
    )
    if not row:
        return jsonify({"error": "Post not found"}), 404

    p, upvotes = row
    d = p.to_dict()
    d["counts"] = {"upvotes": int(upvotes or 0), "comments": 0}
    return jsonify({"post": d}), 200

@api.post("/posts/<int:post_id>/upvote")
def upvote_post(post_id: int):
    user = _current_user_from_bearer()
    if not user:
        return jsonify({"error": "Unauthorized"}), 401

    p = Post.query.get(post_id)
    if not p:
        return jsonify({"error": "Post not found"}), 404

    existing = PostVote.query.filter_by(post_id=post_id, user_id=user.id).first()
    if existing:
        return jsonify({"message": "Already upvoted"}), 200

    db.session.add(PostVote(post_id=post_id, user_id=user.id))
    db.session.commit()
    return jsonify({"message": "Upvoted"}), 201

@api.delete("/posts/<int:post_id>/upvote")
def remove_upvote(post_id: int):
    user = _current_user_from_bearer()
    if not user:
        return jsonify({"error": "Unauthorized"}), 401

    existing = PostVote.query.filter_by(post_id=post_id, user_id=user.id).first()
    if not existing:
        return jsonify({"message": "Not upvoted"}), 200

    db.session.delete(existing)
    db.session.commit()
    return jsonify({"message": "Unvoted"}), 200

@api.post("/posts/<int:post_id>/share")
def share_post(post_id: int):
    user = _current_user_from_bearer()
    if not user:
        return jsonify({"error": "Unauthorized"}), 401

    p = Post.query.get(post_id)
    if not p:
        return jsonify({"error": "Post not found"}), 404

    db.session.add(PostShare(post_id=post_id, user_id=user.id))
    db.session.commit()
    return jsonify({"message": "Shared"}), 201

@api.get("/nav")
def nav_config():
    # keep this simple + public (no auth required)
    return jsonify({
        "primary": [
            {"label": "Home", "href": "/dashboard", "sort": "new"},
            {"label": "Popular", "href": "/dashboard?sort=popular", "sort": "popular"},
        ],
        "topics": [
            {"key": "general", "label": "r/general"},
            {"key": "projects", "label": "r/projects"},
            {"key": "milestones", "label": "r/milestones"},
            {"key": "reviews", "label": "r/reviews"},
            {"key": "documents", "label": "r/documents"},
            {"key": "ai", "label": "r/ai"},
            {"key": "ui", "label": "r/ui"},
        ],
    }), 200
