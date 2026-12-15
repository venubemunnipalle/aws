import os
from pathlib import Path
from flask import Flask, g
from dotenv import load_dotenv
from .db import init_db, close_db
from .routes import bp

def create_app():
    load_dotenv()
    app=Flask(__name__)
    app.config.update(SECRET_KEY=os.getenv('FLASK_SECRET_KEY','dev-only-change-me'),
      DATABASE=os.getenv('DATABASE_PATH','instance/travelgo.sqlite3'),
      ENV=os.getenv('APP_ENV','development'), SESSION_COOKIE_HTTPONLY=True,
      SESSION_COOKIE_SAMESITE='Lax', SESSION_COOKIE_SECURE=os.getenv('APP_ENV')=='production',
      MAX_CONTENT_LENGTH=2*1024*1024)
    Path(app.config['DATABASE']).parent.mkdir(parents=True,exist_ok=True)
    app.teardown_appcontext(close_db)
    app.register_blueprint(bp)
    with app.app_context(): init_db()
    return app
