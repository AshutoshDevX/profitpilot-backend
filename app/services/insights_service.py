from app.extensions import db
from app.models import User, UserProfile, Prediction

# Industry benchmark data (typical budget allocation percentages)
INDUSTRY_BENCHMARKS = {
    "Technology": {"rd_ratio": 0.45, "marketing_ratio": 0.30, "admin_ratio": 0.25},
    "Healthcare": {"rd_ratio": 0.35, "marketing_ratio": 0.25, "admin_ratio": 0.40},
    "Finance": {"rd_ratio": 0.20, "marketing_ratio": 0.35, "admin_ratio": 0.45},
    "Retail": {"rd_ratio": 0.15, "marketing_ratio": 0.50, "admin_ratio": 0.35},
    "Manufacturing": {"rd_ratio": 0.25, "marketing_ratio": 0.20, "admin_ratio": 0.55},
    "default": {"rd_ratio": 0.30, "marketing_ratio": 0.35, "admin_ratio": 0.35}
}

# Stage-based recommendations
STAGE_RECOMMENDATIONS = {
    "Seed": [
        "Focus heavily on R&D to build a strong product foundation",
        "Keep administrative costs minimal - lean operations",
        "Consider targeted marketing over broad campaigns"
    ],
    "Series A": [
        "Balance R&D investment with market expansion",
        "Start building proper administrative infrastructure",
        "Invest in marketing to establish market presence"
    ],
    "Series B": [
        "Scale successful marketing channels",
        "Optimize operations for efficiency",
        "Consider diversifying R&D into new product lines"
    ],
    "Growth": [
        "Focus on operational efficiency and margins",
        "Maintain competitive R&D investment",
        "Maximize marketing ROI on proven channels"
    ],
    "default": [
        "Analyze your spending patterns for optimization opportunities",
        "Consider your industry benchmarks when allocating budget",
        "Track ROI consistently to identify high-performing investments"
    ]
}


def get_user_insights(user_id):
    """
    Generate personalized insights based on user profile and prediction history.
    
    Args:
        user_id: The user's ID
    
    Returns:
        Dictionary containing insights, recommendations, and comparisons
    """
    user = User.query.get(user_id)
    profile = UserProfile.query.filter_by(user_id=user_id).first()
    predictions = Prediction.query.filter_by(user_id=user_id).all()
    
    # Get industry and stage
    industry = profile.industry_type if profile and profile.industry_type else "default"
    stage = profile.company_stage if profile and profile.company_stage else "default"
    
    # Get benchmarks
    benchmarks = INDUSTRY_BENCHMARKS.get(industry, INDUSTRY_BENCHMARKS["default"])
    stage_tips = STAGE_RECOMMENDATIONS.get(stage, STAGE_RECOMMENDATIONS["default"])
    
    # Calculate user's actual ratios from predictions
    user_ratios = calculate_user_ratios(predictions)
    
    # Generate comparison insights
    comparison = generate_comparison(user_ratios, benchmarks, industry)
    
    # Generate performance insights
    performance = analyze_performance(predictions)
    
    # Build recommendations
    recommendations = generate_recommendations(user_ratios, benchmarks, stage_tips, performance)
    
    return {
        "user_name": user.name if user else "User",
        "company_name": profile.company_name if profile else None,
        "industry": industry if industry != "default" else None,
        "stage": stage if stage != "default" else None,
        "user_ratios": user_ratios,
        "industry_benchmarks": benchmarks,
        "comparison": comparison,
        "performance": performance,
        "recommendations": recommendations,
        "profile_complete": bool(profile and profile.industry_type and profile.company_stage)
    }


def calculate_user_ratios(predictions):
    """Calculate user's average budget allocation ratios from prediction history."""
    if not predictions:
        return {"rd_ratio": 0, "marketing_ratio": 0, "admin_ratio": 0, "has_data": False}
    
    total_rd = sum(p.rd_spend for p in predictions)
    total_marketing = sum(p.marketing_spend for p in predictions)
    total_admin = sum(p.administration for p in predictions)
    total_spend = total_rd + total_marketing + total_admin
    
    if total_spend == 0:
        return {"rd_ratio": 0, "marketing_ratio": 0, "admin_ratio": 0, "has_data": False}
    
    return {
        "rd_ratio": round(total_rd / total_spend, 2),
        "marketing_ratio": round(total_marketing / total_spend, 2),
        "admin_ratio": round(total_admin / total_spend, 2),
        "has_data": True
    }


def generate_comparison(user_ratios, benchmarks, industry):
    """Generate comparison between user ratios and industry benchmarks."""
    if not user_ratios.get("has_data"):
        return []
    
    comparisons = []
    
    # R&D comparison
    rd_diff = user_ratios["rd_ratio"] - benchmarks["rd_ratio"]
    if abs(rd_diff) > 0.05:
        if rd_diff > 0:
            comparisons.append({
                "category": "R&D Spend",
                "status": "above",
                "difference": f"+{rd_diff*100:.0f}%",
                "message": f"Your R&D allocation is {abs(rd_diff)*100:.0f}% above {industry} industry average"
            })
        else:
            comparisons.append({
                "category": "R&D Spend",
                "status": "below",
                "difference": f"{rd_diff*100:.0f}%",
                "message": f"Your R&D allocation is {abs(rd_diff)*100:.0f}% below {industry} industry average"
            })
    
    # Marketing comparison
    mkt_diff = user_ratios["marketing_ratio"] - benchmarks["marketing_ratio"]
    if abs(mkt_diff) > 0.05:
        if mkt_diff > 0:
            comparisons.append({
                "category": "Marketing Spend",
                "status": "above",
                "difference": f"+{mkt_diff*100:.0f}%",
                "message": f"Your marketing allocation is {abs(mkt_diff)*100:.0f}% above {industry} industry average"
            })
        else:
            comparisons.append({
                "category": "Marketing Spend",
                "status": "below",
                "difference": f"{mkt_diff*100:.0f}%",
                "message": f"Your marketing allocation is {abs(mkt_diff)*100:.0f}% below {industry} industry average"
            })
    
    # Admin comparison
    admin_diff = user_ratios["admin_ratio"] - benchmarks["admin_ratio"]
    if abs(admin_diff) > 0.05:
        if admin_diff > 0:
            comparisons.append({
                "category": "Administration",
                "status": "above",
                "difference": f"+{admin_diff*100:.0f}%",
                "message": f"Your admin costs are {abs(admin_diff)*100:.0f}% above {industry} industry average"
            })
        else:
            comparisons.append({
                "category": "Administration",
                "status": "below",
                "difference": f"{admin_diff*100:.0f}%",
                "message": f"Your admin costs are {abs(admin_diff)*100:.0f}% below {industry} industry average"
            })
    
    return comparisons


def analyze_performance(predictions):
    """Analyze prediction history performance."""
    if not predictions:
        return {
            "total_predictions": 0,
            "avg_profit": 0,
            "avg_roi": 0,
            "best_prediction": None,
            "trend": "neutral"
        }
    
    total_predictions = len(predictions)
    total_profit = sum(p.predicted_profit for p in predictions)
    avg_profit = total_profit / total_predictions
    
    # Calculate average ROI
    total_roi = 0
    for p in predictions:
        investment = p.rd_spend + p.administration + p.marketing_spend
        if investment > 0:
            total_roi += (p.predicted_profit / investment * 100)
    avg_roi = total_roi / total_predictions if total_predictions > 0 else 0
    
    # Find best prediction
    best = max(predictions, key=lambda p: p.predicted_profit)
    best_prediction = {
        "profit": round(best.predicted_profit, 2),
        "model": best.model_name,
        "date": best.created_at.strftime("%Y-%m-%d") if best.created_at else "N/A"
    }
    
    # Determine trend (compare recent vs older predictions)
    if total_predictions >= 4:
        recent = predictions[:total_predictions//2]
        older = predictions[total_predictions//2:]
        recent_avg = sum(p.predicted_profit for p in recent) / len(recent)
        older_avg = sum(p.predicted_profit for p in older) / len(older)
        trend = "improving" if recent_avg > older_avg else "declining" if recent_avg < older_avg else "stable"
    else:
        trend = "insufficient_data"
    
    return {
        "total_predictions": total_predictions,
        "avg_profit": round(avg_profit, 2),
        "avg_roi": round(avg_roi, 2),
        "best_prediction": best_prediction,
        "trend": trend
    }


def generate_recommendations(user_ratios, benchmarks, stage_tips, performance):
    """Generate personalized recommendations."""
    recommendations = []
    
    # Add stage-specific tips
    for tip in stage_tips[:2]:  # Limit to 2 stage tips
        recommendations.append({
            "type": "stage",
            "icon": "💡",
            "title": "Stage Insight",
            "message": tip
        })
    
    # Add ratio-based recommendations
    if user_ratios.get("has_data"):
        if user_ratios["rd_ratio"] < benchmarks["rd_ratio"] - 0.1:
            recommendations.append({
                "type": "action",
                "icon": "🔬",
                "title": "Increase R&D Investment",
                "message": "Consider allocating more budget to R&D. Innovation drives long-term profitability."
            })
        
        if user_ratios["admin_ratio"] > benchmarks["admin_ratio"] + 0.1:
            recommendations.append({
                "type": "warning",
                "icon": "⚠️",
                "title": "High Administrative Costs",
                "message": "Your admin costs are above industry average. Look for operational efficiencies."
            })
    
    # Add performance-based recommendations
    if performance["trend"] == "declining":
        recommendations.append({
            "type": "alert",
            "icon": "📉",
            "title": "Declining Performance Trend",
            "message": "Your recent predictions show lower profits. Review your budget allocation strategy."
        })
    elif performance["trend"] == "improving":
        recommendations.append({
            "type": "success",
            "icon": "📈",
            "title": "Improving Performance",
            "message": "Great job! Your predictions are trending upward. Keep optimizing!"
        })
    
    # Add ROI recommendation
    if performance["avg_roi"] < 50:
        recommendations.append({
            "type": "action",
            "icon": "💰",
            "title": "Low Average ROI",
            "message": "Your average ROI is below 50%. Focus on high-return investments."
        })
    
    return recommendations
