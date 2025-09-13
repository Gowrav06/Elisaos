import torch
import torch.nn as nn
import numpy as np
from typing import Dict, List, Tuple
import joblib
import logging

from .lstm_predictor import LSTMPredictor
from .transformer_model import TransformerModel

logger = logging.getLogger(__name__)

class EnsembleModel:
    """
    Ensemble model combining LSTM and Transformer predictions
    """
    
    def __init__(self, config):
        self.config = config
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        
        # Initialize individual models
        self.lstm_model = LSTMPredictor(config)
        self.transformer_model = TransformerModel(config)
        
        # Ensemble weights (learned through validation)
        self.ensemble_weights = {
            'lstm': 0.4,
            'transformer': 0.6
        }
        
    async def predict_batch(self, processed_data: Dict) -> Dict:
        """
        Generate predictions for multiple games
        """
        predictions = {}
        
        for game_id, game_data in processed_data.items():
            try:
                prediction = await self._predict_single_game(game_data)
                predictions[game_id] = prediction
            except Exception as e:
                logger.error(f"Failed to predict game {game_id}: {e}")
                continue
                
        return predictions
        
    async def _predict_single_game(self, game_data: Dict) -> Dict:
        """
        Predict outcome for a single game
        """
        # Prepare input tensors
        features = torch.FloatTensor(game_data['features']).to(self.device)
        
        # Get predictions from individual models
        lstm_pred = await self._get_lstm_prediction(features)
        transformer_pred = await self._get_transformer_prediction(features)
        
        # Combine predictions
        ensemble_pred = (
            lstm_pred * self.ensemble_weights['lstm'] +
            transformer_pred * self.ensemble_weights['transformer']
        )
        
        # Calculate confidence based on agreement between models
        confidence = self._calculate_confidence(lstm_pred, transformer_pred)
        
        return {
            'win_probability': float(ensemble_pred),
            'confidence': float(confidence),
            'individual_predictions': {
                'lstm': float(lstm_pred),
                'transformer': float(transformer_pred)
            },
            'features_importance': self._get_feature_importance(game_data)
        }
        
    async def _get_lstm_prediction(self, features: torch.Tensor) -> float:
        """Get prediction from LSTM model"""
        with torch.no_grad():
            return self.lstm_model(features.unsqueeze(0)).item()
            
    async def _get_transformer_prediction(self, features: torch.Tensor) -> float:
        """Get prediction from Transformer model"""
        with torch.no_grad():
            return self.transformer_model(features.unsqueeze(0)).item()
            
    def _calculate_confidence(self, pred1: float, pred2: float) -> float:
        """
        Calculate confidence based on model agreement
        """
        # Higher confidence when models agree more closely
        disagreement = abs(pred1 - pred2)
        max_disagreement = 1.0
        
        confidence = 1.0 - (disagreement / max_disagreement)
        
        # Apply sigmoid for smoother confidence scores
        confidence = 1 / (1 + np.exp(-10 * (confidence - 0.5)))
        
        return confidence
        
    def _get_feature_importance(self, game_data: Dict) -> Dict:
        """
        Calculate feature importance for interpretability
        """
        # Placeholder for feature importance calculation
        # This could be implemented using SHAP or similar techniques
        return {
            'team_form': 0.25,
            'head_to_head': 0.20,
            'injuries': 0.15,
            'home_advantage': 0.10,
            'recent_performance': 0.30
        }
        
    def update_ensemble_weights(self, validation_results: Dict):
        """
        Update ensemble weights based on validation performance
        """
        lstm_accuracy = validation_results.get('lstm_accuracy', 0.5)
        transformer_accuracy = validation_results.get('transformer_accuracy', 0.5)
        
        total_accuracy = lstm_accuracy + transformer_accuracy
        
        if total_accuracy > 0:
            self.ensemble_weights['lstm'] = lstm_accuracy / total_accuracy
            self.ensemble_weights['transformer'] = transformer_accuracy / total_accuracy
            
        logger.info(f"Updated ensemble weights: {self.ensemble_weights}")
