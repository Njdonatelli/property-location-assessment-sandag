
import requests
import os

api_key = os.environ.get("GOOGLE_API_KEY")
address = "5100 BLOCK WHITMAN WAY, Carlsbad, CA"
url = f"https://maps.googleapis.com/maps/api/geocode/json?address={address}&key={api_key}"

try:
    response = requests.get(url)
    data = response.json()
    print(data)
except Exception as e:
    print(f"Error: {e}")
