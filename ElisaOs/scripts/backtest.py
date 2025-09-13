#!/usr/bin/env python3
"""
Backtesting script for Sports Betting AI Agent
"""

import asyncio
import logging
from pathlib import Path
import sys
from datetime import datetime, timedelta

# Add src to path
sys.path.append(str(Path(__file__).parent.parent / "src"))

from config.settings import settings
from agent.sports_agent import SportsBettingAgent

logger = logging.getLogger(__name__)

async def run_backtest():
    """Run backtesting simulation"""
    logger.info("Starting backtesting simulation...")
    
    try:
        # Initialize agent
        agent = SportsBettingAgent(settings)
        
        # Set backtest mode
        agent.backtest_mode = True
        
        # Load historical data
        historical_data = await load_historical_data()
        
        # Run simulation
        results = await simulate_trading(agent, historical_data)
        
        # Generate report
        await generate_backtest_report(results)
        
        logger.info("Backtesting completed successfully")
        
    except Exception as e:
        logger.error(f"Backtesting failed: {e}")
        raise

async def load_historical_data():
    """Load historical data for backtesting"""
    logger.info("Loading historical data...")
    
    # Mock historical data - replace with actual data loading
    start_date = datetime.now() - timedelta(days=365)
    end_date = datetime.now()
    
    historical_data = {
        'games': [],
        'odds': [],
        'outcomes': []
    }
    
    # Generate mock data
    current_date = start_date
    while current_date < end_date:
        # Mock game data
        game = {
            'id': f"game_{current_date.strftime('%Y%m%d')}",
            'date': current_date,
            'home_team': 'Team A',
            'away_team': 'Team B',
            'sport': 'football'
        }
        historical_data['games'].append(game)
        
        current_date += timedelta(days=1)
    
    logger.info(f"Loaded {len(historical_data['games'])} historical games")
    return historical_data

async def simulate_trading(agent, historical_data):
    """Simulate trading with historical data"""
    logger.info("Simulating trading...")
    
    results = {
        'total_bets': 0,
        'winning_bets': 0,
        'total_profit': 0.0,
        'max_drawdown': 0.0,
        'sharpe_ratio': 0.0
    }
    
    # Simulate trading for each historical game
    for game in historical_data['games']:
        try:
            # Run analysis cycle for this game
            await agent._analysis_cycle()
            
            # Record results
            results['total_bets'] += 1
            
            # Mock outcome (replace with actual outcome data)
            if game['id'].endswith('1'):  # Simple mock logic
                results['winning_bets'] += 1
                results['total_profit'] += 100.0
            else:
                results['total_profit'] -= 50.0
                
        except Exception as e:
            logger.error(f"Error simulating game {game['id']}: {e}")
            continue
    
    # Calculate metrics
    if results['total_bets'] > 0:
        results['win_rate'] = results['winning_bets'] / results['total_bets']
        results['roi'] = results['total_profit'] / (results['total_bets'] * 100) * 100
    
    logger.info(f"Simulation completed: {results}")
    return results

async def generate_backtest_report(results):
    """Generate backtesting report"""
    logger.info("Generating backtest report...")
    
    report = f"""
    Backtesting Report
    =================
    
    Total Bets: {results['total_bets']}
    Winning Bets: {results['winning_bets']}
    Win Rate: {results.get('win_rate', 0):.2%}
    Total Profit: ${results['total_profit']:.2f}
    ROI: {results.get('roi', 0):.2f}%
    Max Drawdown: {results['max_drawdown']:.2f}%
    Sharpe Ratio: {results['sharpe_ratio']:.2f}
    
    """
    
    # Save report to file
    report_file = Path("data/logs/backtest_report.txt")
    report_file.parent.mkdir(parents=True, exist_ok=True)
    
    with open(report_file, 'w') as f:
        f.write(report)
    
    logger.info(f"Backtest report saved to {report_file}")
    print(report)

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    asyncio.run(run_backtest())
