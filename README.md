# 🛫 Nador Airport Flight Analytics API

## 📊 Description
API REST pour l'analyse des vols de l'aéroport international de Nador (NDR), Maroc.

## 🏗️ Architecture
- **Bronze** : Données brutes (CSV)
- **Silver** : Données nettoyées (Parquet)
- **Gold** : Agrégations analytiques

## 🚀 Installation

```bash
git clone https://github.com/ibrahimofkire/nador-flight-analytics.git
cd nador-flight-analytics
pip install -r requirements.txt
python data_generation/generate_flights.py
python bronze_layer/ingest_to_bronze.py
python silver_layer/transform_to_silver.py
python gold_layer/aggregate_to_gold.py
uvicorn api.nador_flights_api:app --reload
📚 Documentation API
http://localhost:8000/docs

📊 Endpoints
Méthode	Endpoint	Description
GET	/	Accueil
GET	/health	Vérification
GET	/kpis/global	KPIs globaux
GET	/routes/top	Routes fréquentées
👨‍💻 Auteur
[Ibrahim OFKIRE]