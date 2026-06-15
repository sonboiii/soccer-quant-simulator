import os
import requests
from dotenv import load_dotenv

# Load environmental variables from the .env file
load_dotenv()

class OddsClient:
    def __init__(self):
        self.api_key = os.getenv("ODDS_API_KEY")
        self.base_url = "https://api.the-odds-api.com/v4/sports"
        
        if not self.api_key:
            raise ValueError("ODDS_API_KEY is missing from your environmental variables!")

    def get_live_soccer_odds(self, sport_key="soccer_usa_mls", regions="us,eu", markets="h2h,btts,totals"):
        """
        Fetches live/upcoming matches and odds for a specific league.
        Common soccer sport_keys:
        - soccer_usa_mls (MLS)
        - soccer_epl (English Premier League)
        - soccer_uefa_champs_league (Champions League)
        """
        url = f"{self.base_url}/{sport_key}/odds"
        params = {
            "apiKey": self.api_key,
            "regions": regions,
            "markets": markets,
            "oddsFormat": "decimal"  # Keeps it clean for math
        }
        
        response = requests.get(url, params=params)
        
        if response.status_code != 200:
            print(f"Failed to fetch data: {response.status_code} - {response.text}")
            return []
            
        return response.json()

    def extract_clean_match_odds(self, match_data):
        """
        Helper method to parse the chaotic raw JSON down to exactly what 
        our simulator needs: Match name, Bookie, Home/Away/Draw odds.
        """
        clean_fixtures = []
        
        for fixture in match_data:
            home_team = fixture.get("home_team")
            away_team = fixture.get("away_team")
            id_match = fixture.get("id")
            
            # Find the first available bookmaker (e.g., Bet365, DraftKings, etc.)
            bookmakers = fixture.get("bookmakers", [])
            if not bookmakers:
                continue
                
            # Default to the first bookmaker returned
            primary_bookie = bookmakers[0]
            bookie_name = primary_bookie.get("title")
            
            # Extract Moneyline (h2h) markets
            h2h_market = next((m for m in primary_bookie.get("markets", []) if m["key"] == "h2h"), None)
            
            odds_dict = {}
            if h2h_market:
                for outcome in h2h_market.get("outcomes", []):
                    odds_dict[outcome["name"]] = outcome["price"]
                    
            clean_fixtures.append({
                "match_id": id_match,
                "home_team": home_team,
                "away_team": away_team,
                "bookmaker": bookie_name,
                "odds": {
                    "home_price": odds_dict.get(home_team),
                    "away_price": odds_dict.get(away_team),
                    "draw_price": odds_dict.get("Draw")
                }
            })
            
        return clean_fixtures

# Quick local test block
if __name__ == "__main__":
    client = OddsClient()
    # Pulling MLS data as a default live test case
    raw_data = client.get_live_soccer_odds(sport_key="soccer_usa_mls")
    clean_data = client.extract_clean_match_odds(raw_data)
    
    print(f"Successfully fetched {len(clean_data)} clean upcoming matches!")
    if clean_data:
        print("Sample Data Layer Entry:", clean_data[0])