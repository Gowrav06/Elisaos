import os
from dataclasses import dataclass
from typing import Dict, List, Optional

@dataclass
class DatabaseConfig:
    host: str = os.getenv("DB_HOST", "localhost")
    port: int = int(os.getenv("DB_PORT", "5432"))
    name: str = os.getenv("DB_NAME", "sports_betting")
    user: str = os.getenv("DB_USER", "postgres")
    password: str = os.getenv("DB_PASSWORD", "")

@dataclass
class RedisConfig:
    host: str = os.getenv("REDIS_HOST", "localhost")
    port: int = int(os.getenv("REDIS_PORT", "6379"))
    db: int = int(os.getenv("REDIS_DB", "0"))

@dataclass
class SolanaConfig:
    rpc_url: str = os.getenv("SOLANA_RPC", "https://api.mainnet-beta.solana.com")
    private_key: str = os.getenv("SOLANA_PRIVATE_KEY", "")
    program_id: str = os.getenv("BETTING_PROGRAM_ID", "")

@dataclass
class ModelConfig:
    lstm_hidden_size: int = 128
    lstm_layers: int = 2
    transformer_heads: int = 8
    dropout_rate: float = 0.2
    learning_rate: float = 0.001
    batch_size: int = 32

@dataclass
class BettingConfig:
    max_bet_percentage: float = 0.05  # 5% of bankroll
    min_confidence: float = 0.65      # 65% confidence threshold
    min_expected_value: float = 0.02  # 2% minimum EV
    kelly_fraction: float = 0.25      # Conservative Kelly

@dataclass
class Settings:
    debug: bool = os.getenv("DEBUG", "False").lower() == "true"
    environment: str = os.getenv("ENVIRONMENT", "development")
    
    database: DatabaseConfig = DatabaseConfig()
    redis: RedisConfig = RedisConfig()
    solana: SolanaConfig = SolanaConfig()
    model: ModelConfig = ModelConfig()
    betting: BettingConfig = BettingConfig()
    
    # API Keys
    sports_api_key: str = os.getenv("SPORTS_API_KEY", "")
    odds_api_key: str = os.getenv("ODDS_API_KEY", "")
    
    # Supported sports and markets
    supported_sports: List[str] = ["football", "basketball", "baseball", "hockey"]
    supported_markets: List[str] = ["moneyline", "spread", "totals"]

settings = Settings()
