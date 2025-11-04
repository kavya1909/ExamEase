import os
from flask import Flask
from flask_pymongo import PyMongo
from flask_login import LoginManager
from dotenv import load_dotenv

# --- Load .env file ---
load_dotenv()

# --- Initialize extensions (without app yet) ---
mongo = PyMongo()
login_manager = LoginManager()
login_manager.login_view = "auth.login"

def create_app():
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_mapping(
        SECRET_KEY=os.environ.get("SECRET_KEY", "dev-secret-key"),
        MONGO_URI=os.environ.get("MONGO_URI", "mongodb://localhost:27017/question_paper_db"),
        UPLOAD_FOLDER=os.path.join(app.root_path, "static", "uploads")
    )

    # Ensure folders exist
    os.makedirs(app.instance_path, exist_ok=True)
    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

    # ✅ Initialize Mongo before using app_context
    mongo.init_app(app)
    login_manager.init_app(app)

    # Register blueprints
    from .auth import auth_bp
    from .main import main_bp
    app.register_blueprint(auth_bp)
    app.register_blueprint(main_bp)

    # ✅ Now that mongo is initialized, safely seed inside app context
    with app.app_context():
        from .models import seed_sample_data
        print("DEBUG Mongo client:", mongo.cx)
        print("DEBUG Mongo db:", mongo.db)

        seed_sample_data()

    return app
