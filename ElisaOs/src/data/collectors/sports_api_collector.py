import aiohttp
import asyncio
from typing import Dict, List
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)

class SportsAPICollector:
    """
    Collect sports data from multiple APIs
    """
    
    def __init__(self, config):
        self.config = config
        self.api_key = config.sports_api_key
        self.base_urls = {
            'football': 'https://api.sportsdata.io/v3/nfl',
            'basketball': 'https://api.sportsdata.io/v3/nba',
            'baseball': 'https://api.sportsdata.io/v3/mlb',
            'hockey': 'https://api.sportsdata.io/v3/nhl'
        }
        
    async def collect_sport_data(self, sport: str) -> Dict:
        """
        Collect comprehensive data for a specific sport
        """
        if sport not in self.base_urls:
            raise ValueError(f"Unsupported sport: {sport}")
            
        async with aiohttp.ClientSession() as session:
            tasks = [
                self._get_games(session, sport),
                self._get_team_stats(session, sport),
                self._get_player_stats(session, sport),
                self._get_injuries(session, sport),
                self._get_standings(session, sport)
            ]
            
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            return {
                'games': results[0] if not isinstance(results[0], Exception) else [],
                'team_stats': results[1] if not isinstance(results[1], Exception) else {},
                'player_stats': results[2] if not isinstance(results[2], Exception) else {},
                'injuries': results[3] if not isinstance(results[3], Exception) else [],
                'standings': results[4] if not isinstance(results[4], Exception) else []
            }
            
    async def _get_games(self, session: aiohttp.ClientSession, sport: str) -> List[Dict]:
        """Get upcoming games"""
        url = f"{self.base_urls[sport]}/scores/json/Games/2024"
        
        async with session.get(url, params={'key': self.api_key}) as response:
            if response.status == 200:
                return await response.json()
            else:
                logger.error(f"Failed to fetch games for {sport}: {response.status}")
                return []
                
    async def _get_team_stats(self, session: aiohttp.ClientSession, sport: str) -> Dict:
        """Get team statistics"""
        url = f"{self.base_urls[sport]}/stats/json/TeamStats/2024"
        
        async with session.get(url, params={'key': self.api_key}) as response:
            if response.status == 200:
                return await response.json()
            else:
                logger.error(f"Failed to fetch team stats for {sport}: {response.status}")
                return {}
                
    async def _get_player_stats(self, session: aiohttp.ClientSession, sport: str) -> Dict:
        """Get player statistics"""
        url = f"{self.base_urls[sport]}/stats/json/PlayerStats/2024"
        
        async with session.get(url, params={'key': self.api_key}) as response:
            if response.status == 200:
                return await response.json()
            else:
                logger.error(f"Failed to fetch player stats for {sport}: {response.status}")
                return {}
                
    async def _get_injuries(self, session: aiohttp.ClientSession, sport: str) -> List[Dict]:
        """Get injury reports"""
        url = f"{self.base_urls[sport]}/scores/json/Injuries"
        
        async with session.get(url, params={'key': self.api_key}) as response:
            if response.status == 200:
                return await response.json()
            else:
                logger.error(f"Failed to fetch injuries for {sport}: {response.status}")
                return []
                
    async def _get_standings(self, session: aiohttp.ClientSession, sport: str) -> List[Dict]:
        """Get league standings"""
        url = f"{self.base_urls[sport]}/scores/json/Standings/2024"
        
        async with session.get(url, params={'key': self.api_key}) as response:
            if response.status == 200:
                return await response.json()
            else:
                logger.error(f"Failed to fetch standings for {sport}: {response.status}")
                return []
