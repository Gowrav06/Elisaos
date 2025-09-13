import pytest
import torch
import numpy as np
from unittest.mock import Mock

# Add src to path
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent / "src"))

from models.lstm_predictor import LSTMPredictor
from models.transformer_model import TransformerModel
from models.ensemble_model import EnsembleModel

class TestLSTMPredictor:
    """Test LSTM predictor model"""
    
    def test_model_initialization(self):
        """Test model initialization"""
        config = Mock()
        config.lstm_hidden_size = 64
        config.lstm_layers = 2
        config.dropout_rate = 0.2
        
        model = LSTMPredictor(config)
        assert model is not None
        assert model.hidden_size == 64
        assert model.num_layers == 2
        
    def test_forward_pass(self):
        """Test forward pass"""
        config = Mock()
        config.lstm_hidden_size = 64
        config.lstm_layers = 2
        config.dropout_rate = 0.2
        
        model = LSTMPredictor(config)
        
        # Create dummy input
        batch_size = 2
        seq_len = 10
        input_size = 50
        
        x = torch.randn(batch_size, seq_len, input_size)
        output = model(x)
        
        assert output.shape == (batch_size, 1)
        assert torch.all(output >= 0) and torch.all(output <= 1)  # Sigmoid output

class TestTransformerModel:
    """Test Transformer model"""
    
    def test_model_initialization(self):
        """Test model initialization"""
        config = Mock()
        config.transformer_heads = 8
        config.dropout_rate = 0.2
        
        model = TransformerModel(config)
        assert model is not None
        assert model.num_heads == 8
        
    def test_forward_pass(self):
        """Test forward pass"""
        config = Mock()
        config.transformer_heads = 8
        config.dropout_rate = 0.2
        
        model = TransformerModel(config)
        
        # Create dummy input
        batch_size = 2
        seq_len = 10
        input_size = 50
        
        x = torch.randn(batch_size, seq_len, input_size)
        output = model(x)
        
        assert output.shape == (batch_size, 1)
        assert torch.all(output >= 0) and torch.all(output <= 1)  # Sigmoid output

class TestEnsembleModel:
    """Test Ensemble model"""
    
    def test_model_initialization(self):
        """Test model initialization"""
        config = Mock()
        config.lstm_hidden_size = 64
        config.lstm_layers = 2
        config.transformer_heads = 8
        config.dropout_rate = 0.2
        
        model = EnsembleModel(config)
        assert model is not None
        assert 'lstm' in model.ensemble_weights
        assert 'transformer' in model.ensemble_weights
        
    def test_confidence_calculation(self):
        """Test confidence calculation"""
        config = Mock()
        config.lstm_hidden_size = 64
        config.lstm_layers = 2
        config.transformer_heads = 8
        config.dropout_rate = 0.2
        
        model = EnsembleModel(config)
        
        # Test high agreement (high confidence)
        pred1, pred2 = 0.6, 0.65
        confidence = model._calculate_confidence(pred1, pred2)
        assert confidence > 0.5
        
        # Test low agreement (low confidence)
        pred1, pred2 = 0.2, 0.8
        confidence = model._calculate_confidence(pred1, pred2)
        assert confidence < 0.5

if __name__ == "__main__":
    pytest.main([__file__])
