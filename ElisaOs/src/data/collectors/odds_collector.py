import aiohttp
import asyncio
from typing import Dict, List
import logging

logger = logging.getLogger(__name__)

class OddsCollector:
    """
    Collect betting odds from multiple bookmakers
    """
    
    def __init__(self, config):
        self.config = config
        self.api_key = config.odds_api_key
        self.bookmakers = [
            'draftkings',
            'fanduel',
            'betmgm',
            'caesars',
            'pointsbet',
            'betrivers'
        ]
        
    async def collect_all_odds(self) -> Dict:
        """
        Collect odds from all supported bookmakers
        """
        logger.info("Collecting odds from all bookmakers")
        
        async with aiohttp.ClientSession() as session:
            tasks = []
            for sport in self.config.supported_sports:
                tasks.append(self._collect_sport_odds(session, sport))
                
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            odds_data = {}
            for sport, result in zip(self.config.supported_sports, results):
                if isinstance(result, Exception):
                    logger.error(f"Failed to collect odds for {sport}: {result}")
                    continue
                odds_data[sport] = result
                
            return odds_data
            
    async def _collect_sport_odds(self, session: aiohttp.ClientSession, sport: str) -> Dict:
        """
        Collect odds for a specific sport
        """
        url = "https://api.the-odds-api.com/v4/sports"
        
        # Map internal sport names to API sport keys
        sport_mapping = {
            'football': 'americanfootball_nfl',
            'basketball': 'basketball_nba',
            'baseball': 'baseball_mlb',
            'hockey': 'icehockey_nhl'
        }
        
        api_sport = sport_mapping.get(sport, sport)
        
        params = {
            'apiKey': self.api_key,
            'sport': api_sport,
            'regions': 'us',
            'markets': 'h2h,spreads,totals',
            'bookmakers': ','.join(self.bookmakers),
            'oddsFormat': 'decimal'
        }
        
        async with session.get(url, params=params) as response:
            if response.status == 200:
                data = await response.json()
                return self._process_odds_data(data)
            else:
                logger.error(f"Failed to fetch odds for {sport}: {response.status}")
                return {}
                
    def _process_odds_data(self, raw_data: List[Dict]) -> Dict:
        """
        Process raw odds data into structured format
        """
        processed_data = {}
        
        for game in raw_data:
            game_id = game.get('id')
            if not game_id:
                continue
                
            processed_data[game_id] = {
                'game_info': {
                    'home_team': game.get('home_team'),
                    'away_team': game.get('away_team'),
                    'commence_time': game.get('commence_time'),
                    'sport_title': game.get('sport_title')
                },
                'bookmaker_odds': {}
            }
            
            for bookmaker in game.get('bookmakers', []):
                bookmaker_name = bookmaker.get('title')
                markets = {}
                
                for market in bookmaker.get('markets', []):
                    market_key = market.get('key')
                    outcomes = []
                    
                    for outcome in market.get('outcomes', []):
                        outcomes.append({
                            'name': outcome.get('name'),
                            'price': outcome.get('price'),
                            'point': outcome.get('point')
                        })
                    
                    markets[market_key] = outcomes
                    
                processed_data[game_id]['bookmaker_odds'][bookmaker_name] = markets
                
        return processed_data
        
    async def get_best_odds(self, game_id: str, market: str, selection: str) -> Dict:
        """
        Find the best odds for a specific bet
        """
        # This would typically query the processed odds data
        # For now, return mock data
        return {
            'bookmaker': 'draftkings',
            'odds': 1.85,
            'timestamp': datetime.now().isoformat()
        }
        
    def calculate_implied_probability(self, odds: float) -> float:
        """
        Calculate implied probability from decimal odds
        """
        if odds <= 0:
            return 0.0
        return 1.0 / odds
        
    def find_arbitrage_opportunities(self, odds_data: Dict) -> List[Dict]:
        """
        Find arbitrage opportunities across bookmakers
        """
        arbitrage_opportunities = []
        
        for game_id, game_data in odds_data.items():
            bookmaker_odds = game_data.get('bookmaker_odds', {})
            
            # Check for arbitrage in moneyline markets
            if 'h2h' in bookmaker_odds:
                arbitrage = self._check_moneyline_arbitrage(bookmaker_odds['h2h'])
                if arbitrage:
                    arbitrage_opportunities.append({
                        'game_id': game_id,
                        'market': 'moneyline',
                        'arbitrage': arbitrage
                    })
                    
        return arbitrage_opportunities
        
    def _check_moneyline_arbitrage(self, bookmaker_odds: Dict) -> Optional[Dict]:
        """
        Check for moneyline arbitrage opportunities
        """
        # Simplified arbitrage detection
        # In practice, this would be more sophisticated
        
        best_home_odds = 0
        best_away_odds = 0
        best_home_bookmaker = None
        best_away_bookmaker = None
        
        for bookmaker, outcomes in bookmaker_odds.items():
            if len(outcomes) >= 2:
                home_odds = outcomes[0].get('price', 0)
                away_odds = outcomes[1].get('price', 0)
                
                if home_odds > best_home_odds:
                    best_home_odds = home_odds
                    best_home_bookmaker = bookmaker
                    
                if away_odds > best_away_odds:
                    best_away_odds = away_odds
                    best_away_bookmaker = bookmaker
                    
        # Calculate arbitrage percentage
        if best_home_odds > 0 and best_away_odds > 0:
            total_implied_prob = (1/best_home_odds) + (1/best_away_odds)
            
            if total_implied_prob < 1.0:
                arbitrage_percentage = (1.0 - total_implied_prob) * 100
                
                return {
                    'percentage': arbitrage_percentage,
                    'home_bookmaker': best_home_bookmaker,
                    'away_bookmaker': best_away_bookmaker,
                    'home_odds': best_home_odds,
                    'away_odds': best_away_odds
                }
                
        return None
