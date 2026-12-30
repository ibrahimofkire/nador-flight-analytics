import pandas as pd
import os

os.makedirs('data_lake/silver', exist_ok=True)

def transform_to_silver():
    if not os.path.exists('data_lake/bronze/flights.parquet'):
        print("❌ Bronze non trouvé")
        return
    
    df = pd.read_parquet('data_lake/bronze/flights.parquet')
    print(f"✓ {len(df)} enregistrements")
    
    # les vols annulés gardent un retard vide : ils ne faussent pas les moyennes
    operated = df['cancelled'] == 0
    df.loc[operated, 'departure_delay_minutes'] = df.loc[operated, 'departure_delay_minutes'].fillna(0)
    df['estimated_revenue'] = df['price_eur'] * df['occupancy_rate'] / 100 * 150
    
    def delay_cat(delay):
        if delay == 0:
            return 'On Time'
        elif delay < 15:
            return 'Minor'
        elif delay < 60:
            return 'Moderate'
        else:
            return 'Major'
    
    df['delay_category'] = df['departure_delay_minutes'].apply(delay_cat)
    df.loc[~operated, 'delay_category'] = 'Cancelled'
    df['is_weekend'] = df['day_of_week'] >= 5
    df = df.drop_duplicates(subset=['flight_id'])
    
    df.to_parquet('data_lake/silver/flights.parquet', index=False)
    print(f"✅ Silver: {len(df)} enregistrements")

if __name__ == "__main__":
    transform_to_silver()