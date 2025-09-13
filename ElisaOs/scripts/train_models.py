#!/usr/bin/env python3
"""
Model training script for Sports Betting AI Agent
"""

import asyncio
import logging
from pathlib import Path
import sys

# Add src to path
sys.path.append(str(Path(__file__).parent.parent / "src"))

from config.settings import settings
from models.lstm_predictor import LSTMPredictor
from models.transformer_model import TransformerModel

logger = logging.getLogger(__name__)

async def train_models():
    """Train all ML models"""
    logger.info("Starting model training...")
    
    try:
        # Train LSTM model
        await train_lstm_model()
        
        # Train Transformer model
        await train_transformer_model()
        
        logger.info("Model training completed successfully")
        
    except Exception as e:
        logger.error(f"Model training failed: {e}")
        raise

async def train_lstm_model():
    """Train LSTM model"""
    logger.info("Training LSTM model...")
    
    # Initialize model
    lstm_model = LSTMPredictor(settings.model)
    
    # Load training data (mock for now)
    train_data = load_training_data()
    val_data = load_validation_data()
    
    # Train model
    lstm_model.train_model(train_data, val_data)
    
    logger.info("LSTM model training completed")

async def train_transformer_model():
    """Train Transformer model"""
    logger.info("Training Transformer model...")
    
    # Initialize model
    transformer_model = TransformerModel(settings.model)
    
    # Load training data (mock for now)
    train_data = load_training_data()
    val_data = load_validation_data()
    
    # Train model
    transformer_model.train_model(train_data, val_data)
    
    logger.info("Transformer model training completed")

def load_training_data():
    """Load training data"""
    # Mock data loading - replace with actual data loading
    return {
        'dataloader': None,  # Would be actual DataLoader
        'features': None,
        'targets': None
    }

def load_validation_data():
    """Load validation data"""
    # Mock data loading - replace with actual data loading
    return {
        'dataloader': None,  # Would be actual DataLoader
        'features': None,
        'targets': None
    }

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    asyncio.run(train_models())
