#!/usr/bin/env python3
"""
Database setup script for Sports Betting AI Agent
"""

import asyncio
import logging
from pathlib import Path
import sys

# Add src to path
sys.path.append(str(Path(__file__).parent.parent / "src"))

from config.settings import settings

logger = logging.getLogger(__name__)

async def setup_database():
    """Setup database tables and initial data"""
    logger.info("Setting up database...")
    
    # This would typically use SQLAlchemy or similar ORM
    # For now, we'll create a simple setup
    
    try:
        # Create tables
        await create_tables()
        
        # Insert initial data
        await insert_initial_data()
        
        logger.info("Database setup completed successfully")
        
    except Exception as e:
        logger.error(f"Database setup failed: {e}")
        raise

async def create_tables():
    """Create database tables"""
    logger.info("Creating database tables...")
    
    # Mock table creation - replace with actual SQLAlchemy models
    tables = [
        "games",
        "teams", 
        "players",
        "bets",
        "bet_outcomes",
        "performance_metrics"
    ]
    
    for table in tables:
        logger.info(f"Creating table: {table}")
        # Actual table creation would go here
        
async def insert_initial_data():
    """Insert initial data"""
    logger.info("Inserting initial data...")
    
    # Mock data insertion
    initial_data = {
        "sports": ["football", "basketball", "baseball", "hockey"],
        "markets": ["moneyline", "spread", "totals"],
        "bookmakers": ["draftkings", "fanduel", "betmgm", "caesars"]
    }
    
    for category, items in initial_data.items():
        logger.info(f"Inserting {category}: {items}")

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    asyncio.run(setup_database())
