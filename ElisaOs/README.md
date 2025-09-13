# Sports Betting AI Agent

A sophisticated AI-powered sports betting agent built with ElizaOS that analyzes sports data, applies deep learning models for predictions, and makes automated betting decisions with advanced risk management.

## 🚀 Features

- **Real-time Data Collection**: Gathers sports data from multiple APIs and sources
- **Deep Learning Models**: Uses LSTM and Transformer models for predictions
- **Ensemble Approach**: Combines multiple models for improved accuracy
- **Value Betting**: Identifies positive expected value opportunities
- **Risk Management**: Implements Kelly Criterion and advanced risk controls
- **Solana Integration**: Places bets on Solana blockchain
- **Performance Tracking**: Comprehensive analytics and reporting
- **Portfolio Management**: Diversified betting strategies

## 📁 Project Structure

```
sports-betting-agent/
├── README.md
├── requirements.txt
├── docker-compose.yml
├── env.example
├── config/
│   ├── __init__.py
│   └── settings.py
├── src/
│   ├── main.py
│   ├── agent/
│   │   ├── sports_agent.py
│   │   └── decision_engine.py
│   ├── data/
│   │   ├── collectors/
│   │   │   ├── sports_api_collector.py
│   │   │   ├── odds_collector.py
│   │   │   └── news_collector.py
│   │   ├── processors/
│   │   └── storage/
│   ├── models/
│   │   ├── ensemble_model.py
│   │   ├── lstm_predictor.py
│   │   └── transformer_model.py
│   ├── betting/
│   │   ├── strategy/
│   │   │   ├── kelly_criterion.py
│   │   │   ├── bankroll_manager.py
│   │   │   └── risk_manager.py
│   │   └── brokers/
│   ├── analysis/
│   │   ├── value_calculator.py
│   │   ├── odds_analyzer.py
│   │   └── performance_tracker.py
│   └── utils/
├── tests/
├── scripts/
├── data/
│   ├── raw/
│   ├── processed/
│   ├── models/
│   └── logs/
└── docs/
```

## 🛠️ Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd sports-betting-agent
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables**
   ```bash
   cp env.example .env
   # Edit .env with your API keys and configuration
   ```

4. **Set up database (optional)**
   ```bash
   docker-compose up -d postgres redis
   ```

## ⚙️ Configuration

### Environment Variables

```bash
# API Keys
SPORTS_API_KEY=your_sports_api_key_here
ODDS_API_KEY=your_odds_api_key_here

# Solana Configuration
SOLANA_RPC=https://api.mainnet-beta.solana.com
SOLANA_PRIVATE_KEY=your_private_key_here
BETTING_PROGRAM_ID=your_program_id_here

# Betting Configuration
MAX_BET_PERCENTAGE=0.05
MIN_CONFIDENCE=0.65
MIN_EXPECTED_VALUE=0.02
KELLY_FRACTION=0.25
```

### Model Configuration

The agent uses an ensemble of LSTM and Transformer models:

- **LSTM Model**: Captures temporal patterns in team performance
- **Transformer Model**: Handles complex feature interactions
- **Ensemble Weights**: Dynamically adjusted based on performance

## 🎯 Usage

### Basic Usage

```python
from src.main import main
import asyncio

# Run the agent
asyncio.run(main())
```

### Docker Deployment

```bash
# Build and run with Docker Compose
docker-compose up -d

# View logs
docker-compose logs -f sports-betting-agent
```

### Command Line Interface

```bash
# Run the agent
python src/main.py

# Run with specific configuration
python src/main.py --config custom_config.yaml
```

## 🧠 AI Models

### LSTM Predictor
- **Architecture**: Multi-layer LSTM with attention mechanism
- **Features**: Team stats, recent form, injuries, weather
- **Training**: Historical game data with backtesting

### Transformer Model
- **Architecture**: Multi-head attention with positional encoding
- **Features**: Complex feature interactions and patterns
- **Training**: Advanced optimization with gradient clipping

### Ensemble Approach
- **Weighting**: Dynamic weights based on validation performance
- **Confidence**: Model agreement-based confidence scoring
- **Interpretability**: Feature importance analysis

## 💰 Betting Strategy

### Kelly Criterion
- **Formula**: f = (bp - q) / b
- **Conservative Factor**: 25% of full Kelly
- **Risk Management**: Maximum bet limits and exposure controls

### Risk Management
- **Portfolio Limits**: Maximum 20% total exposure
- **Correlation Analysis**: Prevents over-concentration
- **Stop Loss**: Automatic betting suspension on drawdown

### Value Betting
- **Expected Value**: Minimum 2% edge required
- **Confidence Threshold**: 65% minimum confidence
- **Market Analysis**: Multi-bookmaker odds comparison

## 📊 Performance Tracking

### Key Metrics
- **ROI**: Return on investment percentage
- **Sharpe Ratio**: Risk-adjusted returns
- **Win Rate**: Percentage of winning bets
- **Maximum Drawdown**: Largest peak-to-trough decline

### Reporting
- **Real-time Dashboard**: Live performance monitoring
- **Historical Analysis**: Long-term trend analysis
- **Risk Metrics**: Portfolio risk assessment

## 🔧 Development

### Running Tests

```bash
# Run all tests
pytest

# Run specific test categories
pytest tests/test_models/
pytest tests/test_betting/
```

### Code Quality

```bash
# Format code
black src/

# Lint code
flake8 src/

# Type checking
mypy src/
```

### Adding New Features

1. **Data Sources**: Add new collectors in `src/data/collectors/`
2. **Models**: Implement new models in `src/models/`
3. **Strategies**: Add betting strategies in `src/betting/strategy/`
4. **Analysis**: Extend analysis tools in `src/analysis/`

## 🚨 Risk Disclaimer

**IMPORTANT**: This software is for educational and research purposes only. Sports betting involves significant financial risk and may not be legal in your jurisdiction. Always:

- Understand the risks involved
- Only bet what you can afford to lose
- Comply with local laws and regulations
- Use proper risk management
- Never rely solely on automated systems

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📞 Support

For questions and support:
- Create an issue on GitHub
- Check the documentation in `docs/`
- Review the configuration examples

## 🔮 Roadmap

- [ ] Additional sports support
- [ ] Real-time streaming data
- [ ] Advanced ML models (GANs, Reinforcement Learning)
- [ ] Mobile app interface
- [ ] Social trading features
- [ ] Regulatory compliance tools
