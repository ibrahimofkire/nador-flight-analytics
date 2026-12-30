import pytest
from fastapi.testclient import TestClient
import sys
import os

# Ajoute le dossier parent au chemin Python
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from api.nador_flights_api import app

client = TestClient(app)

def test_root():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"message": "Nador Flight Analytics API"}

def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"

def test_pagination_invalide():
    assert client.get("/routes/top?page=0").status_code == 422
    assert client.get("/routes/top?limit=-1").status_code == 422
