from sqlalchemy.orm import Session
from models import EnergyData, DecisionWeights
from datetime import datetime, timedelta

def get_recent_usage(db: Session, hours=3):
    cutoff = datetime.utcnow() - timedelta(hours=hours)
    records = db.query(EnergyData).filter(EnergyData.timestamp >= cutoff).order_by(EnergyData.timestamp.asc()).all()
    return records

def predict_next_hour_load(db: Session):
    # Simple Moving Average of last 3 readings
    records = get_recent_usage(db, hours=3)
    if not records:
        return 0.0
    
    total = sum([r.energy_usage for r in records])
    return total / len(records)

def generate_recommendation(db: Session):
    # Get latest context
    latest = db.query(EnergyData).order_by(EnergyData.timestamp.desc()).first()
    if not latest:
        return None
    
    predicted_load = predict_next_hour_load(db)
    
    # Potential actions
    actions = {
        "shift_load": {"base_savings": 5.0, "condition": latest.tariff > 0.2 and latest.energy_usage > 10},
        "optimize_hvac": {"base_savings": 3.5, "condition": latest.temperature > 25},
        "reduce_lighting": {"base_savings": 1.0, "condition": latest.energy_usage > 5},
        "battery_discharge": {"base_savings": 8.0, "condition": latest.tariff > 0.3 and predicted_load > 15}
    }
    
    best_action = "do_nothing"
    max_score = 0
    expected_savings = 0.0
    
    for action_name, props in actions.items():
        if props["condition"]:
            # Check weight
            weight_entry = db.query(DecisionWeights).filter(DecisionWeights.action_name == action_name).first()
            weight = weight_entry.weight if weight_entry else 1.0
            
            # Score is base savings * learned weight
            score = props["base_savings"] * weight
            if score > max_score:
                max_score = score
                best_action = action_name
                expected_savings = props["base_savings"]
                
    # Confidence is roughly tied to the weight
    confidence = 0.5
    weight_entry = db.query(DecisionWeights).filter(DecisionWeights.action_name == best_action).first()
    if weight_entry:
        # Normalize somewhat around 1.0
        confidence = min(0.99, max(0.1, weight_entry.weight / 1.5))
        
    return {
        "recommended_action": best_action,
        "expected_savings": expected_savings,
        "confidence_score": confidence,
        "context": {
            "temperature": latest.temperature,
            "tariff": latest.tariff,
            "energy_usage": latest.energy_usage,
            "predicted_load": predicted_load
        }
    }
