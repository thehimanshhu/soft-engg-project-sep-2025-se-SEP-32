from flask import current_app as app
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import text
from .models import db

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
    
