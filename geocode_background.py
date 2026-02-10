
import pandas as pd
import requests
import time
import json
import os
import re

# File paths
INPUT_FILE = '260207_Crime-Map.csv'
OUTPUT_FILE = '260207_Crime-Map_Geocoded.csv'
CACHE_FILE = 'location_cache.json'

# Agency to City mapping
AGENCY_MAP = {
    'Carlsbad Police': 'Carlsbad, CA',
    'Vista Sheriff': 'Vista, CA',
    'Oceanside Police': 'Oceanside, CA',
    'Escondido Police': 'Escondido, CA',
    'San Marcos Sheriff': 'San Marcos, CA',
    'San Diego County Sheriff': 'San Diego County, CA',
    'San Diego Police': 'San Diego, CA',
    'Encinitas Sheriff': 'Encinitas, CA'
}

def load_cache():
    if os.path.exists(CACHE_FILE):
        with open(CACHE_FILE, 'r') as f:
            return json.load(f)
    return {}

def save_cache(cache):
    with open(CACHE_FILE, 'w') as f:
        json.dump(cache, f, indent=2)

def clean_address(location, agency):
    # Remove "BLOCK"
    addr = re.sub(r'\s+BLOCK\s+', ' ', location, flags=re.IGNORECASE)
    
    # Get city
    city = AGENCY_MAP.get(agency, 'San Diego County, CA')
    
    # Construct full address
    full_address = f"{addr}, {city}"
    return full_address

def geocode(address, cache):
    if address in cache:
        return cache[address]
    
    url = "https://nominatim.openstreetmap.org/search"
    params = {
        'q': address,
        'format': 'json',
        'limit': 1
    }
    headers = {
        'User-Agent': 'GeminiCLI_GeocodeAgent/1.0 (nicolasdonatelli@gmail.com)' 
    }
    
    try:
        response = requests.get(url, params=params, headers=headers)
        response.raise_for_status()
        data = response.json()
        
        if data:
            lat = data[0]['lat']
            lon = data[0]['lon']
            result = {'lat': lat, 'lon': lon}
        else:
            result = {'lat': None, 'lon': None}
            
        cache[address] = result
        time.sleep(1.1) # Rate limit 1 request per second
        return result
        
    except Exception as e:
        print(f"Error geocoding {address}: {e}")
        return {'lat': None, 'lon': None}

def main():
    print("Starting geocoding process...")
    try:
        df = pd.read_csv(INPUT_FILE)
    except Exception as e:
        print(f"Error reading CSV: {e}")
        return

    cache = load_cache()
    
    # Create new columns if they don't exist
    if 'Latitude' not in df.columns:
        df['Latitude'] = None
    if 'Longitude' not in df.columns:
        df['Longitude'] = None

    # Iterate through unique location+agency combinations to minimize calls
    unique_pairs = df[['Location', 'Agency']].drop_duplicates()
    
    total = len(unique_pairs)
    print(f"Found {total} unique location/agency pairs.")
    
    count = 0
    # Update cache first
    for index, row in unique_pairs.iterrows():
        loc = row['Location']
        agency = row['Agency']
        
        if pd.isna(loc):
            continue
            
        full_address = clean_address(loc, agency)
        
        # Check if we already have it in cache (by full address)
        if full_address not in cache:
            print(f"Geocoding {count + 1}/{total}: {full_address}")
            geocode(full_address, cache)
            # Save cache every 10 requests
            if count % 10 == 0:
                save_cache(cache)
        count += 1

    save_cache(cache)
    
    # Apply to dataframe
    print("Applying coordinates to dataframe...")
    def get_coords(row):
        loc = row['Location']
        agency = row['Agency']
        if pd.isna(loc):
            return pd.Series([None, None])
        full_address = clean_address(loc, agency)
        res = cache.get(full_address, {'lat': None, 'lon': None})
        return pd.Series([res['lat'], res['lon']])

    df[['Latitude', 'Longitude']] = df.apply(get_coords, axis=1)
    
    # Save output
    df.to_csv(OUTPUT_FILE, index=False)
    print(f"Finished. Saved to {OUTPUT_FILE}")

if __name__ == "__main__":
    main()
