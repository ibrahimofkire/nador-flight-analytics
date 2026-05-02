import pandas as pd
import glob
import os

os.makedirs('data_lake/bronze', exist_ok=True)

def ingest_bronze():
    all_files = glob.glob('bronze_layer/data/raw_*.csv')
    
    if not all_files:
        print("❌ Aucun fichier CSV trouvé")
        return
    
    df_list = []
    for file in all_files:
        df = pd.read_csv(file)
        df_list.append(df)
        print(f"✓ Chargé {file}")
    
    df_bronze = pd.concat(df_list, ignore_index=True)
    df_bronze.to_parquet('data_lake/bronze/flights.parquet', index=False)
    
    print(f"✅ Bronze: {len(df_bronze)} enregistrements")

if __name__ == "__main__":
    ingest_bronze()