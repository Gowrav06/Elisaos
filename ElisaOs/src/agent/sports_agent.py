import asyncio
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple

from ..data.collectors.sports_api_collector import SportsAPICollector
from ..data.collectors.odds_collector import OddsCollector
from ..data.processors.data_preprocessor import DataPreprocessor
from ..models.ensemble_model import EnsembleModel
from ..betting.strategy.kelly_criterion import KellyCriterion
from ..betting.strategy.bankroll_manager import BankrollManager
from ..analysis.value_calculator import ValueCalculator
from ..analysis.performance_tracker import PerformanceTracker
from .decision_engine import DecisionEngine

logger = logging.getLogger(__name__)

class SportsBettingAgent:
    """
    Main Sports Betting AI Agent orchestrating all components
    """
    
    def __init__(self, config):
        self.config = config
        self.is_running = False
        
        # Initialize components
        self.sports_collector = SportsAPICollector(config)
        self.odds_collector = OddsCollector(config)
        self.preprocessor = DataPreprocessor()
        self.model = EnsembleModel(config.model)
        self.kelly_calculator = KellyCriterion()
        self.bankroll_manager = BankrollManager(config.betting)
        self.value_calculator = ValueCalculator()
        self.performance_tracker = PerformanceTracker()
        self.decision_engine = DecisionEngine(config)
        
    async def start(self):
        """Start the agent main loop"""
        logger.info("Starting Sports Betting AI Agent")
        self.is_running = True
        
        while self.is_running:
            try:
                await self._analysis_cycle()
                await asyncio.sleep(300)  # 5-minute cycle
            except Exception as e:
                logger.error(f"Error in analysis cycle: {e}")
                await asyncio.sleep(60)  # Wait 1 minute before retry
                
    async def stop(self):
        """Stop the agent"""
        logger.info("Stopping Sports Betting AI Agent")
        self.is_running = False
        
    async def _analysis_cycle(self):
        """Main analysis and decision cycle"""
        logger.info("Starting analysis cycle")
        
        # Step 1: Data Collection
        sports_data = await self._collect_sports_data()
        odds_data = await self._collect_odds_data()
        
        # Step 2: Data Processing
        processed_data = await self._process_data(sports_data, odds_data)
        
        # Step 3: Prediction
        predictions = await self._generate_predictions(processed_data)
        
        # Step 4: Value Analysis
        opportunities = await self._analyze_value(predictions, odds_data)
        
        # Step 5: Decision Making
        decisions = await self._make_betting_decisions(opportunities)
        
        # Step 6: Execute Bets
        if decisions:
            await self._execute_bets(decisions)
            
        # Step 7: Track Performance
        await self._update_performance_tracking()
        
    async def _collect_sports_data(self) -> Dict:
        """Collect sports data from various sources"""
        logger.info("Collecting sports data")
        
        tasks = []
        for sport in self.config.supported_sports:
            tasks.append(self.sports_collector.collect_sport_data(sport))
            
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        sports_data = {}
        for sport, result in zip(self.config.supported_sports, results):
            if isinstance(result, Exception):
                logger.error(f"Failed to collect data for {sport}: {result}")
                continue
            sports_data[sport] = result
            
        return sports_data
        
    async def _collect_odds_data(self) -> Dict:
        """Collect odds data from bookmakers"""
        logger.info("Collecting odds data")
        return await self.odds_collector.collect_all_odds()
        
    async def _process_data(self, sports_data: Dict, odds_data: Dict) -> Dict:
        """Process and prepare data for ML models"""
        logger.info("Processing data")
        return await self.preprocessor.process_all(sports_data, odds_data)
        
    async def _generate_predictions(self, processed_data: Dict) -> Dict:
        """Generate predictions using ML models"""
        logger.info("Generating predictions")
        return await self.model.predict_batch(processed_data)
        
    async def _analyze_value(self, predictions: Dict, odds_data: Dict) -> List[Dict]:
        """Analyze betting value opportunities"""
        logger.info("Analyzing betting value")
        return await self.value_calculator.find_value_bets(predictions, odds_data)
        
    async def _make_betting_decisions(self, opportunities: List[Dict]) -> List[Dict]:
        """Make final betting decisions"""
        logger.info("Making betting decisions")
        return await self.decision_engine.evaluate_opportunities(opportunities)
        
    async def _execute_bets(self, decisions: List[Dict]):
        """Execute approved betting decisions"""
        logger.info(f"Executing {len(decisions)} bets")
        # Implementation depends on chosen broker (Solana, traditional, etc.)
        pass
        
    async def _update_performance_tracking(self):
        """Update performance metrics and model feedback"""
        logger.info("Updating performance tracking")
        await self.performance_tracker.update_metrics()
