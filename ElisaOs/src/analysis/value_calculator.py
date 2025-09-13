from typing import Dict, List, Tuple
import numpy as np
import logging

logger = logging.getLogger(__name__)

class ValueCalculator:
    """
    Calculate betting value and identify profitable opportunities
    """
    
    def __init__(self, min_edge: float = 0.02):
        self.min_edge = min_edge  # Minimum edge required
        
    async def find_value_bets(self, predictions: Dict, odds_data: Dict) -> List[Dict]:
        """
        Find betting opportunities with positive expected value
        """
        value_bets = []
        
        for game_id, prediction in predictions.items():
            if game_id not in odds_data:
                continue
                
            game_odds = odds_data[game_id]
            
            # Check different markets
            for market in ['moneyline', 'spread', 'totals']:
                if market in game_odds.get('bookmaker_odds', {}):
                    market_opportunities = await self._analyze_market(
                        game_id, market, prediction, game_odds
                    )
                    value_bets.extend(market_opportunities)
                    
        # Sort by expected value
        value_bets.sort(key=lambda x: x['expected_value'], reverse=True)
        
        return value_bets
        
    async def _analyze_market(self, game_id: str, market: str, prediction: Dict, odds_data: Dict) -> List[Dict]:
        """
        Analyze a specific market for value opportunities
        """
        opportunities = []
        bookmaker_odds = odds_data.get('bookmaker_odds', {})
        
        for bookmaker, markets in bookmaker_odds.items():
            if market not in markets:
                continue
                
            market_odds = markets[market]
            
            if market == 'moneyline':
                opportunities.extend(
                    self._analyze_moneyline(game_id, bookmaker, prediction, market_odds)
                )
            elif market == 'spread':
                opportunities.extend(
                    self._analyze_spread(game_id, bookmaker, prediction, market_odds)
                )
            elif market == 'totals':
                opportunities.extend(
                    self._analyze_totals(game_id, bookmaker, prediction, market_odds)
                )
                
        return opportunities
        
    def _analyze_moneyline(self, game_id: str, bookmaker: str, prediction: Dict, odds: List[Dict]) -> List[Dict]:
        """
        Analyze moneyline market for value
        """
        opportunities = []
        
        if len(odds) < 2:
            return opportunities
            
        home_odds = odds[0].get('price', 0)
        away_odds = odds[1].get('price', 0)
        
        # Get predicted probabilities
        home_prob = prediction.get('home_win_probability', 0.5)
        away_prob = 1 - home_prob
        
        # Calculate expected values
        home_ev = self.calculate_expected_value(home_prob, home_odds)
        away_ev = self.calculate_expected_value(away_prob, away_odds)
        
        # Check for value
        if home_ev > self.min_edge:
            opportunities.append({
                'game_id': game_id,
                'bookmaker': bookmaker,
                'market': 'moneyline',
                'selection': 'home',
                'odds': home_odds,
                'predicted_probability': home_prob,
                'implied_probability': 1/home_odds,
                'expected_value': home_ev,
                'confidence': prediction.get('confidence', 0.5)
            })
            
        if away_ev > self.min_edge:
            opportunities.append({
                'game_id': game_id,
                'bookmaker': bookmaker,
                'market': 'moneyline',
                'selection': 'away',
                'odds': away_odds,
                'predicted_probability': away_prob,
                'implied_probability': 1/away_odds,
                'expected_value': away_ev,
                'confidence': prediction.get('confidence', 0.5)
            })
            
        return opportunities
        
    def _analyze_spread(self, game_id: str, bookmaker: str, prediction: Dict, odds: List[Dict]) -> List[Dict]:
        """
        Analyze spread market for value
        """
        opportunities = []
        
        if len(odds) < 2:
            return opportunities
            
        # Get spread information
        home_spread = odds[0].get('point', 0)
        away_spread = odds[1].get('point', 0)
        home_odds = odds[0].get('price', 0)
        away_odds = odds[1].get('price', 0)
        
        # Calculate spread probabilities
        home_spread_prob = self._calculate_spread_probability(
            prediction.get('home_win_probability', 0.5),
            home_spread
        )
        away_spread_prob = 1 - home_spread_prob
        
        # Calculate expected values
        home_ev = self.calculate_expected_value(home_spread_prob, home_odds)
        away_ev = self.calculate_expected_value(away_spread_prob, away_odds)
        
        # Check for value
        if home_ev > self.min_edge:
            opportunities.append({
                'game_id': game_id,
                'bookmaker': bookmaker,
                'market': 'spread',
                'selection': f'home {home_spread}',
                'odds': home_odds,
                'predicted_probability': home_spread_prob,
                'implied_probability': 1/home_odds,
                'expected_value': home_ev,
                'confidence': prediction.get('confidence', 0.5)
            })
            
        if away_ev > self.min_edge:
            opportunities.append({
                'game_id': game_id,
                'bookmaker': bookmaker,
                'market': 'spread',
                'selection': f'away {away_spread}',
                'odds': away_odds,
                'predicted_probability': away_spread_prob,
                'implied_probability': 1/away_odds,
                'expected_value': away_ev,
                'confidence': prediction.get('confidence', 0.5)
            })
            
        return opportunities
        
    def _analyze_totals(self, game_id: str, bookmaker: str, prediction: Dict, odds: List[Dict]) -> List[Dict]:
        """
        Analyze totals market for value
        """
        opportunities = []
        
        if len(odds) < 2:
            return opportunities
            
        # Get totals information
        over_line = odds[0].get('point', 0)
        under_line = odds[1].get('point', 0)
        over_odds = odds[0].get('price', 0)
        under_odds = odds[1].get('price', 0)
        
        # Calculate totals probabilities
        predicted_total = prediction.get('predicted_total', 50)
        over_prob = self._calculate_totals_probability(predicted_total, over_line, 'over')
        under_prob = 1 - over_prob
        
        # Calculate expected values
        over_ev = self.calculate_expected_value(over_prob, over_odds)
        under_ev = self.calculate_expected_value(under_prob, under_odds)
        
        # Check for value
        if over_ev > self.min_edge:
            opportunities.append({
                'game_id': game_id,
                'bookmaker': bookmaker,
                'market': 'totals',
                'selection': f'over {over_line}',
                'odds': over_odds,
                'predicted_probability': over_prob,
                'implied_probability': 1/over_odds,
                'expected_value': over_ev,
                'confidence': prediction.get('confidence', 0.5)
            })
            
        if under_ev > self.min_edge:
            opportunities.append({
                'game_id': game_id,
                'bookmaker': bookmaker,
                'market': 'totals',
                'selection': f'under {under_line}',
                'odds': under_odds,
                'predicted_probability': under_prob,
                'implied_probability': 1/under_odds,
                'expected_value': under_ev,
                'confidence': prediction.get('confidence', 0.5)
            })
            
        return opportunities
        
    def calculate_expected_value(self, probability: float, odds: float) -> float:
        """
        Calculate expected value of a bet
        
        EV = (probability * (odds - 1)) - ((1 - probability) * 1)
        """
        if odds <= 0 or probability < 0 or probability > 1:
            return 0.0
            
        win_payout = (odds - 1) * probability
        loss_cost = (1 - probability) * 1
        
        return win_payout - loss_cost
        
    def _calculate_spread_probability(self, win_probability: float, spread: float) -> float:
        """
        Calculate probability of covering a spread
        """
        # Simplified calculation - in practice, this would use more sophisticated models
        # that consider margin of victory distributions
        
        if spread == 0:
            return win_probability
            
        # Adjust probability based on spread
        # Positive spread favors the team, negative spread is against them
        spread_adjustment = spread * 0.02  # 2% per point adjustment
        
        adjusted_prob = win_probability + spread_adjustment
        
        return max(0.01, min(0.99, adjusted_prob))
        
    def _calculate_totals_probability(self, predicted_total: float, line: float, side: str) -> float:
        """
        Calculate probability of over/under
        """
        # Simplified calculation - in practice, this would use more sophisticated models
        # that consider scoring distributions
        
        if side == 'over':
            if predicted_total > line:
                # Higher predicted total than line favors over
                prob = 0.5 + min(0.3, (predicted_total - line) * 0.05)
            else:
                # Lower predicted total than line favors under
                prob = 0.5 - min(0.3, (line - predicted_total) * 0.05)
        else:  # under
            if predicted_total < line:
                # Lower predicted total than line favors under
                prob = 0.5 + min(0.3, (line - predicted_total) * 0.05)
            else:
                # Higher predicted total than line favors over
                prob = 0.5 - min(0.3, (predicted_total - line) * 0.05)
                
        return max(0.01, min(0.99, prob))
        
    def find_arbitrage_opportunities(self, odds_data: Dict) -> List[Dict]:
        """
        Find arbitrage opportunities across bookmakers
        """
        arbitrage_opportunities = []
        
        for game_id, game_data in odds_data.items():
            bookmaker_odds = game_data.get('bookmaker_odds', {})
            
            # Check each market for arbitrage
            for market in ['moneyline', 'spread', 'totals']:
                arbitrage = self._check_market_arbitrage(bookmaker_odds, market)
                if arbitrage:
                    arbitrage_opportunities.append({
                        'game_id': game_id,
                        'market': market,
                        'arbitrage': arbitrage
                    })
                    
        return arbitrage_opportunities
        
    def _check_market_arbitrage(self, bookmaker_odds: Dict, market: str) -> Optional[Dict]:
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
            for outcome in odds:
                selection = outcome.get('name', '')
                price = outcome.get('price', 0)
                
                if selection not in best_odds or price > best_odds[selection]['price']:
                    best_odds[selection] = {
                        'bookmaker': bookmaker,
                        'price': price
                    }
                    
        # Calculate arbitrage percentage
        total_implied_prob = sum(1/odds['price'] for odds in best_odds.values())
        
        if total_implied_prob < 1.0:
            arbitrage_percentage = (1.0 - total_implied_prob) * 100
            
            return {
                'percentage': arbitrage_percentage,
                'best_odds': best_odds,
                'total_implied_prob': total_implied_prob
            }
            
        return None
