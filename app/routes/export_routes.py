from flask import Blueprint, jsonify, Response
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.extensions import db
from app.models import Prediction, User
import csv
import io
from datetime import datetime

export_bp = Blueprint("export", __name__,url_prefix="/api")
        


@export_bp.route("export/csv", methods=["GET"])
@jwt_required()
def export_csv():
    """
    Export user's prediction history as a CSV file download.
    """
    user_id = get_jwt_identity()
    
    # Fetch all predictions for user
    predictions = Prediction.query.filter_by(user_id=user_id)\
        .order_by(Prediction.created_at.desc()).all()
    
    # Create CSV in memory
    output = io.StringIO()
    writer = csv.writer(output)
    
    # Write header
    writer.writerow([
        "Date", "R&D Spend", "Administration", "Marketing Spend",
        "State", "Model Used", "Predicted Profit", "Total Investment", "ROI %"
    ])
    
    # Write data rows
    for p in predictions:
        total_investment = p.rd_spend + p.administration + p.marketing_spend
        roi = (p.predicted_profit / total_investment * 100) if total_investment > 0 else 0
        
        writer.writerow([
            p.created_at.strftime("%d/%m/%Y") if p.created_at else "N/A",
            f"{p.rd_spend:.2f}",
            f"{p.administration:.2f}",
            f"{p.marketing_spend:.2f}",
            p.state,
            p.model_name,
            f"{p.predicted_profit:.2f}",
            f"{total_investment:.2f}",
            f"{roi:.2f}"
        ])
    
    # Create response with CSV file
    output.seek(0)
    filename = f"profitpilot_predictions_{datetime.now().strftime('%Y%m%d')}.csv"
    
    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )


@export_bp.route("export/summary", methods=["GET"])
@jwt_required()
def export_summary():
    """
    Get summary statistics for export preview.
    """
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    
    predictions = Prediction.query.filter_by(user_id=user_id).all()
    
    if not predictions:
        return jsonify({
            "total_predictions": 0,
            "total_investment": 0,
            "total_predicted_profit": 0,
            "average_roi": 0,
            "best_model": "N/A",
            "date_range": {"from": None, "to": None}
        }), 200
    
    # Calculate statistics
    total_investment = sum(p.rd_spend + p.administration + p.marketing_spend for p in predictions)
    total_profit = sum(p.predicted_profit for p in predictions)
    avg_roi = (total_profit / total_investment * 100) if total_investment > 0 else 0
    
    # Find most used model
    model_counts = {}
    for p in predictions:
        model_counts[p.model_name] = model_counts.get(p.model_name, 0) + 1
    best_model = max(model_counts, key=model_counts.get) if model_counts else "N/A"
    
    # Date range
    dates = [p.created_at for p in predictions if p.created_at]
    date_from = min(dates).strftime("%Y-%m-%d") if dates else None
    date_to = max(dates).strftime("%Y-%m-%d") if dates else None
    
    return jsonify({
        "user_name": user.name if user else "User",
        "total_predictions": len(predictions),
        "total_investment": round(total_investment, 2),
        "total_predicted_profit": round(total_profit, 2),
        "average_roi": round(avg_roi, 2),
        "most_used_model": best_model,
        "date_range": {"from": date_from, "to": date_to}
    }), 200
