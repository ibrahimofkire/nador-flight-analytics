import pandas as pd
import os

os.makedirs('data_lake/gold', exist_ok=True)

def aggregate_to_gold():
    if not os.path.exists('data_lake/silver/flights.parquet'):
        print("❌ Silver non trouvé")
        return
    
    df = pd.read_parquet('data_lake/silver/flights.parquet')
    print(f"✓ {len(df)} enregistrements")
    
    # KPIs quotidiens
    daily = df.groupby(['year', 'month', 'day']).agg(
        total_flights=('flight_id', 'count'),
        operated_flights=('departure_delay_minutes', 'count'),
        total_revenue=('estimated_revenue', 'sum'),
        avg_delay=('departure_delay_minutes', 'mean')
    ).reset_index()
    daily['date'] = pd.to_datetime(daily[['year', 'month', 'day']])
    daily.to_parquet('data_lake/gold/daily_kpis.parquet', index=False)
    
    # Performance par route
    route = df[df['cancelled'] == 0].groupby(['origin', 'destination']).agg(
        total_flights=('flight_id', 'count'),
        avg_delay=('departure_delay_minutes', 'mean')
    ).reset_index()
    route.to_parquet('data_lake/gold/route_performance.parquet', index=False)
    
    print("✅ Gold layer créée")

if __name__ == "__main__":
    aggregate_to_gold()