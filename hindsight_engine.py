from sqlalchemy.orm import Session
from models import HindsightMemory, DecisionWeights
import math

def evaluate_outcome(db: Session, action: str, context: dict, predicted: float, actual: float):
    # Calculate score. 
    # If predicted is 0 or negative (edge cases), handle gracefully.
    if predicted <= 0 and actual > 0:
        score = 1.5 # Good surprise
    elif predicted <= 0 and actual <= 0:
        score = 1.0 # Neutral
    else:
        # Prevent division by zero and cap extreme values
        raw_ratio = actual / max(predicted, 0.01)
        score = max(0.0, min(2.0, raw_ratio)) # Cap between 0 and 2
    
    # Store outcome in memory
    memory_entry = HindsightMemory(
        context=context,
        action_taken=action,
        predicted_savings=predicted,
        actual_savings=actual,
        success_score=score,
        feedback=f"Achieved {actual} vs {predicted} expected."
    )
    db.add(memory_entry)
    
    # Update decision weights
    weight_entry = db.query(DecisionWeights).filter(DecisionWeights.action_name == action).first()
    if not weight_entry:
        weight_entry = DecisionWeights(action_name=action, weight=1.0, attempts=0, successes=0)
        db.add(weight_entry)
    
    # Simple learning rate update: old_weight * 0.8 + score * 0.2
    learning_rate = 0.2
    current_weight = weight_entry.weight if weight_entry.weight is not None else 1.0
    weight_entry.weight = (current_weight * (1 - learning_rate)) + (score * learning_rate)
    weight_entry.attempts = (weight_entry.attempts or 0) + 1
    if score >= 0.8: # Consider 80% of expected as a success
        weight_entry.successes = (weight_entry.successes or 0) + 1
        
    db.commit()
    return score
