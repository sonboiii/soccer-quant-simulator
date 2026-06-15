from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import numpy as np

app = FastAPI(title="Soccer Quant Simulator API")

# Enable CORS so your React web app or mobile app can safely call it
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def read_root():
    return {"status": "online", "engine": "Poisson/Monte Carlo Simulator"}

@app.get("/api/simulate")
def simulate_match(home_xg: float = 1.5, away_xg: float = 1.0, sims: int = 10000):
    """Quick baseline simulation endpoint using a standard Poisson model"""
    home_goals = np.random.poisson(home_xg, sims)
    away_goals = np.random.poisson(away_xg, sims)
    
    home_wins = int(np.sum(home_goals > away_goals))
    away_wins = int(np.sum(away_goals > home_goals))
    draws = int(np.sum(home_goals == away_goals))
    
    return {
        "simulation_count": sims,
        "probabilities": {
            "home_win_pct": round((home_wins / sims) * 100, 2),
            "away_win_pct": round((away_wins / sims) * 100, 2),
            "draw_pct": round((draws / sims) * 100, 2)
        }
    }