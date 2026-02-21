import json
from typing import Dict, Any

class DataManager:
    """Manages loading and caching of JSON data"""
    
    def __init__(self, data_file: str):
        self.data_file = data_file
        self._data_cache = None
    
    def load_data(self) -> Dict[str, Any]:
        """Load data from JSON file"""
        if self._data_cache is None:
            with open(self.data_file, 'r') as f:
                self._data_cache = json.load(f)
        return self._data_cache
    
    def get_personal_info(self) -> Dict[str, Any]:
        """Get personal information"""
        return self.load_data().get('personal', {})
    
    def get_experience(self) -> list:
        """Get experience list"""
        return self.load_data().get('experience', [])
    
    def get_stack(self) -> list:
        """Get tech stack"""
        return self.load_data().get('stack', [])
    
    def refresh(self):
        """Refresh cached data"""
        self._data_cache = None
