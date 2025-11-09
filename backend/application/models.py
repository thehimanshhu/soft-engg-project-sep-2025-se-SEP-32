from flask_sqlalchemy import SQLAlchemy
from flask_security import UserMixin, RoleMixin
import uuid
from sqlalchemy.dialects.postgresql import UUID 
from application.extensions import db


class User(db.Model, UserMixin):
    __tablename__ = 'user'
    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name=db.Column(db.String, nullable=False)
    email = db.Column(db.String, unique = True, nullable = False)
    password = db.Column(db.String, nullable = False)
    active = db.Column(db.Boolean, default = True)
    fs_uniquifier = db.Column(db.String, unique = True, nullable = False)
    joined_at = db.Column(db.DateTime, default=db.func.current_timestamp())
    roles = db.Relationship('Role', backref = 'bearers', secondary='user_roles')
    google_id = db.Column(db.String(80), nullable=True)

class Role(db.Model, RoleMixin):
    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = db.Column(db.String, unique = True, nullable  = False)
    description = db.Column(db.String, nullable = False)

class UserRoles(db.Model):
    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = db.Column(UUID(as_uuid=True), db.ForeignKey('user.id'),nullable=False)
    role_id = db.Column(UUID(as_uuid=True), db.ForeignKey('role.id'),nullable=False)

