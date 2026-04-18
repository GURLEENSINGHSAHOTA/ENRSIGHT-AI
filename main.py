from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List

import models
import schemas
from database import engine, get_db
from hindsight_engine import evaluate_outcome
from decision_engine import generate_recommendation

# Create database tables
models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="EnerSight AI", description="Energy Optimization AI Agent")

# Allow CORS for React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In production, restrict this
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/ingest-data")
def ingest_data(request: schemas.IngestRequest, db: Session = Depends(get_db)):
    data = models.EnergyData(
        timestamp=request.time,
        energy_usage=request.energy_usage,
        temperature=request.temperature,
        tariff=request.tariff
    )
    db.add(data)
    db.commit()
    return {"message": "Data ingested successfully"}

@app.get("/get-recommendation", response_model=schemas.RecommendationResponse)
def get_recommendation(db: Session = Depends(get_db)):
    rec = generate_recommendation(db)
    if not rec:
        raise HTTPException(status_code=404, detail="No context available. Please ingest data first.")
    return rec

@app.post("/submit-outcome")
def submit_outcome(request: schemas.OutcomeRequest, db: Session = Depends(get_db)):
    score = evaluate_outcome(
        db=db,
        action=request.action_taken,
        context=request.context,
        predicted=request.predicted_savings,
        actual=request.actual_savings
    )
    return {"message": "Outcome evaluated and memory updated", "score": score}

@app.get("/history", response_model=List[schemas.HindsightMemoryResponse])
def get_history(db: Session = Depends(get_db)):
    records = db.query(models.HindsightMemory).order_by(models.HindsightMemory.timestamp.desc()).limit(50).all()
    return records

@app.get("/usage-data")
def get_usage_data(db: Session = Depends(get_db)):
    records = db.query(models.EnergyData).order_by(models.EnergyData.timestamp.asc()).limit(100).all()
    return [
        {
            "timestamp": r.timestamp.isoformat(),
            "energy_usage": r.energy_usage,
            "tariff": r.tariff
        }
        for r in records
    ]
