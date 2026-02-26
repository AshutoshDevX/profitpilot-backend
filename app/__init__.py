from dotenv import load_dotenv
import os

load_dotenv()

from flask import Flask
from flask_cors import CORS
from config import Config
from app.extensions import db, jwt
from app.routes.auth_routes import auth_bp
from app.routes.prediction_routes import prediction_bp
from app.routes.prediction_history_routes import history_bp
from app.routes.prediction_analytics_routes import analytics_bp
from app.routes.metrics_routes import metrics_bp
from app.routes.feature_importance_routes import feature_bp
from app.routes.user_profile_routes import profile_bp
from app.routes.roi_routes import roi_bp
from app.routes.alerts_routes import alerts_bp
from app.routes.budget_routes import budget_bp
from app.routes.insights_routes import insights_bp
from app.routes.export_routes import export_bp

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    CORS(
        app,
        resources={r"/api/*": {
            "origins": [
                "http://localhost:5173",   # Vite dev
                "http://localhost:3000",   # CRA dev
                "https://profitpilot-frontend.onrender.com"
            ]
        }},
        supports_credentials=True
    )
    db.init_app(app)
    jwt.init_app(app)

    app.register_blueprint(auth_bp)
    app.register_blueprint(prediction_bp)
    app.register_blueprint(history_bp)
    app.register_blueprint(analytics_bp)
    app.register_blueprint(metrics_bp, url_prefix="/api")
    app.register_blueprint(feature_bp, url_prefix="/api")
    app.register_blueprint(profile_bp, url_prefix="/api")
    app.register_blueprint(roi_bp)
    app.register_blueprint(alerts_bp)
    app.register_blueprint(budget_bp)
    app.register_blueprint(insights_bp)
    app.register_blueprint(export_bp)

    @app.route("/api/health")
    def health():
        return {"status": "Backend running"}

    return app
