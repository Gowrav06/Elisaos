import logging
from typing import Dict, List, Optional
from datetime import datetime, timedelta
import json

logger = logging.getLogger(__name__)

class BankrollManager:
    """
    Manages bankroll allocation and betting limits
    """
    
    def __init__(self, config):
        self.config = config
        self.initial_bankroll = 10000.0  # Starting bankroll
        self.current_bankroll = self.initial_bankroll
        self.max_bet_percentage = config.max_bet_percentage
        self.max_total_exposure = 0.20  # 20% max exposure across all bets
        
        # Track active bets
        self.active_bets = {}
        self.bet_history = []
        
    def get_available_bankroll(self) -> float:
        """
        Get available bankroll for new bets
        """
        # Calculate current exposure
        current_exposure = sum(bet['stake'] for bet in self.active_bets.values())
        available = self.current_bankroll - current_exposure
        
        return max(0.0, available)
        
    def can_place_bet(self, stake: float) -> bool:
        """
        Check if a bet can be placed given current bankroll constraints
        """
        # Check individual bet limit
        if stake > self.current_bankroll * self.max_bet_percentage:
            logger.warning(f"Bet stake {stake} exceeds individual limit")
            return False
            
        # Check total exposure limit
        current_exposure = sum(bet['stake'] for bet in self.active_bets.values())
        if current_exposure + stake > self.current_bankroll * self.max_total_exposure:
            logger.warning(f"Bet would exceed total exposure limit")
            return False
            
        # Check available bankroll
        if stake > self.get_available_bankroll():
            logger.warning(f"Insufficient available bankroll for bet")
            return False
            
        return True
        
    def place_bet(self, bet_id: str, stake: float, odds: float, game_id: str) -> bool:
        """
        Record a placed bet
        """
        if not self.can_place_bet(stake):
            return False
            
        bet_record = {
            'bet_id': bet_id,
            'stake': stake,
            'odds': odds,
            'game_id': game_id,
            'timestamp': datetime.now(),
            'status': 'active'
        }
        
        self.active_bets[bet_id] = bet_record
        logger.info(f"Placed bet {bet_id}: ${stake:.2f} at {odds:.2f} odds")
        
        return True
        
    def settle_bet(self, bet_id: str, outcome: str, payout: float) -> bool:
        """
        Settle a bet and update bankroll
        """
        if bet_id not in self.active_bets:
            logger.error(f"Bet {bet_id} not found in active bets")
            return False
            
        bet = self.active_bets[bet_id]
        bet['outcome'] = outcome
        bet['payout'] = payout
        bet['settlement_time'] = datetime.now()
        bet['status'] = 'settled'
        
        # Update bankroll
        self.current_bankroll += payout
        
        # Move to history
        self.bet_history.append(bet)
        del self.active_bets[bet_id]
        
        logger.info(f"Settled bet {bet_id}: {outcome}, payout: ${payout:.2f}")
        return True
        
    def get_bankroll_stats(self) -> Dict:
        """
        Get current bankroll statistics
        """
        current_exposure = sum(bet['stake'] for bet in self.active_bets.values())
        total_bets = len(self.bet_history) + len(self.active_bets)
        
        # Calculate ROI
        total_invested = sum(bet['stake'] for bet in self.bet_history)
        total_returned = sum(bet.get('payout', 0) for bet in self.bet_history)
        roi = ((total_returned - total_invested) / total_invested * 100) if total_invested > 0 else 0
        
        # Calculate win rate
        winning_bets = sum(1 for bet in self.bet_history if bet.get('outcome') == 'win')
        win_rate = (winning_bets / len(self.bet_history) * 100) if self.bet_history else 0
        
        return {
            'current_bankroll': self.current_bankroll,
            'initial_bankroll': self.initial_bankroll,
            'total_profit_loss': self.current_bankroll - self.initial_bankroll,
            'current_exposure': current_exposure,
            'available_bankroll': self.get_available_bankroll(),
            'active_bets': len(self.active_bets),
            'total_bets': total_bets,
            'roi_percentage': roi,
            'win_rate_percentage': win_rate
        }
        
    def get_risk_metrics(self) -> Dict:
        """
        Calculate risk metrics for the current portfolio
        """
        if not self.bet_history:
            return {
                'sharpe_ratio': 0.0,
                'max_drawdown': 0.0,
                'var_95': 0.0,
                'expected_shortfall': 0.0
            }
            
        # Calculate daily returns
        daily_returns = []
        bankroll_history = [self.initial_bankroll]
        
        for bet in self.bet_history:
            if bet.get('outcome') == 'win':
                bankroll_history.append(bankroll_history[-1] + bet['payout'])
            else:
                bankroll_history.append(bankroll_history[-1] - bet['stake'])
                
        # Calculate returns
        for i in range(1, len(bankroll_history)):
            daily_return = (bankroll_history[i] - bankroll_history[i-1]) / bankroll_history[i-1]
            daily_returns.append(daily_return)
            
        if not daily_returns:
            return {'sharpe_ratio': 0.0, 'max_drawdown': 0.0, 'var_95': 0.0, 'expected_shortfall': 0.0}
            
        # Sharpe ratio
        mean_return = np.mean(daily_returns)
        std_return = np.std(daily_returns)
        sharpe_ratio = mean_return / std_return if std_return > 0 else 0
        
        # Maximum drawdown
        peak = bankroll_history[0]
        max_drawdown = 0
        for value in bankroll_history:
            if value > peak:
                peak = value
            drawdown = (peak - value) / peak
            max_drawdown = max(max_drawdown, drawdown)
            
        # Value at Risk (95%)
        var_95 = np.percentile(daily_returns, 5)
        
        # Expected Shortfall
        expected_shortfall = np.mean([r for r in daily_returns if r <= var_95])
        
        return {
            'sharpe_ratio': sharpe_ratio,
            'max_drawdown': max_drawdown,
            'var_95': var_95,
            'expected_shortfall': expected_shortfall
        }
        
    def save_state(self, filepath: str):
        """
        Save bankroll state to file
        """
        state = {
            'current_bankroll': self.current_bankroll,
            'active_bets': self.active_bets,
            'bet_history': self.bet_history,
            'timestamp': datetime.now().isoformat()
        }
        
        with open(filepath, 'w') as f:
            json.dump(state, f, indent=2, default=str)
            
        logger.info(f"Bankroll state saved to {filepath}")
        
    def load_state(self, filepath: str):
        """
        Load bankroll state from file
        """
        try:
            with open(filepath, 'r') as f:
                state = json.load(f)
                
            self.current_bankroll = state['current_bankroll']
            self.active_bets = state['active_bets']
            self.bet_history = state['bet_history']
            
            logger.info(f"Bankroll state loaded from {filepath}")
            
        except Exception as e:
            logger.error(f"Failed to load bankroll state: {e}")
