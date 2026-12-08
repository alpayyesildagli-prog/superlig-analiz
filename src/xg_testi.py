import os
import requests

URL = "https://v3.football.api-sports.io/fixtures/statistics"
ANAHTAR = os.environ["API_FOOTBALL_KEY"]

cevap = requests.get(URL, headers={"x-apisports-key": ANAHTAR}, params={"fixture": 1237849})
veri = cevap.json()

print("Hatalar:", veri["errors"])
for takim in veri["response"]:
    print("\n" + takim["team"]["name"])
    for ist in takim["statistics"]:
        print("  ", ist["type"], ":", ist["value"])