import requests
import time
import random
from datetime import datetime, timedelta

API_URL = "http://localhost:8000"

def simulate_data(hours=24):
    print("Starting simulation...")
    base_time = datetime.utcnow() - timedelta(hours=hours)
    
    for i in range(hours):
        current_time = base_time + timedelta(hours=i)
        
        # Base load pattern (diurnal curve)
        hour_of_day = current_time.hour
        if 9 <= hour_of_day <= 17:
            base_usage = 12.0 # High daytime usage
            tariff = 0.35 # Peak tariff
        else:
            base_usage = 4.0 # Low night usage
            tariff = 0.15 # Off-peak tariff
            
        # Add random noise/peaks
        usage = base_usage + random.uniform(-2, 5)
        temperature = 20.0 + random.uniform(-5, 15)
        
        if hour_of_day == 14 and random.random() > 0.5:
            # Random peak
            usage += 10.0
            
        data = {
            "energy_usage": usage,
            "time": current_time.isoformat(),
            "temperature": temperature,
            "tariff": tariff
        }
        
        try:
            requests.post(f"{API_URL}/ingest-data", json=data)
            print(f"Ingested: Usage={usage:.1f}, Temp={temperature:.1f}, Tariff={tariff:.2f}")
        except Exception as e:
            print(f"Failed to ingest: {e}")
            
        # Small delay just to not overwhelm instantly, though it's local
        time.sleep(0.05)

if __name__ == "__main__":
    simulate_data(48) # Simulate 48 hours of past data
