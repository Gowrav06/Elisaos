import torch
import torch.nn as nn
import numpy as np
from typing import Dict, List, Tuple
import logging

logger = logging.getLogger(__name__)

class TransformerModel(nn.Module):
    """
    Transformer-based sports prediction model
    """
    
    def __init__(self, config):
        super().__init__()
        self.config = config
        
        # Model parameters
        self.input_size = 50  # Adjust based on feature engineering
        self.hidden_size = 128
        self.num_heads = config.transformer_heads
        self.num_layers = 4
        self.dropout_rate = config.dropout_rate
        
        # Input projection
        self.input_projection = nn.Linear(self.input_size, self.hidden_size)
        
        # Positional encoding
        self.pos_encoding = PositionalEncoding(self.hidden_size, self.dropout_rate)
        
        # Transformer encoder
        encoder_layer = nn.TransformerEncoderLayer(
            d_model=self.hidden_size,
            nhead=self.num_heads,
            dim_feedforward=self.hidden_size * 4,
            dropout=self.dropout_rate,
            batch_first=True
        )
        self.transformer_encoder = nn.TransformerEncoder(
            encoder_layer,
            num_layers=self.num_layers
        )
        
        # Output layers
        self.global_pool = nn.AdaptiveAvgPool1d(1)
        self.fc1 = nn.Linear(self.hidden_size, 64)
        self.fc2 = nn.Linear(64, 32)
        self.fc3 = nn.Linear(32, 1)
        
        self.dropout = nn.Dropout(self.dropout_rate)
        self.activation = nn.ReLU()
        self.sigmoid = nn.Sigmoid()
        
    def forward(self, x):
        """
        Forward pass through the Transformer model
        """
        # x shape: (batch_size, sequence_length, input_size)
        batch_size, seq_len, _ = x.shape
        
        # Input projection
        x = self.input_projection(x)  # (batch_size, seq_len, hidden_size)
        
        # Add positional encoding
        x = self.pos_encoding(x)
        
        # Transformer encoder
        transformer_out = self.transformer_encoder(x)  # (batch_size, seq_len, hidden_size)
        
        # Global pooling
        pooled = self.global_pool(transformer_out.transpose(1, 2))  # (batch_size, hidden_size, 1)
        pooled = pooled.squeeze(-1)  # (batch_size, hidden_size)
        
        # Fully connected layers
        x = self.dropout(self.activation(self.fc1(pooled)))
        x = self.dropout(self.activation(self.fc2(x)))
        x = self.sigmoid(self.fc3(x))
        
        return x
        
    def predict_probability(self, features: torch.Tensor) -> float:
        """
        Predict win probability for a single game
        """
        self.eval()
        with torch.no_grad():
            prediction = self.forward(features.unsqueeze(0))
            return prediction.item()
            
    def train_model(self, train_data: Dict, val_data: Dict):
        """
        Train the Transformer model
        """
        logger.info("Training Transformer model")
        
        # Setup training
        criterion = nn.BCELoss()
        optimizer = torch.optim.AdamW(self.parameters(), lr=self.config.learning_rate, weight_decay=0.01)
        scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=50)
        
        # Training loop
        best_val_loss = float('inf')
        patience_counter = 0
        
        for epoch in range(100):  # Max epochs
            # Training phase
            self.train()
            train_loss = 0.0
            
            for batch in train_data['dataloader']:
                features, targets = batch
                features = features.to(self.device)
                targets = targets.to(self.device)
                
                optimizer.zero_grad()
                outputs = self.forward(features)
                loss = criterion(outputs, targets)
                loss.backward()
                
                # Gradient clipping
                torch.nn.utils.clip_grad_norm_(self.parameters(), max_norm=1.0)
                
                optimizer.step()
                train_loss += loss.item()
                
            # Validation phase
            self.eval()
            val_loss = 0.0
            
            with torch.no_grad():
                for batch in val_data['dataloader']:
                    features, targets = batch
                    features = features.to(self.device)
                    targets = targets.to(self.device)
                    
                    outputs = self.forward(features)
                    loss = criterion(outputs, targets)
                    val_loss += loss.item()
                    
            # Update learning rate
            scheduler.step()
            
            # Early stopping
            if val_loss < best_val_loss:
                best_val_loss = val_loss
                patience_counter = 0
                # Save best model
                torch.save(self.state_dict(), 'data/models/transformer_best.pth')
            else:
                patience_counter += 1
                
            if patience_counter >= 10:
                logger.info(f"Early stopping at epoch {epoch}")
                break
                
            if epoch % 10 == 0:
                logger.info(f"Epoch {epoch}: Train Loss: {train_loss:.4f}, Val Loss: {val_loss:.4f}")
                
        logger.info("Transformer training completed")
        
    def load_pretrained(self, model_path: str):
        """
        Load pretrained model weights
        """
        try:
            self.load_state_dict(torch.load(model_path, map_location=self.device))
            logger.info(f"Loaded pretrained Transformer model from {model_path}")
        except Exception as e:
            logger.error(f"Failed to load pretrained model: {e}")
            
    def get_attention_weights(self, features: torch.Tensor) -> torch.Tensor:
        """
        Get attention weights for interpretability
        """
        self.eval()
        
        with torch.no_grad():
            # Input projection
            x = self.input_projection(features.unsqueeze(0))
            x = self.pos_encoding(x)
            
            # Get attention weights from first layer
            first_layer = self.transformer_encoder.layers[0]
            attn_output, attn_weights = first_layer.self_attn(
                x, x, x, need_weights=True
            )
            
            return attn_weights


class PositionalEncoding(nn.Module):
    """
    Positional encoding for Transformer model
    """
    
    def __init__(self, d_model: int, dropout: float = 0.1, max_len: int = 5000):
        super().__init__()
        self.dropout = nn.Dropout(p=dropout)
        
        pe = torch.zeros(max_len, d_model)
        position = torch.arange(0, max_len, dtype=torch.float).unsqueeze(1)
        div_term = torch.exp(torch.arange(0, d_model, 2).float() * (-np.log(10000.0) / d_model))
        
        pe[:, 0::2] = torch.sin(position * div_term)
        pe[:, 1::2] = torch.cos(position * div_term)
        pe = pe.unsqueeze(0).transpose(0, 1)
        
        self.register_buffer('pe', pe)
        
    def forward(self, x):
        x = x + self.pe[:x.size(1), :].transpose(0, 1)
        return self.dropout(x)
