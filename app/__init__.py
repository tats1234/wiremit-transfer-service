import os
from flask import Flask, jsonify, render_template
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

db = SQLAlchemy()

def create_app(test_config=None):
    app = Flask(__name__)
    database_url = os.getenv("DATABASE_URL", "sqlite:///wiremit.db")
    app.config.update(
        SQLALCHEMY_DATABASE_URI=database_url,
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
        JSON_SORT_KEYS=False,
    )
    if test_config:
        app.config.update(test_config)
    db.init_app(app)

    from . import models  # Register models before creating tables.
    from .routes import api
    app.register_blueprint(api)

    @app.get("/")
    def dashboard():
        return render_template("index.html")

    @app.get("/health")
    def health():
        try:
            db.session.execute(text("SELECT 1"))
            return jsonify(status="ok")
        except SQLAlchemyError:
            db.session.rollback()
            return jsonify(status="error", message="Database unavailable"), 503

    with app.app_context():
        db.create_all()
        if app.config.get("SEED_DATABASE", os.getenv("SEED_DATABASE", "true").lower() == "true"):
            from .seed import seed_database
            seed_database()
    return app
