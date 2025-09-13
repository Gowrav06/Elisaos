import logging
from typing import Dict, List, Optional
from datetime import datetime

logger = logging.getLogger(__name__)

class OddsAnalyzer:
    """
    Analyze betting odds and market conditions
    """
    
    def __init__(self):
        self.market_efficiency_threshold = 0.95
        
    async def get_odds_comparison(self, game_id: str) -> Dict:
        """
        Get odds comparison across bookmakers for a game
        """
        # Mock implementation - replace with actual odds collection
        return {
            'game_id': game_id,
            'bookmaker_odds': {
                'draftkings': {
                    'h2h': [
                        {'name': 'Home Team', 'price': 1.85},
                        {'name': 'Away Team', 'price': 1.95}
                    ],
                    'spreads': [
                        {'name': 'Home Team', 'price': 1.90, 'point': -3.5},
                        {'name': 'Away Team', 'price': 1.90, 'point': 3.5}
                    ],
                    'totals': [
                        {'name': 'Over', 'price': 1.90, 'point': 45.5},
                        {'name': 'Under', 'price': 1.90, 'point': 45.5}
                    ]
                },
                'fanduel': {
                    'h2h': [
                        {'name': 'Home Team', 'price': 1.87},
                        {'name': 'Away Team', 'price': 1.93}
                    ]
                }
            }
        }
        
    def calculate_expected_value(self, probability: float, odds: float) -> float:
        """
        Calculate expected value of a bet
        """
        if odds <= 0 or probability < 0 or probability > 1:
            return 0.0
            
        win_payout = (odds - 1) * probability
        loss_cost = (1 - probability) * 1
        
        return win_payout - loss_cost
        
    def find_best_odds(self, game_id: str, market: str, selection: str) -> Dict:
        """
        Find the best odds for a specific bet
        """
        # Mock implementation
        return {
            'bookmaker': 'draftkings',
            'odds': 1.85,
            'timestamp': datetime.now().isoformat()
        }
        
    def analyze_market_efficiency(self, odds_data: Dict) -> Dict:
        """
        Analyze market efficiency and identify inefficiencies
        """
        efficiency_metrics = {
            'overall_efficiency': 0.0,
            'market_efficiencies': {},
            'inefficiencies': []
        }
        
        for game_id, game_data in odds_data.items():
            bookmaker_odds = game_data.get('bookmaker_odds', {})
            
            for market, markets_data in bookmaker_odds.items():
                if market in ['h2h', 'spreads', 'totals']:
                    efficiency = self._calculate_market_efficiency(markets_data)
                    efficiency_metrics['market_efficiencies'][f"{game_id}_{market}"] = efficiency
                    
                    if efficiency < self.market_efficiency_threshold:
                        efficiency_metrics['inefficiencies'].append({
                            'game_id': game_id,
                            'market': market,
                            'efficiency': efficiency
                        })
                        
        # Calculate overall efficiency
        if efficiency_metrics['market_efficiencies']:
            efficiency_metrics['overall_efficiency'] = sum(
                efficiency_metrics['market_efficiencies'].values()
            ) / len(efficiency_metrics['market_efficiencies'])
            
        return efficiency_metrics
        
    def _calculate_market_efficiency(self, market_data: Dict) -> float:
        """
        Calculate efficiency for a specific market
        """
        # Simplified efficiency calculation
        # In practice, would use more sophisticated methods
        
        total_implied_prob = 0
        bookmaker_count = 0
        
        for bookmaker, outcomes in market_data.items():
            if isinstance(outcomes, list) and len(outcomes) >= 2:
                # Calculate implied probabilities
                prob1 = 1 / outcomes[0].get('price', 1)
                prob2 = 1 / outcomes[1].get('price', 1)
                
                total_implied_prob += prob1 + prob2
                bookmaker_count += 1
                
        if bookmaker_count == 0:
            return 1.0
            
        avg_implied_prob = total_implied_prob / bookmaker_count
        
        # Efficiency is how close to 1.0 the implied probabilities sum
        return min(1.0, avg_implied_prob)
        
    def detect_line_movement(self, historical_odds: List[Dict]) -> Dict:
        """
        Detect significant line movements
        """
        if len(historical_odds) < 2:
            return {'movements': [], 'significant_movements': []}
            
        movements = []
        significant_movements = []
        
        for i in range(1, len(historical_odds)):
            current = historical_odds[i]
            previous = historical_odds[i-1]
            
            movement = {
                'timestamp': current.get('timestamp'),
                'market': current.get('market'),
                'selection': current.get('selection'),
                'old_odds': previous.get('odds'),
                'new_odds': current.get('odds'),
                'movement': current.get('odds', 0) - previous.get('odds', 0)
            }
            
            movements.append(movement)
            
            # Check for significant movement (>5% change)
            if abs(movement['movement']) > 0.05:
                significant_movements.append(movement)
                
        return {
            'movements': movements,
            'significant_movements': significant_movements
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
            
            # Check each market for arbitrage
            for market in ['h2h', 'spreads', 'totals']:
                arbitrage = self._check_arbitrage(bookmaker_odds, market)
                if arbitrage:
                    arbitrage_opportunities.append({
                        'game_id': game_id,
                        'market': market,
                        'arbitrage': arbitrage
                    })
                    
        return arbitrage_opportunities
        
    def _check_arbitrage(self, bookmaker_odds: Dict, market: str) -> Optional[Dict]:
        """
        Check for arbitrage in a specific market
        """
        market_odds = {}
        
        # Collect odds from all bookmakers for this market
        for bookmaker, markets in bookmaker_odds.items():
            if market in markets:
                market_odds[bookmaker] = markets[market]
                
        if len(market_odds) < 2:
            return None
            
        # Find best odds for each outcome
        best_odds = {}
        for bookmaker, odds in market_odds.items():
            if isinstance(odds, list) and len(odds) >= 2:
                for outcome in odds:
                    selection = outcome.get('name', '')
                    price = outcome.get('price', 0)
                    
                    if selection not in best_odds or price > best_odds[selection]['price']:
                        best_odds[selection] = {
                            'bookmaker': bookmaker,
                            'price': price
                        }
                        
        # Calculate arbitrage percentage
        if len(best_odds) >= 2:
            total_implied_prob = sum(1/odds['price'] for odds in best_odds.values())
            
            if total_implied_prob < 1.0:
                arbitrage_percentage = (1.0 - total_implied_prob) * 100
                
                return {
                    'percentage': arbitrage_percentage,
                    'best_odds': best_odds,
                    'total_implied_prob': total_implied_prob
                }
                
        return None
