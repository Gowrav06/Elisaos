import logging
from typing import Dict, List, Optional, Tuple
import numpy as np
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)

class RiskManager:
    """
    Advanced risk management for sports betting
    """
    
    def __init__(self, config):
        self.config = config
        self.max_drawdown = 0.20  # 20% maximum drawdown
        self.stop_loss_percentage = 0.15  # 15% stop loss
        self.max_correlation = 0.7  # Maximum correlation between bets
        
        # Risk metrics tracking
        self.risk_metrics = {
            'current_drawdown': 0.0,
            'max_drawdown_reached': 0.0,
            'consecutive_losses': 0,
            'daily_loss_limit': 0.05,  # 5% daily loss limit
            'daily_losses': 0.0
        }
        
    def assess_bet_risk(self, bet: Dict, portfolio: List[Dict]) -> Dict:
        """
        Assess the risk of placing a specific bet
        """
        risk_score = 0.0
        risk_factors = []
        
        # Check correlation with existing bets
        correlation_risk = self._check_correlation_risk(bet, portfolio)
        if correlation_risk > 0.7:
            risk_score += 0.3
            risk_factors.append(f"High correlation: {correlation_risk:.2f}")
            
        # Check confidence level
        confidence = bet.get('confidence', 0.5)
        if confidence < 0.6:
            risk_score += 0.2
            risk_factors.append(f"Low confidence: {confidence:.2f}")
            
        # Check expected value
        expected_value = bet.get('expected_value', 0)
        if expected_value < 0.05:
            risk_score += 0.1
            risk_factors.append(f"Low expected value: {expected_value:.2f}")
            
        # Check stake size relative to bankroll
        stake_ratio = bet.get('stake', 0) / bet.get('bankroll', 10000)
        if stake_ratio > 0.05:
            risk_score += 0.2
            risk_factors.append(f"Large stake: {stake_ratio:.2%}")
            
        # Check market volatility
        market_volatility = self._assess_market_volatility(bet.get('game_id'))
        if market_volatility > 0.8:
            risk_score += 0.1
            risk_factors.append(f"High market volatility: {market_volatility:.2f}")
            
        return {
            'risk_score': min(risk_score, 1.0),
            'risk_factors': risk_factors,
            'recommendation': self._get_risk_recommendation(risk_score)
        }
        
    def _check_correlation_risk(self, new_bet: Dict, existing_bets: List[Dict]) -> float:
        """
        Check correlation between new bet and existing portfolio
        """
        if not existing_bets:
            return 0.0
            
        # Simplified correlation calculation
        # In practice, this would use more sophisticated correlation analysis
        
        new_team = new_bet.get('team')
        new_sport = new_bet.get('sport')
        new_market = new_bet.get('market')
        
        max_correlation = 0.0
        
        for bet in existing_bets:
            correlation = 0.0
            
            # Same team correlation
            if bet.get('team') == new_team:
                correlation += 0.5
                
            # Same sport correlation
            if bet.get('sport') == new_sport:
                correlation += 0.3
                
            # Same market correlation
            if bet.get('market') == new_market:
                correlation += 0.2
                
            max_correlation = max(max_correlation, correlation)
            
        return max_correlation
        
    def _assess_market_volatility(self, game_id: str) -> float:
        """
        Assess market volatility for a specific game
        """
        # Mock implementation - in practice, this would analyze
        # odds movement, betting volume, etc.
        
        # Simulate volatility based on game characteristics
        base_volatility = 0.5
        
        # Add randomness for demonstration
        volatility = base_volatility + np.random.normal(0, 0.2)
        
        return max(0.0, min(1.0, volatility))
        
    def _get_risk_recommendation(self, risk_score: float) -> str:
        """
        Get risk recommendation based on risk score
        """
        if risk_score < 0.3:
            return "LOW_RISK"
        elif risk_score < 0.6:
            return "MEDIUM_RISK"
        else:
            return "HIGH_RISK"
            
    def check_portfolio_risk(self, portfolio: List[Dict]) -> Dict:
        """
        Check overall portfolio risk
        """
        if not portfolio:
            return {'overall_risk': 'LOW', 'recommendations': []}
            
        total_exposure = sum(bet.get('stake', 0) for bet in portfolio)
        total_bankroll = portfolio[0].get('bankroll', 10000) if portfolio else 10000
        
        exposure_ratio = total_exposure / total_bankroll
        
        risk_factors = []
        overall_risk = 'LOW'
        
        # Check exposure limits
        if exposure_ratio > 0.20:
            risk_factors.append("High total exposure")
            overall_risk = 'HIGH'
        elif exposure_ratio > 0.15:
            risk_factors.append("Moderate total exposure")
            overall_risk = 'MEDIUM'
            
        # Check concentration risk
        sport_concentration = self._check_sport_concentration(portfolio)
        if sport_concentration > 0.8:
            risk_factors.append("High sport concentration")
            overall_risk = 'HIGH'
            
        # Check market concentration
        market_concentration = self._check_market_concentration(portfolio)
        if market_concentration > 0.7:
            risk_factors.append("High market concentration")
            overall_risk = 'MEDIUM' if overall_risk == 'LOW' else overall_risk
            
        return {
            'overall_risk': overall_risk,
            'exposure_ratio': exposure_ratio,
            'sport_concentration': sport_concentration,
            'market_concentration': market_concentration,
            'risk_factors': risk_factors,
            'recommendations': self._get_portfolio_recommendations(risk_factors)
        }
        
    def _check_sport_concentration(self, portfolio: List[Dict]) -> float:
        """
        Check concentration risk by sport
        """
        sport_counts = {}
        for bet in portfolio:
            sport = bet.get('sport', 'unknown')
            sport_counts[sport] = sport_counts.get(sport, 0) + 1
            
        if not sport_counts:
            return 0.0
            
        max_count = max(sport_counts.values())
        total_bets = len(portfolio)
        
        return max_count / total_bets
        
    def _check_market_concentration(self, portfolio: List[Dict]) -> float:
        """
        Check concentration risk by market type
        """
        market_counts = {}
        for bet in portfolio:
            market = bet.get('market', 'unknown')
            market_counts[market] = market_counts.get(market, 0) + 1
            
        if not market_counts:
            return 0.0
            
        max_count = max(market_counts.values())
        total_bets = len(portfolio)
        
        return max_count / total_bets
        
    def _get_portfolio_recommendations(self, risk_factors: List[str]) -> List[str]:
        """
        Get recommendations to reduce portfolio risk
        """
        recommendations = []
        
        if "High total exposure" in risk_factors:
            recommendations.append("Reduce total exposure to below 20%")
            
        if "High sport concentration" in risk_factors:
            recommendations.append("Diversify across different sports")
            
        if "High market concentration" in risk_factors:
            recommendations.append("Diversify across different markets")
            
        return recommendations
        
    def update_risk_metrics(self, new_bet: Dict, outcome: str):
        """
        Update risk metrics based on bet outcome
        """
        if outcome == 'loss':
            self.risk_metrics['consecutive_losses'] += 1
            self.risk_metrics['daily_losses'] += new_bet.get('stake', 0)
        else:
            self.risk_metrics['consecutive_losses'] = 0
            
        # Update drawdown
        current_bankroll = new_bet.get('current_bankroll', 10000)
        initial_bankroll = new_bet.get('initial_bankroll', 10000)
        
        if current_bankroll < initial_bankroll:
            drawdown = (initial_bankroll - current_bankroll) / initial_bankroll
            self.risk_metrics['current_drawdown'] = drawdown
            self.risk_metrics['max_drawdown_reached'] = max(
                self.risk_metrics['max_drawdown_reached'], 
                drawdown
            )
        else:
            self.risk_metrics['current_drawdown'] = 0.0
            
    def should_stop_betting(self) -> Tuple[bool, str]:
        """
        Check if betting should be stopped due to risk limits
        """
        # Check consecutive losses
        if self.risk_metrics['consecutive_losses'] >= 5:
            return True, "Too many consecutive losses"
            
        # Check daily loss limit
        if self.risk_metrics['daily_losses'] > 500:  # $500 daily loss limit
            return True, "Daily loss limit exceeded"
            
        # Check maximum drawdown
        if self.risk_metrics['current_drawdown'] > self.max_drawdown:
            return True, "Maximum drawdown exceeded"
            
        return False, ""
        
    def get_risk_report(self) -> Dict:
        """
        Generate comprehensive risk report
        """
        return {
            'current_metrics': self.risk_metrics,
            'risk_limits': {
                'max_drawdown': self.max_drawdown,
                'stop_loss_percentage': self.stop_loss_percentage,
                'max_correlation': self.max_correlation
            },
            'should_stop': self.should_stop_betting()[0],
            'stop_reason': self.should_stop_betting()[1]
        }
