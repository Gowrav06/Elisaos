import torch
import torch.nn as nn
import numpy as np
from typing import Dict, List, Tuple
import logging

logger = logging.getLogger(__name__)

class LSTMPredictor(nn.Module):
    """
    LSTM-based sports prediction model
    """
    
    def __init__(self, config):
        super().__init__()
        self.config = config
        
        # Model architecture
        self.hidden_size = config.lstm_hidden_size
        self.num_layers = config.lstm_layers
        self.dropout_rate = config.dropout_rate
        
        # Input features: team stats, recent form, injuries, etc.
        self.input_size = 50  # Adjust based on feature engineering
        
        # LSTM layers
        self.lstm = nn.LSTM(
            input_size=self.input_size,
            hidden_size=self.hidden_size,
            num_layers=self.num_layers,
            dropout=self.dropout_rate if self.num_layers > 1 else 0,
            batch_first=True
        )
        
        # Attention mechanism
        self.attention = nn.MultiheadAttention(
            embed_dim=self.hidden_size,
            num_heads=8,
            dropout=self.dropout_rate
        )
        
        # Output layers
        self.fc1 = nn.Linear(self.hidden_size, 64)
        self.fc2 = nn.Linear(64, 32)
        self.fc3 = nn.Linear(32, 1)
        
        self.dropout = nn.Dropout(self.dropout_rate)
        self.activation = nn.ReLU()
        self.sigmoid = nn.Sigmoid()
        
    def forward(self, x):
        """
        Forward pass through the LSTM model
        """
        # x shape: (batch_size, sequence_length, input_size)
        batch_size = x.size(0)
        
        # Initialize hidden state
        h0 = torch.zeros(self.num_layers, batch_size, self.hidden_size).to(x.device)
        c0 = torch.zeros(self.num_layers, batch_size, self.hidden_size).to(x.device)
        
        # LSTM forward pass
        lstm_out, (hn, cn) = self.lstm(x, (h0, c0))
        
        # Apply attention mechanism
        # Transpose for attention: (seq_len, batch_size, hidden_size)
        lstm_out_t = lstm_out.transpose(0, 1)
        attn_out, _ = self.attention(lstm_out_t, lstm_out_t, lstm_out_t)
        
        # Take the last output
        last_output = attn_out[-1]  # (batch_size, hidden_size)
        
        # Fully connected layers
        x = self.dropout(self.activation(self.fc1(last_output)))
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
        Train the LSTM model
        """
        logger.info("Training LSTM model")
        
        # Setup training
        criterion = nn.BCELoss()
        optimizer = torch.optim.Adam(self.parameters(), lr=self.config.learning_rate)
        scheduler = torch.optim.lr_scheduler.ReduceLROnPlateau(optimizer, patience=5)
        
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
            scheduler.step(val_loss)
            
            # Early stopping
            if val_loss < best_val_loss:
                best_val_loss = val_loss
                patience_counter = 0
                # Save best model
                torch.save(self.state_dict(), 'data/models/lstm_best.pth')
            else:
                patience_counter += 1
                
            if patience_counter >= 10:
                logger.info(f"Early stopping at epoch {epoch}")
                break
                
            if epoch % 10 == 0:
                logger.info(f"Epoch {epoch}: Train Loss: {train_loss:.4f}, Val Loss: {val_loss:.4f}")
                
        logger.info("LSTM training completed")
        
    def load_pretrained(self, model_path: str):
        """
        Load pretrained model weights
        """
        try:
            self.load_state_dict(torch.load(model_path, map_location=self.device))
            logger.info(f"Loaded pretrained LSTM model from {model_path}")
        except Exception as e:
            logger.error(f"Failed to load pretrained model: {e}")
            
    def get_feature_importance(self, features: torch.Tensor) -> np.ndarray:
        """
        Calculate feature importance using gradient-based methods
        """
        self.eval()
        features.requires_grad_(True)
        
        # Forward pass
        output = self.forward(features.unsqueeze(0))
        
        # Backward pass to get gradients
        output.backward()
        
        # Get feature importance from gradients
        importance = torch.abs(features.grad).cpu().numpy()
        
        return importance
