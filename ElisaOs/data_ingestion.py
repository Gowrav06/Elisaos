"""
Data Ingestion Module for Sports Betting Agent
Handles gathering sports data from various APIs and sources
"""

import asyncio
import aiohttp
import logging
from typing import Dict, List, Optional
from datetime import datetime, timedelta
import pandas as pd
from dataclasses import dataclass


@dataclass
class GameData:
    """Represents a sports game with all relevant data"""
    id: str
    home_team: str
    away_team: str
    start_time: datetime
    sport: str
    league: str
    home_score: Optional[int] = None
    away_score: Optional[int] = None
    status: str = "scheduled"


@dataclass
class TeamStats:
    """Team statistics for analysis"""
    team_id: str
    wins: int
    losses: int
    points_for: float
    points_against: float
    home_record: Dict[str, int]
    away_record: Dict[str, int]
    recent_form: List[str]  # Last 10 games: 'W' or 'L'


@dataclass
class PlayerData:
    """Player information and statistics"""
    player_id: str
    name: str
    team: str
    position: str
    stats: Dict
    injury_status: Optional[str] = None


class SportsDataIngestion:
    """Handles data ingestion from various sports APIs"""
    
    def __init__(self, config: Dict):
        self.config = config
        self.session = None
        self.logger = logging.getLogger(__name__)
        
        # API endpoints
        self.sports_api_key = config.get('sports_api', {}).get('api_key', '')
        self.odds_api_key = config.get('odds_api', {}).get('api_key', '')
        
        # Rate limiting
        self.rate_limit = config.get('sports_api', {}).get('rate_limit', 100)
        self.request_count = 0
        self.last_reset = datetime.now()
    
    async def initialize(self):
        """Initialize the data ingestion module"""
        self.session = aiohttp.ClientSession()
        self.logger.info("Data ingestion module initialized")
    
    async def cleanup(self):
        """Cleanup resources"""
        if self.session:
            await self.session.close()
    
    async def _check_rate_limit(self):
        """Check and enforce rate limits"""
        now = datetime.now()
        if (now - self.last_reset).seconds >= 60:
            self.request_count = 0
            self.last_reset = now
        
        if self.request_count >= self.rate_limit:
            await asyncio.sleep(60 - (now - self.last_reset).seconds)
            self.request_count = 0
            self.last_reset = datetime.now()
        
        self.request_count += 1
    
    async def get_live_games(self, sport: str = "nfl") -> List[GameData]:
        """Get live and upcoming games"""
        await self._check_rate_limit()
        
        try:
            # Mock data for demonstration - replace with actual API calls
            games = [
                GameData(
                    id="game_001",
                    home_team="Chiefs",
                    away_team="Bills",
                    start_time=datetime.now() + timedelta(hours=2),
                    sport=sport,
                    league="NFL"
                ),
                GameData(
                    id="game_002",
                    home_team="Lakers",
                    away_team="Warriors",
                    start_time=datetime.now() + timedelta(hours=4),
                    sport="nba",
                    league="NBA"
                )
            ]
            
            self.logger.info(f"Retrieved {len(games)} live games")
            return games
            
        except Exception as e:
            self.logger.error(f"Error getting live games: {e}")
            return []
    
    async def get_historical_data(self, days: int = 30) -> Dict:
        """Get historical game data and team statistics"""
        await self._check_rate_limit()
        
        try:
            # Mock historical data - replace with actual API calls
            historical_data = {
                'games': [
                    {
                        'id': f"hist_game_{i}",
                        'home_team': f"Team_{i}",
                        'away_team': f"Team_{i+1}",
                        'home_score': 24 + (i % 10),
                        'away_score': 21 + (i % 8),
                        'date': datetime.now() - timedelta(days=i),
                        'sport': 'nfl'
                    }
                    for i in range(days)
                ],
                'team_stats': {
                    'Chiefs': TeamStats(
                        team_id="KC",
                        wins=12,
                        losses=5,
                        points_for=28.5,
                        points_against=22.1,
                        home_record={'wins': 7, 'losses': 2},
                        away_record={'wins': 5, 'losses': 3},
                        recent_form=['W', 'L', 'W', 'W', 'L', 'W', 'W', 'L', 'W', 'W']
                    ),
                    'Bills': TeamStats(
                        team_id="BUF",
                        wins=11,
                        losses=6,
                        points_for=26.8,
                        points_against=20.3,
                        home_record={'wins': 6, 'losses': 3},
                        away_record={'wins': 5, 'losses': 3},
                        recent_form=['L', 'W', 'W', 'L', 'W', 'L', 'W', 'W', 'L', 'W']
                    )
                }
            }
            
            self.logger.info(f"Retrieved historical data for {len(historical_data['games'])} games")
            return historical_data
            
        except Exception as e:
            self.logger.error(f"Error getting historical data: {e}")
            return {'games': [], 'team_stats': {}}
    
    async def get_news_data(self, teams: List[str] = None) -> List[Dict]:
        """Get recent news and updates for teams"""
        await self._check_rate_limit()
        
        try:
            # Mock news data - replace with actual API calls
            news_data = [
                {
                    'id': 'news_001',
                    'title': 'Chiefs QB Patrick Mahomes practicing fully',
                    'team': 'Chiefs',
                    'date': datetime.now() - timedelta(hours=2),
                    'impact': 'positive',
                    'category': 'injury'
                },
                {
                    'id': 'news_002',
                    'title': 'Bills defense struggling with injuries',
                    'team': 'Bills',
                    'date': datetime.now() - timedelta(hours=4),
                    'impact': 'negative',
                    'category': 'injury'
                }
            ]
            
            self.logger.info(f"Retrieved {len(news_data)} news items")
            return news_data
            
        except Exception as e:
            self.logger.error(f"Error getting news data: {e}")
            return []
    
    async def get_injury_reports(self, teams: List[str] = None) -> Dict:
        """Get injury reports for teams"""
        await self._check_rate_limit()
        
        try:
            # Mock injury data - replace with actual API calls
            injury_data = {
                'Chiefs': [
                    {
                        'player': 'Travis Kelce',
                        'position': 'TE',
                        'status': 'probable',
                        'injury': 'knee',
                        'impact': 'minimal'
                    }
                ],
                'Bills': [
                    {
                        'player': 'Stefon Diggs',
                        'position': 'WR',
                        'status': 'questionable',
                        'injury': 'hamstring',
                        'impact': 'moderate'
                    }
                ]
            }
            
            self.logger.info(f"Retrieved injury reports for {len(injury_data)} teams")
            return injury_data
            
        except Exception as e:
            self.logger.error(f"Error getting injury reports: {e}")
            return {}
    
    async def get_weather_data(self, game_id: str) -> Dict:
        """Get weather conditions for outdoor games"""
        await self._check_rate_limit()
        
        try:
            # Mock weather data - replace with actual API calls
            weather_data = {
                'temperature': 45,
                'humidity': 60,
                'wind_speed': 12,
                'wind_direction': 'NW',
                'precipitation': 0.1,
                'conditions': 'partly_cloudy'
            }
            
            return weather_data
            
        except Exception as e:
            self.logger.error(f"Error getting weather data: {e}")
            return {}
    
    async def get_betting_volume(self, game_id: str) -> Dict:
        """Get betting volume and line movement data"""
        await self._check_rate_limit()
        
        try:
            # Mock betting volume data - replace with actual API calls
            volume_data = {
                'total_volume': 1250000,
                'moneyline_volume': 450000,
                'spread_volume': 600000,
                'total_volume': 200000,
                'line_movement': {
                    'opening_line': -3.5,
                    'current_line': -4.0,
                    'movement_direction': 'toward_home'
                }
            }
            
            return volume_data
            
        except Exception as e:
            self.logger.error(f"Error getting betting volume: {e}")
            return {}
    
    def preprocess_data(self, raw_data: Dict) -> pd.DataFrame:
        """Preprocess raw data into ML-ready format"""
        try:
            # Convert to DataFrame
            df = pd.DataFrame(raw_data.get('games', []))
            
            # Feature engineering
            df['home_win'] = (df['home_score'] > df['away_score']).astype(int)
            df['total_points'] = df['home_score'] + df['away_score']
            df['point_difference'] = df['home_score'] - df['away_score']
            
            # Add time-based features
            df['hour'] = pd.to_datetime(df['date']).dt.hour
            df['day_of_week'] = pd.to_datetime(df['date']).dt.dayofweek
            df['month'] = pd.to_datetime(df['date']).dt.month
            
            self.logger.info(f"Preprocessed data: {df.shape}")
            return df
            
        except Exception as e:
            self.logger.error(f"Error preprocessing data: {e}")
            return pd.DataFrame()
    
    async def get_comprehensive_data(self, game_id: str) -> Dict:
        """Get all relevant data for a specific game"""
        try:
            # Get all data sources
            live_games = await self.get_live_games()
            historical_data = await self.get_historical_data()
            news_data = await self.get_news_data()
            injury_data = await self.get_injury_reports()
            
            # Find the specific game
            game = next((g for g in live_games if g.id == game_id), None)
            if not game:
                return {}
            
            # Get additional data
            weather_data = await self.get_weather_data(game_id)
            volume_data = await self.get_betting_volume(game_id)
            
            return {
                'game': game,
                'historical_data': historical_data,
                'news_data': news_data,
                'injury_data': injury_data,
                'weather_data': weather_data,
                'volume_data': volume_data
            }
            
        except Exception as e:
            self.logger.error(f"Error getting comprehensive data: {e}")
            return {}
