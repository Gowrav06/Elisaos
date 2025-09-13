import logging
from typing import Dict, List, Optional
from datetime import datetime, timedelta
import json
import numpy as np

logger = logging.getLogger(__name__)

class PerformanceTracker:
    """
    Track and analyze betting performance
    """
    
    def __init__(self):
        self.bet_history = []
        self.performance_metrics = {}
        self.daily_metrics = {}
        
    async def initialize(self):
        """Initialize performance tracker"""
        logger.info("Initializing performance tracker...")
        
        # Load existing data if available
        await self._load_historical_data()
        
    async def record_bet_outcome(self, bet: Dict, outcome: str, payout: float):
        """
        Record the outcome of a bet
        """
        bet_record = {
            'bet_id': bet.get('bet_id'),
            'game_id': bet.get('game_id'),
            'market': bet.get('market'),
            'selection': bet.get('selection'),
            'stake': bet.get('stake'),
            'odds': bet.get('odds'),
            'outcome': outcome,
            'payout': payout,
            'profit_loss': payout - bet.get('stake', 0),
            'timestamp': datetime.now().isoformat()
        }
        
        self.bet_history.append(bet_record)
        
        # Update daily metrics
        await self._update_daily_metrics(bet_record)
        
        logger.info(f"Recorded bet outcome: {outcome}, P&L: ${bet_record['profit_loss']:.2f}")
        
    async def _update_daily_metrics(self, bet_record: Dict):
        """
        Update daily performance metrics
        """
        date = datetime.now().date()
        date_str = date.isoformat()
        
        if date_str not in self.daily_metrics:
            self.daily_metrics[date_str] = {
                'total_bets': 0,
                'winning_bets': 0,
                'total_stake': 0.0,
                'total_payout': 0.0,
                'profit_loss': 0.0
            }
            
        daily = self.daily_metrics[date_str]
        daily['total_bets'] += 1
        daily['total_stake'] += bet_record['stake']
        daily['total_payout'] += bet_record['payout']
        daily['profit_loss'] += bet_record['profit_loss']
        
        if bet_record['outcome'] == 'win':
            daily['winning_bets'] += 1
            
    async def update_metrics(self):
        """
        Update overall performance metrics
        """
        if not self.bet_history:
            return
            
        # Calculate key metrics
        total_bets = len(self.bet_history)
        winning_bets = sum(1 for bet in self.bet_history if bet['outcome'] == 'win')
        total_stake = sum(bet['stake'] for bet in self.bet_history)
        total_payout = sum(bet['payout'] for bet in self.bet_history)
        total_profit = total_payout - total_stake
        
        # Calculate rates
        win_rate = winning_bets / total_bets if total_bets > 0 else 0
        roi = (total_profit / total_stake * 100) if total_stake > 0 else 0
        
        # Calculate risk metrics
        returns = [bet['profit_loss'] for bet in self.bet_history]
        sharpe_ratio = self._calculate_sharpe_ratio(returns)
        max_drawdown = self._calculate_max_drawdown(returns)
        
        self.performance_metrics = {
            'total_bets': total_bets,
            'winning_bets': winning_bets,
            'win_rate': win_rate,
            'total_stake': total_stake,
            'total_payout': total_payout,
            'total_profit': total_profit,
            'roi_percentage': roi,
            'sharpe_ratio': sharpe_ratio,
            'max_drawdown': max_drawdown,
            'last_updated': datetime.now().isoformat()
        }
        
        logger.info(f"Updated performance metrics: ROI: {roi:.2f}%, Win Rate: {win_rate:.2%}")
        
    def _calculate_sharpe_ratio(self, returns: List[float]) -> float:
        """
        Calculate Sharpe ratio
        """
        if not returns or len(returns) < 2:
            return 0.0
            
        mean_return = np.mean(returns)
        std_return = np.std(returns)
        
        if std_return == 0:
            return 0.0
            
        # Assuming risk-free rate of 0 for simplicity
        return mean_return / std_return
        
    def _calculate_max_drawdown(self, returns: List[float]) -> float:
        """
        Calculate maximum drawdown
        """
        if not returns:
            return 0.0
            
        cumulative = np.cumsum(returns)
        running_max = np.maximum.accumulate(cumulative)
        drawdown = (cumulative - running_max) / running_max
        
        return abs(np.min(drawdown)) * 100  # Return as percentage
        
    async def generate_report(self) -> Dict:
        """
        Generate comprehensive performance report
        """
        await self.update_metrics()
        
        # Calculate additional metrics
        recent_performance = self._calculate_recent_performance()
        market_analysis = self._analyze_market_performance()
        risk_analysis = self._analyze_risk_metrics()
        
        report = {
            'overall_metrics': self.performance_metrics,
            'recent_performance': recent_performance,
            'market_analysis': market_analysis,
            'risk_analysis': risk_analysis,
            'daily_metrics': self.daily_metrics,
            'generated_at': datetime.now().isoformat()
        }
        
        return report
        
    def _calculate_recent_performance(self) -> Dict:
        """
        Calculate performance over recent periods
        """
        if not self.bet_history:
            return {}
            
        now = datetime.now()
        periods = {
            'last_7_days': now - timedelta(days=7),
            'last_30_days': now - timedelta(days=30),
            'last_90_days': now - timedelta(days=90)
        }
        
        recent_performance = {}
        
        for period_name, cutoff_date in periods.items():
            recent_bets = [
                bet for bet in self.bet_history
                if datetime.fromisoformat(bet['timestamp']) >= cutoff_date
            ]
            
            if recent_bets:
                total_stake = sum(bet['stake'] for bet in recent_bets)
                total_profit = sum(bet['profit_loss'] for bet in recent_bets)
                win_rate = sum(1 for bet in recent_bets if bet['outcome'] == 'win') / len(recent_bets)
                roi = (total_profit / total_stake * 100) if total_stake > 0 else 0
                
                recent_performance[period_name] = {
                    'total_bets': len(recent_bets),
                    'win_rate': win_rate,
                    'roi_percentage': roi,
                    'total_profit': total_profit
                }
            else:
                recent_performance[period_name] = {
                    'total_bets': 0,
                    'win_rate': 0,
                    'roi_percentage': 0,
                    'total_profit': 0
                }
                
        return recent_performance
        
    def _analyze_market_performance(self) -> Dict:
        """
        Analyze performance by market type
        """
        if not self.bet_history:
            return {}
            
        market_stats = {}
        
        for bet in self.bet_history:
            market = bet.get('market', 'unknown')
            
            if market not in market_stats:
                market_stats[market] = {
                    'total_bets': 0,
                    'winning_bets': 0,
                    'total_stake': 0.0,
                    'total_profit': 0.0
                }
                
            stats = market_stats[market]
            stats['total_bets'] += 1
            stats['total_stake'] += bet['stake']
            stats['total_profit'] += bet['profit_loss']
            
            if bet['outcome'] == 'win':
                stats['winning_bets'] += 1
                
        # Calculate rates for each market
        for market, stats in market_stats.items():
            stats['win_rate'] = stats['winning_bets'] / stats['total_bets'] if stats['total_bets'] > 0 else 0
            stats['roi_percentage'] = (stats['total_profit'] / stats['total_stake'] * 100) if stats['total_stake'] > 0 else 0
            
        return market_stats
        
    def _analyze_risk_metrics(self) -> Dict:
        """
        Analyze risk-related metrics
        """
        if not self.bet_history:
            return {}
            
        # Calculate value at risk (VaR)
        returns = [bet['profit_loss'] for bet in self.bet_history]
        var_95 = np.percentile(returns, 5)  # 5th percentile
        
        # Calculate expected shortfall
        expected_shortfall = np.mean([r for r in returns if r <= var_95])
        
        # Calculate consecutive wins/losses
        consecutive_wins = self._calculate_max_consecutive('win')
        consecutive_losses = self._calculate_max_consecutive('loss')
        
        return {
            'var_95': var_95,
            'expected_shortfall': expected_shortfall,
            'max_consecutive_wins': consecutive_wins,
            'max_consecutive_losses': consecutive_losses,
            'volatility': np.std(returns) if returns else 0
        }
        
    def _calculate_max_consecutive(self, outcome: str) -> int:
        """
        Calculate maximum consecutive wins or losses
        """
        if not self.bet_history:
            return 0
            
        max_consecutive = 0
        current_consecutive = 0
        
        for bet in self.bet_history:
            if bet['outcome'] == outcome:
                current_consecutive += 1
                max_consecutive = max(max_consecutive, current_consecutive)
            else:
                current_consecutive = 0
                
        return max_consecutive
        
    async def _load_historical_data(self):
        """
        Load historical performance data
        """
        try:
            # In practice, would load from database or file
            logger.info("Loading historical performance data...")
        except Exception as e:
            logger.error(f"Failed to load historical data: {e}")
            
    async def save_data(self, filepath: str):
        """
        Save performance data to file
        """
        data = {
            'bet_history': self.bet_history,
            'performance_metrics': self.performance_metrics,
            'daily_metrics': self.daily_metrics,
            'saved_at': datetime.now().isoformat()
        }
        
        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2)
            
        logger.info(f"Performance data saved to {filepath}")
        
    async def load_data(self, filepath: str):
        """
        Load performance data from file
        """
        try:
            with open(filepath, 'r') as f:
                data = json.load(f)
                
            self.bet_history = data.get('bet_history', [])
            self.performance_metrics = data.get('performance_metrics', {})
            self.daily_metrics = data.get('daily_metrics', {})
            
            logger.info(f"Performance data loaded from {filepath}")
            
        except Exception as e:
            logger.error(f"Failed to load performance data: {e}")
