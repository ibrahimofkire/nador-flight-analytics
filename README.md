# 🛫 Nador Airport Flight Analytics API

API REST d'analyse des vols au départ de l'aéroport de Nador (NDR), Maroc, construite avec FastAPI et pandas.

> Les données sont **synthétiques** (générées avec Faker, 2019-2024) et ne représentent pas le trafic réel.

## Architecture

| Couche | Format | Contenu |
|---|---|---|
| Bronze | CSV puis Parquet | Données brutes réunies |
| Silver | Parquet | Données nettoyées et enrichies |
| Gold | Parquet | Indicateurs quotidiens et par route |

## Installation

```bash
git clone https://github.com/ibrahimofkire/nador-flight-analytics.git
cd nador-flight-analytics
pip install -r requirements.txt
```

`requirements.txt` vise Python 3.9. Avec Python 3.13 :

```bash
pip install fastapi uvicorn pandas numpy pyarrow faker httpx pytest
```

## Exécution

```bash
python bronze_layer/ingest_to_bronze.py
python silver_layer/transform_to_silver.py
python gold_layer/aggregate_to_gold.py
python -m uvicorn api.nador_flights_api:app --reload
```

Les CSV sont fournis. `python data_generation/generate_flights.py` permet de les régénérer (les fichiers existants sont remplacés).

Documentation interactive : http://localhost:8000/docs

## Endpoints

| Méthode | Endpoint | Description |
|---|---|---|
| GET | `/` | Accueil |
| GET | `/health` | État de l'API |
| GET | `/kpis/global` | Nombre de vols, revenu estimé, retard moyen (min) |
| GET | `/routes/top?page=1&limit=10` | Routes les plus fréquentées |

`page` doit être supérieur ou égal à 1 et `limit` compris entre 1 et 100. Sinon l'API répond `422`. Si les données sont absentes, elle répond `503`.

## Règles de calcul

- Les vols annulés sont exclus du retard moyen.
- Le total global des vols inclut les vols annulés ; le classement des routes les exclut.
- Le revenu est une estimation fondée sur 150 sièges par vol.

## Tests

```bash
python -m pytest tests -v
```

## Docker

```bash
docker build -t nador-flights .
docker run -p 8000:8000 nador-flights
```

## Auteur

Ibrahim OFKIRE
