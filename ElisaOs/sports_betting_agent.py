"""
Sports Betting AI Agent for ElizaOS
Analyzes sports data, applies deep learning models, and makes automated betting decisions
"""

import asyncio
import logging
import yaml
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from datetime import datetime, timedelta
import numpy as np
import pandas as pd
from pathlib import Path

from elizaos.agent import Agent
from elizaos.memory import Memory
from elizaos.tools import Tool

from data_ingestion import SportsDataIngestion
from prediction_models import PredictionEngine
from odds_analysis import OddsAnalyzer
from risk_management import RiskManager
from solana_integration import SolanaBetting
from performance_tracker import PerformanceTracker


@dataclass
class BettingDecision:
    """Represents a betting decision with all relevant information"""
    match_id: str
    bet_type: str  # 'moneyline', 'spread', 'total'
    prediction: float  # predicted probability
    confidence: float  # model confidence
    odds: float
    expected_value: float
    stake_size: float
    reasoning: str
    timestamp: datetime


class SportsBettingAgent(Agent):
    """Main Sports Betting AI Agent"""
    
    def __init__(self, config_path: str = "config.yaml"):
        """Initialize the sports betting agent"""
        super().__init__()
        
        # Load configuration
        with open(config_path, 'r') as f:
            self.config = yaml.safe_load(f)
        
        # Initialize components
        self.data_ingestion = SportsDataIngestion(self.config['data_sources'])
        self.prediction_engine = PredictionEngine(self.config['models'])
        self.odds_analyzer = OddsAnalyzer()
        self.risk_manager = RiskManager(self.config['models']['risk_management'])
        self.solana_betting = SolanaBetting(self.config['solana'])
        self.performance_tracker = PerformanceTracker(self.config['tracking'])
        
        # Setup logging
        self._setup_logging()
        
        # Agent state
        self.current_bankroll = 10000.0  # Starting bankroll
        self.active_bets = {}
        self.pending_decisions = []
        
        # Register tools
        self._register_tools()
    
    def _setup_logging(self):
        """Setup logging configuration"""
        logging.basicConfig(
            level=getattr(logging, self.config['logging']['level']),
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(self.config['logging']['file']),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
    
    def _register_tools(self):
        """Register agent tools"""
        self.tools = {
            'analyze_sports_data': self._analyze_sports_data,
            'get_betting_odds': self._get_betting_odds,
            'calculate_expected_value': self._calculate_expected_value,
            'place_bet': self._place_bet,
            'check_performance': self._check_performance,
            'update_models': self._update_models
        }
    
    async def run_analysis_cycle(self):
        """Main analysis cycle - runs continuously"""
        self.logger.info("Starting sports betting analysis cycle")
        
        while True:
            try:
                # Step 1: Gather sports data
                await self._gather_sports_data()
                
                # Step 2: Run predictions
                predictions = await self._run_predictions()
                
                # Step 3: Analyze odds and find opportunities
                opportunities = await self._find_betting_opportunities(predictions)
                
                # Step 4: Make betting decisions
                decisions = await self._make_betting_decisions(opportunities)
                
                # Step 5: Execute bets
                await self._execute_bets(decisions)
                
                # Step 6: Update performance tracking
                await self._update_performance_tracking()
                
                # Wait before next cycle
                await asyncio.sleep(300)  # 5 minutes
                
            except Exception as e:
                self.logger.error(f"Error in analysis cycle: {e}")
                await asyncio.sleep(60)  # Wait 1 minute on error
    
    async def _gather_sports_data(self):
        """Gather sports data from various sources"""
        self.logger.info("Gathering sports data...")
        
        # Get live games
        live_games = await self.data_ingestion.get_live_games()
        
        # Get historical data
        historical_data = await self.data_ingestion.get_historical_data()
        
        # Get player/team news
        news_data = await self.data_ingestion.get_news_data()
        
        # Get injury reports
        injury_data = await self.data_ingestion.get_injury_reports()
        
        self.logger.info(f"Gathered data for {len(live_games)} live games")
        return {
            'live_games': live_games,
            'historical_data': historical_data,
            'news_data': news_data,
            'injury_data': injury_data
        }
    
    async def _run_predictions(self, data: Dict = None):
        """Run deep learning models to generate predictions"""
        self.logger.info("Running prediction models...")
        
        if data is None:
            data = await self._gather_sports_data()
        
        predictions = {}
        
        for game in data['live_games']:
            # Prepare features for prediction
            features = self.prediction_engine.prepare_features(
                game, data['historical_data'], data['news_data'], data['injury_data']
            )
            
            # Run ensemble prediction
            prediction = await self.prediction_engine.predict(features)
            predictions[game['id']] = prediction
        
        self.logger.info(f"Generated predictions for {len(predictions)} games")
        return predictions
    
    async def _find_betting_opportunities(self, predictions: Dict):
        """Find betting opportunities with positive expected value"""
        self.logger.info("Analyzing betting opportunities...")
        
        opportunities = []
        
        for game_id, prediction in predictions.items():
            # Get current odds from multiple sportsbooks
            odds_data = await self.odds_analyzer.get_odds_comparison(game_id)
            
            # Calculate expected value for each bet type
            for bet_type in ['moneyline', 'spread', 'total']:
                if bet_type in odds_data:
                    ev = self.odds_analyzer.calculate_expected_value(
                        prediction[bet_type], odds_data[bet_type]
                    )
                    
                    if ev > 0.05:  # Minimum 5% expected value
                        opportunities.append({
                            'game_id': game_id,
                            'bet_type': bet_type,
                            'prediction': prediction[bet_type],
                            'odds': odds_data[bet_type],
                            'expected_value': ev,
                            'confidence': prediction['confidence']
                        })
        
        self.logger.info(f"Found {len(opportunities)} betting opportunities")
        return opportunities
    
    async def _make_betting_decisions(self, opportunities: List[Dict]):
        """Make final betting decisions using risk management"""
        self.logger.info("Making betting decisions...")
        
        decisions = []
        
        for opp in opportunities:
            # Check if we meet confidence threshold
            if opp['confidence'] < self.config['models']['prediction']['confidence_threshold']:
                continue
            
            # Calculate optimal stake size using Kelly criterion
            stake_size = self.risk_manager.calculate_stake_size(
                opp['expected_value'], 
                opp['odds'], 
                self.current_bankroll
            )
            
            # Check if stake size is within limits
            if stake_size < 10.0:  # Minimum bet size
                continue
            
            decision = BettingDecision(
                match_id=opp['game_id'],
                bet_type=opp['bet_type'],
                prediction=opp['prediction'],
                confidence=opp['confidence'],
                odds=opp['odds'],
                expected_value=opp['expected_value'],
                stake_size=stake_size,
                reasoning=f"High confidence ({opp['confidence']:.2f}) prediction with {opp['expected_value']:.2f} EV",
                timestamp=datetime.now()
            )
            
            decisions.append(decision)
        
        self.logger.info(f"Made {len(decisions)} betting decisions")
        return decisions
    
    async def _execute_bets(self, decisions: List[BettingDecision]):
        """Execute betting decisions on Solana"""
        self.logger.info("Executing betting decisions...")
        
        for decision in decisions:
            try:
                # Place bet on Solana
                tx_hash = await self.solana_betting.place_bet(
                    match_id=decision.match_id,
                    bet_type=decision.bet_type,
                    stake_amount=decision.stake_size,
                    odds=decision.odds
                )
                
                # Track the bet
                self.active_bets[tx_hash] = decision
                self.current_bankroll -= decision.stake_size
                
                self.logger.info(f"Placed bet: {decision.match_id} - {decision.bet_type} - ${decision.stake_size:.2f}")
                
            except Exception as e:
                self.logger.error(f"Failed to place bet: {e}")
    
    async def _update_performance_tracking(self):
        """Update performance tracking and model learning"""
        self.logger.info("Updating performance tracking...")
        
        # Check for settled bets
        settled_bets = await self.solana_betting.get_settled_bets()
        
        for bet in settled_bets:
            if bet['tx_hash'] in self.active_bets:
                decision = self.active_bets[bet['tx_hash']]
                
                # Record outcome
                await self.performance_tracker.record_bet_outcome(
                    decision, bet['outcome'], bet['payout']
                )
                
                # Update bankroll
                self.current_bankroll += bet['payout']
                
                # Remove from active bets
                del self.active_bets[bet['tx_hash']]
        
        # Update model performance
        await self.prediction_engine.update_models()
        
        # Generate performance report
        report = await self.performance_tracker.generate_report()
        self.logger.info(f"Performance Report: {report}")
    
    # Tool implementations
    async def _analyze_sports_data(self, game_id: str) -> Dict:
        """Tool: Analyze sports data for a specific game"""
        data = await self._gather_sports_data()
        return {
            'game_id': game_id,
            'analysis': 'Comprehensive sports data analysis completed',
            'data_points': len(data['live_games'])
        }
    
    async def _get_betting_odds(self, game_id: str) -> Dict:
        """Tool: Get current betting odds for a game"""
        odds = await self.odds_analyzer.get_odds_comparison(game_id)
        return odds
    
    async def _calculate_expected_value(self, prediction: float, odds: float) -> float:
        """Tool: Calculate expected value of a bet"""
        return self.odds_analyzer.calculate_expected_value(prediction, odds)
    
    async def _place_bet(self, match_id: str, bet_type: str, stake: float) -> str:
        """Tool: Place a bet"""
        try:
            tx_hash = await self.solana_betting.place_bet(match_id, bet_type, stake, 1.5)
            return f"Bet placed successfully: {tx_hash}"
        except Exception as e:
            return f"Failed to place bet: {e}"
    
    async def _check_performance(self) -> Dict:
        """Tool: Check current performance metrics"""
        return await self.performance_tracker.generate_report()
    
    async def _update_models(self) -> str:
        """Tool: Update prediction models"""
        await self.prediction_engine.update_models()
        return "Models updated successfully"
    
    async def start(self):
        """Start the sports betting agent"""
        self.logger.info("Starting Sports Betting AI Agent...")
        
        # Initialize components
        await self.data_ingestion.initialize()
        await self.prediction_engine.initialize()
        await self.solana_betting.initialize()
        await self.performance_tracker.initialize()
        
        # Start main analysis cycle
        await self.run_analysis_cycle()
    
    async def stop(self):
        """Stop the sports betting agent"""
        self.logger.info("Stopping Sports Betting AI Agent...")
        # Cleanup resources
        await self.data_ingestion.cleanup()
        await self.prediction_engine.cleanup()
        await self.solana_betting.cleanup()


# Main execution
async def main():
    """Main entry point"""
    agent = SportsBettingAgent()
    
    try:
        await agent.start()
    except KeyboardInterrupt:
        print("Shutting down...")
        await agent.stop()


if __name__ == "__main__":
    asyncio.run(main())
