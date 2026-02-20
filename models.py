from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, UTC  # CHANGED
import secrets

db = SQLAlchemy()

class User(db.Model):
    __tablename__ = "users"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    age = db.Column(db.Integer, nullable=False)

    def to_dict(self):
        return {"id": self.id, "name": self.name, "age": self.age}

class Registered(db.Model):
    __tablename__ = "registered"

    id = db.Column(db.Integer, primary_key=True)

    email = db.Column(db.String(255), nullable=False, unique=True, index=True)
    name = db.Column(db.String(100), nullable=False)
    last_name = db.Column(db.String(100), nullable=True)  # NEW
    university = db.Column(db.String(150), nullable=True)

    password_hash = db.Column(db.String(255), nullable=False)

    token = db.Column(db.String(64), nullable=False, unique=True, index=True)  # verification/registration token (kept)
    auth_token = db.Column(db.String(64), nullable=True, unique=True, index=True)  # NEW: login/session token
    email_verified = db.Column(db.Boolean, default=False, nullable=False)

    created_at = db.Column(db.DateTime, default=lambda: datetime.now(UTC), nullable=False)  # CHANGED
    verified_at = db.Column(db.DateTime, nullable=True)

    def to_dict(self):
        return {
            "id": self.id,
            "email": self.email,
            "name": self.name,
            "lastName": self.last_name,
            "university": self.university,
            "emailVerified": self.email_verified,
            "createdAt": self.created_at.isoformat() if self.created_at else None,
            "verifiedAt": self.verified_at.isoformat() if self.verified_at else None,
        }

# --- NEW: Dashboard/MVP models (todo.md draft) ---

class Project(db.Model):
    __tablename__ = "projects"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(180), nullable=False)
    description = db.Column(db.Text, nullable=True)
    tags = db.Column(db.String(255), nullable=True)  # simple CSV for now
    visibility = db.Column(db.String(32), nullable=False, default="private")  # private/public/institution
    institutions = db.Column(db.String(255), nullable=True)  # simple CSV or free-text
    created_by = db.Column(db.Integer, db.ForeignKey("registered.id"), nullable=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(UTC), nullable=False)  # CHANGED

    creator = db.relationship("Registered", backref=db.backref("created_projects", lazy=True))

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "tags": [t.strip() for t in (self.tags or "").split(",") if t.strip()],
            "visibility": self.visibility,
            "institutions": [i.strip() for i in (self.institutions or "").split(",") if i.strip()],
            "createdBy": self.created_by,
            "createdAt": self.created_at.isoformat() if self.created_at else None,
        }

class ProjectMember(db.Model):
    __tablename__ = "project_members"
    __table_args__ = (db.UniqueConstraint("project_id", "user_id", name="uq_project_member"),)

    id = db.Column(db.Integer, primary_key=True)
    project_id = db.Column(db.Integer, db.ForeignKey("projects.id"), nullable=False, index=True)
    user_id = db.Column(db.Integer, db.ForeignKey("registered.id"), nullable=False, index=True)
    role = db.Column(db.String(32), nullable=False, default="member")  # owner/member/mentor
    joined_at = db.Column(db.DateTime, default=lambda: datetime.now(UTC), nullable=False)  # CHANGED

    project = db.relationship("Project", backref=db.backref("members", cascade="all,delete-orphan", lazy=True))
    user = db.relationship("Registered", backref=db.backref("project_memberships", lazy=True))

    def to_dict(self):
        return {
            "id": self.id,
            "projectId": self.project_id,
            "userId": self.user_id,
            "role": self.role,
            "joinedAt": self.joined_at.isoformat() if self.joined_at else None,
        }

class Invite(db.Model):
    __tablename__ = "invites"
    __table_args__ = (db.UniqueConstraint("token", name="uq_invite_token"),)

    id = db.Column(db.Integer, primary_key=True)
    project_id = db.Column(db.Integer, db.ForeignKey("projects.id"), nullable=False, index=True)
    email = db.Column(db.String(255), nullable=False, index=True)
    token = db.Column(db.String(64), nullable=False, index=True, default=lambda: secrets.token_hex(32))
    status = db.Column(db.String(32), nullable=False, default="pending")  # pending/accepted/expired
    expires_at = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(UTC), nullable=False)  # CHANGED

    project = db.relationship("Project", backref=db.backref("invites", cascade="all,delete-orphan", lazy=True))

    def to_dict(self):
        return {
            "id": self.id,
            "projectId": self.project_id,
            "email": self.email,
            "token": self.token,
            "status": self.status,
            "expiresAt": self.expires_at.isoformat() if self.expires_at else None,
            "createdAt": self.created_at.isoformat() if self.created_at else None,
        }

class Milestone(db.Model):
    __tablename__ = "milestones"

    id = db.Column(db.Integer, primary_key=True)
    project_id = db.Column(db.Integer, db.ForeignKey("projects.id"), nullable=False, index=True)
    title = db.Column(db.String(180), nullable=False)
    description = db.Column(db.Text, nullable=True)
    due_date = db.Column(db.DateTime, nullable=True)
    status = db.Column(db.String(32), nullable=False, default="todo")  # todo/in-progress/done
    created_by = db.Column(db.Integer, db.ForeignKey("registered.id"), nullable=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(UTC), nullable=False)  # CHANGED
    updated_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(UTC),
        onupdate=lambda: datetime.now(UTC),
        nullable=False,
    )  # CHANGED

    project = db.relationship("Project", backref=db.backref("milestones", cascade="all,delete-orphan", lazy=True))
    creator = db.relationship("Registered", backref=db.backref("created_milestones", lazy=True))

    def to_dict(self):
        return {
            "id": self.id,
            "projectId": self.project_id,
            "title": self.title,
            "description": self.description,
            "dueDate": self.due_date.isoformat() if self.due_date else None,
            "status": self.status,
            "createdBy": self.created_by,
            "createdAt": self.created_at.isoformat() if self.created_at else None,
            "updatedAt": self.updated_at.isoformat() if self.updated_at else None,
        }

class Review(db.Model):
    __tablename__ = "reviews"

    id = db.Column(db.Integer, primary_key=True)
    milestone_id = db.Column(db.Integer, db.ForeignKey("milestones.id"), nullable=False, index=True)
    requested_by = db.Column(db.Integer, db.ForeignKey("registered.id"), nullable=False)
    mentor_id = db.Column(db.Integer, db.ForeignKey("registered.id"), nullable=True)
    status = db.Column(db.String(32), nullable=False, default="requested")  # requested/approved/changes
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(UTC), nullable=False)  # CHANGED

    milestone = db.relationship("Milestone", backref=db.backref("reviews", cascade="all,delete-orphan", lazy=True))
    requester = db.relationship("Registered", foreign_keys=[requested_by])
    mentor = db.relationship("Registered", foreign_keys=[mentor_id])

    def to_dict(self):
        return {
            "id": self.id,
            "milestoneId": self.milestone_id,
            "requestedBy": self.requested_by,
            "mentorId": self.mentor_id,
            "status": self.status,
            "createdAt": self.created_at.isoformat() if self.created_at else None,
        }

class ReviewComment(db.Model):
    __tablename__ = "review_comments"

    id = db.Column(db.Integer, primary_key=True)
    review_id = db.Column(db.Integer, db.ForeignKey("reviews.id"), nullable=False, index=True)
    author_id = db.Column(db.Integer, db.ForeignKey("registered.id"), nullable=False)
    comment = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(UTC), nullable=False)  # CHANGED

    review = db.relationship("Review", backref=db.backref("comments", cascade="all,delete-orphan", lazy=True))
    author = db.relationship("Registered")

    def to_dict(self):
        return {
            "id": self.id,
            "reviewId": self.review_id,
            "authorId": self.author_id,
            "comment": self.comment,
            "createdAt": self.created_at.isoformat() if self.created_at else None,
        }

class Document(db.Model):
    __tablename__ = "documents"

    id = db.Column(db.Integer, primary_key=True)
    project_id = db.Column(db.Integer, db.ForeignKey("projects.id"), nullable=False, index=True)
    milestone_id = db.Column(db.Integer, db.ForeignKey("milestones.id"), nullable=True, index=True)
    filename = db.Column(db.String(255), nullable=False)
    path = db.Column(db.String(512), nullable=False)
    uploaded_by = db.Column(db.Integer, db.ForeignKey("registered.id"), nullable=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(UTC), nullable=False)  # CHANGED

    project = db.relationship("Project", backref=db.backref("documents", cascade="all,delete-orphan", lazy=True))
    milestone = db.relationship("Milestone", backref=db.backref("documents", cascade="all,delete-orphan", lazy=True))
    uploader = db.relationship("Registered")

    def to_dict(self):
        return {
            "id": self.id,
            "projectId": self.project_id,
            "milestoneId": self.milestone_id,
            "filename": self.filename,
            "path": self.path,
            "uploadedBy": self.uploaded_by,
            "createdAt": self.created_at.isoformat() if self.created_at else None,
        }

class Notification(db.Model):
    __tablename__ = "notifications"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("registered.id"), nullable=False, index=True)
    type = db.Column(db.String(64), nullable=False)
    payload_json = db.Column(db.Text, nullable=True)
    read_at = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(UTC), nullable=False)  # CHANGED

    user = db.relationship("Registered", backref=db.backref("notifications", lazy=True))

    def to_dict(self):
        return {
            "id": self.id,
            "userId": self.user_id,
            "type": self.type,
            "payload": self.payload_json,
            "readAt": self.read_at.isoformat() if self.read_at else None,
            "createdAt": self.created_at.isoformat() if self.created_at else None,
        }

# NEW: Feed posts shown on dashboard
class Post(db.Model):
    __tablename__ = "posts"

    id = db.Column(db.Integer, primary_key=True)
    author_id = db.Column(db.Integer, db.ForeignKey("registered.id"), nullable=False, index=True)
    title = db.Column(db.String(240), nullable=False)
    body = db.Column(db.Text, nullable=True)
    topic = db.Column(db.String(64), nullable=False, default="general")
    category = db.Column(db.String(64), nullable=False, default="update", index=True)  # NEW
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(UTC), nullable=False)  # CHANGED

    author = db.relationship("Registered", backref=db.backref("posts", lazy=True))

    def to_dict(self):
        created = self.created_at
        created_iso = None
        if created:
            # Force explicit UTC "Z" to avoid client-side timezone misreads
            created_iso = created.astimezone(UTC).isoformat().replace("+00:00", "Z")

        return {
            "id": self.id,
            "topic": self.topic,
            "category": self.category,
            "title": self.title,
            "body": self.body,
            "createdAt": created_iso,  # CHANGED
            "author": {
                "id": self.author.id if self.author else None,
                "name": self.author.name if self.author else None,
                "lastName": self.author.last_name if self.author else None,
                "email": self.author.email if self.author else None,
                "university": self.author.university if self.author else None,
            },
            # placeholder counts for now (wire to real votes/comments later)
            "counts": {"upvotes": 0, "comments": 0},  # NOTE: will be overridden by /feed API counts
        }

# NEW: Upvotes (one per user per post)
class PostVote(db.Model):
    __tablename__ = "post_votes"
    __table_args__ = (db.UniqueConstraint("post_id", "user_id", name="uq_post_vote"),)

    id = db.Column(db.Integer, primary_key=True)
    post_id = db.Column(db.Integer, db.ForeignKey("posts.id"), nullable=False, index=True)
    user_id = db.Column(db.Integer, db.ForeignKey("registered.id"), nullable=False, index=True)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(UTC), nullable=False)  # CHANGED

class PostShare(db.Model):
    __tablename__ = "post_shares"

    id = db.Column(db.Integer, primary_key=True)
    post_id = db.Column(db.Integer, db.ForeignKey("posts.id"), nullable=False, index=True)
    user_id = db.Column(db.Integer, db.ForeignKey("registered.id"), nullable=True, index=True)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(UTC), nullable=False)  # CHANGED
