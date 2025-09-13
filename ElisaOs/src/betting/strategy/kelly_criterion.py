import numpy as np
from typing import Dict, List, Optional
import logging

logger = logging.getLogger(__name__)

class KellyCriterion:
    """
    Implementation of Kelly Criterion for optimal bet sizing
    """
    
    def __init__(self, conservative_factor: float = 0.25):
        self.conservative_factor = conservative_factor
        
    def calculate_optimal_fraction(
        self, 
        win_probability: float, 
        odds: float,
        confidence_modifier: float = 1.0
    ) -> float:
        """
        Calculate optimal bet fraction using Kelly Criterion
        
        Args:
            win_probability: Predicted probability of winning (0-1)
            odds: Decimal odds offered by bookmaker
            confidence_modifier: Modifier based on prediction confidence
            
        Returns:
            Optimal fraction of bankroll to bet (0-1)
        """
        # Kelly formula: f = (bp - q) / b
        # where b = odds - 1, p = probability, q = 1 - p
        
        if win_probability <= 0 or win_probability >= 1:
            logger.warning(f"Invalid win probability: {win_probability}")
            return 0.0
            
        if odds <= 1:
            logger.warning(f"Invalid odds: {odds}")
            return 0.0
            
        b = odds - 1  # Net odds
        p = win_probability
        q = 1 - p
        
        # Calculate Kelly fraction
        kelly_fraction = (b * p - q) / b
        
        # Apply conservative factor to reduce risk
        conservative_fraction = kelly_fraction * self.conservative_factor
        
        # Apply confidence modifier
        adjusted_fraction = conservative_fraction * confidence_modifier
        
        # Ensure non-negative result
        final_fraction = max(0.0, adjusted_fraction)
        
        logger.debug(f"Kelly calculation: p={p:.3f}, odds={odds:.2f}, "
                    f"kelly={kelly_fraction:.4f}, final={final_fraction:.4f}")
        
        return final_fraction
        
    def calculate_expected_growth(
        self, 
        win_probability: float, 
        odds: float, 
        bet_fraction: float
    ) -> float:
        """
        Calculate expected logarithmic growth rate
        """
        if bet_fraction <= 0:
            return 0.0
            
        # Expected log growth = p * log(1 + b * f) + (1-p) * log(1 - f)
        # where f = bet_fraction, b = net_odds
        
        b = odds - 1
        p = win_probability
        
        if 1 + b * bet_fraction <= 0 or 1 - bet_fraction <= 0:
            return -float('inf')  # Guaranteed ruin
            
        win_growth = p * np.log(1 + b * bet_fraction)
        loss_growth = (1 - p) * np.log(1 - bet_fraction)
        
        return win_growth + loss_growth
        
    def optimize_portfolio_fractions(
        self, 
        opportunities: List[Dict]
    ) -> Dict[str, float]:
        """
        Optimize bet fractions for a portfolio of bets considering correlations
        """
        # Simplified implementation - in practice, this would use
        # more sophisticated portfolio optimization techniques
        
        total_kelly = 0
        individual_fractions = {}
        
        for opp in opportunities:
            fraction = self.calculate_optimal_fraction(
                opp['win_probability'],
                opp['odds'],
                opp.get('confidence', 1.0)
            )
            individual_fractions[opp['game_id']] = fraction
            total_kelly += fraction
            
        # If total Kelly exceeds safe threshold, scale down proportionally
        max_total_fraction = 0.20  # Maximum 20% of bankroll across all bets
        
        if total_kelly > max_total_fraction:
            scale_factor = max_total_fraction / total_kelly
            for game_id in individual_fractions:
                individual_fractions[game_id] *= scale_factor
                
        return individual_fractions
