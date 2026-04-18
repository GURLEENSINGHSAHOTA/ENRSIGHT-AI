from sqlalchemy import Column, Integer, String, Float, DateTime, JSON
from datetime import datetime
from database import Base

class EnergyData(Base):
    __tablename__ = "energy_data"

    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    energy_usage = Column(Float)
    temperature = Column(Float)
    tariff = Column(Float)

class HindsightMemory(Base):
    __tablename__ = "hindsight_memory"

    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, default=datetime.utcnow)
    context = Column(JSON) # Stores state at decision time
    action_taken = Column(String, index=True)
    predicted_savings = Column(Float)
    actual_savings = Column(Float, nullable=True)
    success_score = Column(Float, nullable=True)
    feedback = Column(String, nullable=True)

class DecisionWeights(Base):
    __tablename__ = "decision_weights"

    id = Column(Integer, primary_key=True, index=True)
    action_name = Column(String, unique=True, index=True)
    weight = Column(Float, default=1.0)
    successes = Column(Integer, default=0)
    attempts = Column(Integer, default=0)
