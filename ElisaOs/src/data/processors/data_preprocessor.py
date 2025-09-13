import pandas as pd
import numpy as np
from typing import Dict, List, Any
import logging

logger = logging.getLogger(__name__)

class DataPreprocessor:
    """
    Data preprocessing and feature engineering for sports betting
    """
    
    def __init__(self):
        self.feature_columns = []
        self.scalers = {}
        
    async def process_all(self, sports_data: Dict, odds_data: Dict) -> Dict:
        """
        Process all data sources into ML-ready format
        """
        logger.info("Processing all data sources...")
        
        processed_data = {}
        
        # Process each sport
        for sport, data in sports_data.items():
            if sport in odds_data:
                processed_data[sport] = await self._process_sport_data(data, odds_data[sport])
            else:
                processed_data[sport] = await self._process_sport_data(data, {})
                
        return processed_data
        
    async def _process_sport_data(self, sport_data: Dict, odds_data: Dict) -> Dict:
        """
        Process data for a specific sport
        """
        processed_games = {}
        
        games = sport_data.get('games', [])
        team_stats = sport_data.get('team_stats', {})
        player_stats = sport_data.get('player_stats', {})
        injuries = sport_data.get('injuries', [])
        
        for game in games:
            game_id = game.get('id')
            if not game_id:
                continue
                
            # Extract features for this game
            features = await self._extract_game_features(
                game, team_stats, player_stats, injuries, odds_data.get(game_id, {})
            )
            
            processed_games[game_id] = {
                'features': features,
                'game_info': game,
                'odds': odds_data.get(game_id, {})
            }
            
        return processed_games
        
    async def _extract_game_features(self, game: Dict, team_stats: Dict, 
                                   player_stats: Dict, injuries: List, odds: Dict) -> List[float]:
        """
        Extract features for a single game
        """
        features = []
        
        # Basic game features
        features.extend([
            game.get('home_team_id', 0),
            game.get('away_team_id', 0),
            game.get('season', 2024),
            game.get('week', 1)
        ])
        
        # Team statistics features
        home_team = game.get('home_team')
        away_team = game.get('away_team')
        
        if home_team in team_stats:
            home_stats = team_stats[home_team]
            features.extend([
                home_stats.get('wins', 0),
                home_stats.get('losses', 0),
                home_stats.get('points_for', 0),
                home_stats.get('points_against', 0),
                home_stats.get('home_record', {}).get('wins', 0),
                home_stats.get('home_record', {}).get('losses', 0)
            ])
        else:
            features.extend([0] * 6)
            
        if away_team in team_stats:
            away_stats = team_stats[away_team]
            features.extend([
                away_stats.get('wins', 0),
                away_stats.get('losses', 0),
                away_stats.get('points_for', 0),
                away_stats.get('points_against', 0),
                away_stats.get('away_record', {}).get('wins', 0),
                away_stats.get('away_record', {}).get('losses', 0)
            ])
        else:
            features.extend([0] * 6)
            
        # Recent form features
        if home_team in team_stats:
            recent_form = team_stats[home_team].get('recent_form', [])
            home_form_score = self._calculate_form_score(recent_form)
            features.append(home_form_score)
        else:
            features.append(0)
            
        if away_team in team_stats:
            recent_form = team_stats[away_team].get('recent_form', [])
            away_form_score = self._calculate_form_score(recent_form)
            features.append(away_form_score)
        else:
            features.append(0)
            
        # Injury features
        home_injuries = self._count_team_injuries(injuries, home_team)
        away_injuries = self._count_team_injuries(injuries, away_team)
        features.extend([home_injuries, away_injuries])
        
        # Odds features
        if odds:
            bookmaker_odds = odds.get('bookmaker_odds', {})
            if bookmaker_odds:
                # Get average odds across bookmakers
                avg_odds = self._calculate_average_odds(bookmaker_odds)
                features.extend(avg_odds)
            else:
                features.extend([0] * 3)  # moneyline, spread, totals
        else:
            features.extend([0] * 3)
            
        # Time-based features
        game_time = game.get('start_time')
        if game_time:
            features.extend(self._extract_time_features(game_time))
        else:
            features.extend([0] * 4)
            
        # Ensure consistent feature count
        while len(features) < 50:  # Pad to 50 features
            features.append(0)
            
        return features[:50]  # Truncate to 50 features
        
    def _calculate_form_score(self, recent_form: List[str]) -> float:
        """
        Calculate form score from recent results
        """
        if not recent_form:
            return 0.5
            
        wins = sum(1 for result in recent_form if result == 'W')
        total = len(recent_form)
        
        return wins / total if total > 0 else 0.5
        
    def _count_team_injuries(self, injuries: List[Dict], team: str) -> int:
        """
        Count injuries for a specific team
        """
        if not injuries:
            return 0
            
        team_injuries = [inj for inj in injuries if inj.get('team') == team]
        return len(team_injuries)
        
    def _calculate_average_odds(self, bookmaker_odds: Dict) -> List[float]:
        """
        Calculate average odds across bookmakers
        """
        moneyline_odds = []
        spread_odds = []
        totals_odds = []
        
        for bookmaker, markets in bookmaker_odds.items():
            if 'h2h' in markets and len(markets['h2h']) >= 2:
                moneyline_odds.append(markets['h2h'][0].get('price', 0))
                
            if 'spreads' in markets and len(markets['spreads']) >= 2:
                spread_odds.append(markets['spreads'][0].get('price', 0))
                
            if 'totals' in markets and len(markets['totals']) >= 2:
                totals_odds.append(markets['totals'][0].get('price', 0))
                
        return [
            np.mean(moneyline_odds) if moneyline_odds else 0,
            np.mean(spread_odds) if spread_odds else 0,
            np.mean(totals_odds) if totals_odds else 0
        ]
        
    def _extract_time_features(self, game_time: str) -> List[float]:
        """
        Extract time-based features
        """
        try:
            from datetime import datetime
            dt = datetime.fromisoformat(game_time.replace('Z', '+00:00'))
            
            return [
                dt.hour,
                dt.weekday(),
                dt.month,
                1 if dt.weekday() < 5 else 0  # Weekend flag
            ]
        except:
            return [0, 0, 0, 0]
            
    def normalize_features(self, features: List[float]) -> List[float]:
        """
        Normalize features to [0, 1] range
        """
        # Simple min-max normalization
        # In practice, would use fitted scalers
        
        if not features:
            return features
            
        min_val = min(features)
        max_val = max(features)
        
        if max_val == min_val:
            return [0.5] * len(features)
            
        normalized = [(x - min_val) / (max_val - min_val) for x in features]
        return normalized
