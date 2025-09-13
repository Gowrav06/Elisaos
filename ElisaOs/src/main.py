"""
Main entry point for Sports Betting AI Agent
"""

import asyncio
import logging
import sys
from pathlib import Path

# Add src to path
sys.path.append(str(Path(__file__).parent))

from config.settings import settings
from agent.sports_agent import SportsBettingAgent

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('data/logs/sports_betting_agent.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

async def main():
    """Main entry point"""
    logger.info("Starting Sports Betting AI Agent")
    
    try:
        # Initialize agent
        agent = SportsBettingAgent(settings)
        
        # Start the agent
        await agent.start()
        
    except KeyboardInterrupt:
        logger.info("Received interrupt signal, shutting down...")
    except Exception as e:
        logger.error(f"Fatal error: {e}")
        raise
    finally:
        logger.info("Sports Betting AI Agent stopped")

if __name__ == "__main__":
    asyncio.run(main())
