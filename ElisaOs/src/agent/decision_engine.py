from typing import Dict, List, Optional
import logging
from dataclasses import dataclass

logger = logging.getLogger(__name__)

@dataclass
class BettingOpportunity:
    game_id: str
    sport: str
    market: str
    team: str
    predicted_probability: float
    bookmaker_odds: float
    implied_probability: float
    expected_value: float
    confidence: float
    recommended_stake: float
    reasoning: str

class DecisionEngine:
    """
    Advanced decision engine for betting opportunities
    """
    
    def __init__(self, config):
        self.config = config
        self.min_confidence = config.betting.min_confidence
        self.min_ev = config.betting.min_expected_value
        
    async def evaluate_opportunities(self, opportunities: List[Dict]) -> List[Dict]:
        """
        Evaluate and filter betting opportunities based on strategy
        """
        approved_bets = []
        
        for opp in opportunities:
            decision = await self._evaluate_single_opportunity(opp)
            if decision:
                approved_bets.append(decision)
                
        # Sort by expected value
        approved_bets.sort(key=lambda x: x['expected_value'], reverse=True)
        
        # Apply portfolio constraints
        final_bets = self._apply_portfolio_constraints(approved_bets)
        
        return final_bets
        
    async def _evaluate_single_opportunity(self, opp: Dict) -> Optional[Dict]:
        """
        Evaluate a single betting opportunity
        """
        # Extract key metrics
        confidence = opp.get('confidence', 0)
        expected_value = opp.get('expected_value', 0)
        
        # Apply filters
        if confidence < self.min_confidence:
            logger.debug(f"Opportunity rejected: Low confidence {confidence}")
            return None
            
        if expected_value < self.min_ev:
            logger.debug(f"Opportunity rejected: Low EV {expected_value}")
            return None
            
        # Calculate stake using Kelly Criterion
        stake = self._calculate_optimal_stake(opp)
        
        if stake <= 0:
            logger.debug("Opportunity rejected: Zero stake calculated")
            return None
            
        return {
            'game_id': opp['game_id'],
            'market': opp['market'],
            'selection': opp['selection'],
            'odds': opp['odds'],
            'stake': stake,
            'expected_value': expected_value,
            'confidence': confidence,
            'reasoning': self._generate_reasoning(opp)
        }
        
    def _calculate_optimal_stake(self, opp: Dict) -> float:
        """
        Calculate optimal stake using Kelly Criterion with safety limits
        """
        # Kelly formula: f = (bp - q) / b
        # where b = odds - 1, p = probability, q = 1 - p
        
        prob = opp['predicted_probability']
        odds = opp['bookmaker_odds']
        
        b = odds - 1
        p = prob
        q = 1 - p
        
        kelly_fraction = (b * p - q) / b
        
        # Apply conservative multiplier
        conservative_kelly = kelly_fraction * self.config.betting.kelly_fraction
        
        # Apply maximum bet constraint
        max_bet = self.config.betting.max_bet_percentage
        
        return min(conservative_kelly, max_bet)
        
    def _apply_portfolio_constraints(self, bets: List[Dict]) -> List[Dict]:
        """
        Apply portfolio-level constraints (correlation, exposure limits, etc.)
        """
        # Implement correlation analysis, exposure limits
        # For now, simple implementation
        
        total_exposure = sum(bet['stake'] for bet in bets)
        max_total_exposure = 0.20  # 20% of bankroll max
        
        if total_exposure > max_total_exposure:
            # Scale down proportionally
            scale_factor = max_total_exposure / total_exposure
            for bet in bets:
                bet['stake'] *= scale_factor
                
        return bets
        
    def _generate_reasoning(self, opp: Dict) -> str:
        """
        Generate human-readable reasoning for the bet
        """
        return f"""
        Prediction: {opp['predicted_probability']:.1%} chance
        Market odds: {opp['bookmaker_odds']:.2f} (implied {opp['implied_probability']:.1%})
        Expected Value: {opp['expected_value']:.2%}
        Confidence: {opp['confidence']:.1%}
        Key factors: {', '.join(opp.get('key_factors', []))}
        """
