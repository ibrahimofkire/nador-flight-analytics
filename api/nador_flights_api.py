import logging
from fastapi import FastAPI
import pandas as pd
import os

# Configuration des logs
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Nador Airport Flight Analytics API")

GOLD_PATH = "data_lake/gold"

def load_gold():
    logger.info("Chargement des données Gold...")
    data = {}
    if os.path.exists(f"{GOLD_PATH}/daily_kpis.parquet"):
        data['daily_kpis'] = pd.read_parquet(f"{GOLD_PATH}/daily_kpis.parquet")
        logger.info("✓ daily_kpis.parquet chargé")
    if os.path.exists(f"{GOLD_PATH}/route_performance.parquet"):
        data['route_performance'] = pd.read_parquet(f"{GOLD_PATH}/route_performance.parquet")
        logger.info("✓ route_performance.parquet chargé")
    return data

cache = load_gold()

@app.get("/")
def root():
    logger.info("Requête GET /")
    return {"message": "Nador Flight Analytics API"}

@app.get("/health")
def health():
    logger.info("Requête GET /health")
    return {"status": "healthy"}

@app.get("/kpis/global")
def global_kpis():
    logger.info("Requête GET /kpis/global")
    df = cache.get('daily_kpis')
    if df is None:
        logger.error("Données non disponibles")
        return {"error": "No data"}
    return {
        "total_flights": int(df['total_flights'].sum()),
        "total_revenue": float(df['total_revenue'].sum()),
        "avg_delay": float(df['avg_delay'].mean())
    }

@app.get("/routes/top")
def top_routes(page: int = 1, limit: int = 10):
    logger.info(f"Requête GET /routes/top?page={page}&limit={limit}")
    df = cache.get('route_performance')
    if df is None:
        logger.error("Données non disponibles")
        return {"error": "No data"}
    
    start = (page - 1) * limit
    end = start + limit
    top = df.sort_values('total_flights', ascending=False)[start:end]
    
    return {
        "page": page,
        "limit": limit,
        "total": len(df),
        "data": top.to_dict(orient='records')
    }