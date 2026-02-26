from app.models.roi_analysis import ROIAnalysis
from app.extensions import db
from app.services.alert_service import create_alert


def calculate_and_store_roi(user_id, prediction):
    total_investment = (
        prediction.rd_spend +
        prediction.administration +
        prediction.marketing_spend
    )

    # Prevent division by zero
    if total_investment == 0:
        roi_percentage = 0
    else:
        roi_percentage = (prediction.predicted_profit / total_investment) * 100


    roi = ROIAnalysis(
        user_id=user_id,
        prediction_id=prediction.id,
        total_investment=total_investment,
        predicted_profit=prediction.predicted_profit,
        roi_percentage=roi_percentage
    )

    db.session.add(roi)
    db.session.commit()

    # 🔔 LOW ROI ALERT LOGIC
    if roi_percentage < 1.0:
        create_alert(
            user_id=user_id,
            prediction_id=prediction.id,
            alert_type="roi",
            message="Low ROI detected. This investment may not be profitable.",
            severity="high"
        )

    return roi
