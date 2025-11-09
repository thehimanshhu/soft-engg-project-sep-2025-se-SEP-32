from flask import current_app as app, url_for, session, jsonify, request
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import text
from .models import db, User, Role
from application.config import LocalDevelopmentConfig
from authlib.integrations.flask_client import OAuth
from flask_security.utils import hash_password,verify_password
from flask_security import login_user
from flasgger import swag_from


oauth = OAuth(app)
google = oauth.register(
name='google',
client_id = LocalDevelopmentConfig.GOOGLE_CLIENT_ID,
client_secret=LocalDevelopmentConfig.GOOGLE_CLIENT_SECRET,
server_metadata_url="https://accounts.google.com/.well-known/openid-configuration",
client_kwargs={"scope": "openid email profile"}
)


def register_routes(app, datastore):
    oauth.init_app(app)

    @app.route('/ping')
    def ping():
        return "Pong!"


    @app.route('/test-db')
    def test_db():
        try:
            db.session.execute(text('SELECT 1'))
            return "Database connection successful!"
        except Exception as e:
            return f"Database connection failed: {e}"

    @app.route('/login/google/<role>')
    def google_login(role):
        allowed_roles = ["hr", "applicant", "support"]
        if role not in allowed_roles:
            return jsonify({"error": "Invalid role"}), 400
        session["role"] = role
        redirect_uri = url_for('google_callback', _external=True)
        return google.authorize_redirect(redirect_uri)

    @app.route('/login/google/authorized')
    def google_callback():
        token = google.authorize_access_token()
        user_info = google.userinfo()
        role_name = session.pop("role", "hr")
        print(token)
        print(user_info)
        print(role_name)
        user = User.query.filter_by(email=user_info["email"]).first()
        role = Role.query.filter_by(name=role_name).first()
        if not user:
            user = datastore.create_user(
                    email=user_info["email"],
                    name=user_info.get("name"),
                    google_id=user_info["sub"],
                    password=hash_password("google-oauth"),
                    active=True,
                )
        user.roles.append(role)
        db.session.add(user)
        db.session.commit()
        login_user(user)
        token = user.get_auth_token()

        return jsonify({
                "message": "Google login successful",
                "token": token,
                "user": {
                    "id": user.id,
                    "name": user.name,
                    "email": user.email,
                    "roles" : [r.name for r in user.roles]
                }
            }), 200

    @app.route("/api/login", methods=["POST"])
    @swag_from("swagger_specs/login.yml")
    def api_login():
        
        req = request.get_json()
        print(req)
        email = req.get("email")
        password = req.get("password")
        user = User.query.filter_by(email=email).first()
        if not user:
            return jsonify({"error": "User not found"}), 404
        if not verify_password(password, user.password):
            return jsonify({"error": "Invalid password"}), 401
        login_user(user)
        token = user.get_auth_token()
        return jsonify({
                "message": "Login successful",
                "token": token,
                "user": {
                    "id": user.id,
                    "name": user.name,
                    "email": user.email,
                    "roles": [r.name for r in user.roles]
                }
            }), 200


    @app.route("/api/register", methods=["POST"])
    @swag_from("swagger_specs/register.yml")
    def register_user():
        user_data = request.get_json()
        email = user_data.get("email")
        password = user_data.get("password")
        name = user_data.get("name")
        role_name = user_data.get("role", "hr")
        if not email or not password:
            return jsonify({"error": "Email and password are required"}), 400

        if datastore.find_user(email=email):
            return jsonify({"error": "User already exists"}), 409
        role = Role.query.filter_by(name=role_name).first()
        user = datastore.create_user(
            email=email,
            password=hash_password(password),
            name=name,
            active=True,
        )
        user.roles.append(role)
        db.session.commit()
        return jsonify({
            "message": "Registration successful",
            "user": {
                "id": user.id,
                "name": user.name,
                "email": user.email,
                "roles": [r.name for r in user.roles],
            }
        }), 201