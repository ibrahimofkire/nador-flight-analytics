import random
import pandas as pd
from datetime import datetime, timedelta
from faker import Faker
import json
import numpy as np
import os

fake = Faker()
Faker.seed(42)
random.seed(42)
np.random.seed(42)

class FlightDataGenerator:
    def __init__(self, config_path='config/airports_morocco.json'):
        with open(config_path, 'r', encoding='utf-8') as f:
            self.config = json.load(f)
        self.routes = self.config['routes']
        self.airlines = [
            {"code": "AT", "name": "Royal Air Maroc", "base_delay": 15},
            {"code": "FR", "name": "Ryanair", "base_delay": 25},
            {"code": "TB", "name": "TUI fly", "base_delay": 20},
            {"code": "HV", "name": "Transavia", "base_delay": 18},
            {"code": "IB", "name": "Iberia", "base_delay": 12},
            {"code": "AF", "name": "Air France", "base_delay": 10},
            {"code": "KL", "name": "KLM", "base_delay": 11}
        ]
    
    def get_season(self, month):
        if month in [12, 1, 2]:
            return 'Winter'
        elif month in [3, 4, 5]:
            return 'Spring'
        elif month in [6, 7, 8]:
            return 'Summer'
        else:
            return 'Fall'
    
    def generate_flight(self, route, date, airline):
        hour = random.randint(6, 22)
        minute = random.choice([0, 15, 30, 45])
        scheduled_departure = datetime.combine(date, datetime.min.time()) + timedelta(hours=hour, minutes=minute)
        
        month = date.month
        if month in [12, 1, 2]:
            seasonal_factor = random.uniform(1.2, 2.0)
        elif month in [7, 8]:
            seasonal_factor = random.uniform(1.1, 1.5)
        else:
            seasonal_factor = random.uniform(0.8, 1.2)
        
        delay = int(airline['base_delay'] * seasonal_factor * (route['distance']/1000) * (1.3 if date.weekday()>=5 else 1.0) * np.random.lognormal(0, 0.5))
        delay = min(max(0, delay), 240)
        
        actual_departure = scheduled_departure + timedelta(minutes=delay)
        flight_time = int((route['distance'] / 800) * 60)
        scheduled_arrival = scheduled_departure + timedelta(minutes=flight_time)
        actual_arrival = actual_departure + timedelta(minutes=flight_time)
        arrival_delay = (actual_arrival - scheduled_arrival).total_seconds() / 60
        
        seasonal_multiplier = 1.5 if date.month in [7, 8, 12] else 1.0
        price = round(route['distance'] * 0.15 * seasonal_multiplier * random.uniform(0.8, 1.2), 2)
        occupancy = random.randint(60, 100) if delay < 60 else random.randint(40, 85)
        cancelled = 1 if (delay > 180 and random.random() < 0.1) else 0
        
        return {
            'flight_id': fake.uuid4(),
            'airline_code': airline['code'],
            'airline_name': airline['name'],
            'flight_number': f"{airline['code']}{random.randint(100, 999)}",
            'origin': route['origin'],
            'destination': route['dest'],
            'distance_km': route['distance'],
            'scheduled_departure': scheduled_departure.isoformat(),
            'actual_departure': actual_departure.isoformat() if not cancelled else None,
            'scheduled_arrival': scheduled_arrival.isoformat(),
            'actual_arrival': actual_arrival.isoformat() if not cancelled else None,
            'departure_delay_minutes': delay if not cancelled else None,
            'arrival_delay_minutes': arrival_delay if not cancelled else None,
            'price_eur': price,
            'occupancy_rate': occupancy if not cancelled else 0,
            'cancelled': cancelled,
            'date': date.isoformat(),
            'year': date.year,
            'month': date.month,
            'day': date.day,
            'day_of_week': date.weekday(),
            'season': self.get_season(date.month)
        }
    
    def generate_historical_data(self, start_year=2019, end_year=2024):
        all_flights = []
        os.makedirs('bronze_layer/data', exist_ok=True)
        
        for year in range(start_year, end_year + 1):
            year_flights = []
            for month in range(1, 13):
                # Calcul correct du nombre de jours dans le mois
                if month in [1, 3, 5, 7, 8, 10, 12]:
                    days_in_month = 31
                elif month in [4, 6, 9, 11]:
                    days_in_month = 30
                else:  # février
                    if (year % 4 == 0 and year % 100 != 0) or (year % 400 == 0):
                        days_in_month = 29
                    else:
                        days_in_month = 28
                
                for day in range(1, days_in_month + 1):
                    date = datetime(year, month, day)
                    for route in self.routes:
                        freq = route['frequency']
                        if date.weekday() == 6:
                            freq = max(1, freq // 2)
                        for _ in range(freq):
                            airline = random.choice(self.airlines)
                            flight = self.generate_flight(route, date, airline)
                            year_flights.append(flight)
                            all_flights.append(flight)
            
            year_df = pd.DataFrame(year_flights)
            if len(year_df) > 0:
                year_df.to_csv(f'bronze_layer/data/raw_flights_{year}.csv', index=False)
                print(f"✓ {len(year_df)} vols générés pour {year}")
        
        print(f"\n✅ Total: {len(all_flights)} vols générés ({start_year}-{end_year})")
        return pd.DataFrame(all_flights)

if __name__ == "__main__":
    generator = FlightDataGenerator()
    df = generator.generate_historical_data(2019, 2024)