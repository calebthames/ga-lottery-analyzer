# Data Analyzer for GA Lottery Scraper Results
import json
import re
from pathlib import Path
from collections import defaultdict
import logging

logger = logging.getLogger(__name__)

class LotteryDataAnalyzer:
    def __init__(self, data_dir="network_dumps"):
        self.data_dir = Path(data_dir)
        self.analysis_results = {}
        
    def load_all_data(self):
        """Load all captured JSON files"""
        json_files = list(self.data_dir.glob("*.json"))
        # Exclude metadata files
        json_files = [f for f in json_files if not f.name.endswith("_meta.json")]
        
        all_data = []
        for file_path in json_files:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    all_data.append({
                        'file': file_path.name,
                        'data': data
                    })
            except Exception as e:
                logger.error(f"Error loading {file_path}: {e}")
                
        return all_data
    
    def find_hidden_games(self, data):
        """Look for hidden or unpublished games"""
        hidden_games = []
        
        for item in data:
            content = str(item['data']).lower()
            
            # Look for patterns that might indicate hidden games
            hidden_patterns = [
                r'hidden.*game',
                r'unpublished.*game',
                r'coming.*soon',
                r'preview.*game',
                r'test.*game',
                r'beta.*game',
                r'secret.*game'
            ]
            
            for pattern in hidden_patterns:
                if re.search(pattern, content):
                    hidden_games.append({
                        'file': item['file'],
                        'pattern': pattern,
                        'context': self.extract_context(content, pattern)
                    })
        
        return hidden_games
    
    def find_remaining_prizes(self, data):
        """Extract remaining prize information"""
        remaining_prizes = []
        
        for item in data:
            content = str(item['data'])
            
            # Look for remaining prize patterns
            prize_patterns = [
                r'remaining.*prize[s]?',
                r'prize[s]?.*remaining',
                r'left.*prize[s]?',
                r'available.*prize[s]?'
            ]
            
            for pattern in prize_patterns:
                if re.search(pattern, content, re.I):
                    remaining_prizes.append({
                        'file': item['file'],
                        'pattern': pattern,
                        'data': item['data']
                    })
        
        return remaining_prizes
    
    def find_game_data(self, data):
        """Extract all game-related data"""
        games = []
        
        for item in data:
            content = item['data']
            
            # If it's a list, check each item
            if isinstance(content, list):
                for game_item in content:
                    if self.is_game_data(game_item):
                        games.append({
                            'file': item['file'],
                            'game_data': game_item
                        })
            # If it's a dict, check if it contains game data
            elif isinstance(content, dict):
                if self.is_game_data(content):
                    games.append({
                        'file': item['file'],
                        'game_data': content
                    })
                # Check nested objects
                for key, value in content.items():
                    if isinstance(value, (list, dict)) and self.is_game_data(value):
                        games.append({
                            'file': item['file'],
                            'key': key,
                            'game_data': value
                        })
        
        return games
    
    def is_game_data(self, obj):
        """Check if an object contains game data"""
        if not isinstance(obj, dict):
            return False
            
        game_indicators = [
            'game', 'ticket', 'number', 'price', 'prize', 'odds',
            'remaining', 'total', 'claimed', 'available'
        ]
        
        obj_str = str(obj).lower()
        return any(indicator in obj_str for indicator in game_indicators)
    
    def extract_context(self, text, pattern, context_length=100):
        """Extract context around a found pattern"""
        match = re.search(pattern, text, re.I)
        if match:
            start = max(0, match.start() - context_length)
            end = min(len(text), match.end() + context_length)
            return text[start:end]
        return ""
    
    def analyze_api_endpoints(self, data):
        """Analyze captured API endpoints for patterns"""
        endpoints = defaultdict(list)
        
        for item in data:
            # Look for API-like data structures
            content = item['data']
            if isinstance(content, dict):
                # Check for common API response patterns
                if 'data' in content or 'results' in content or 'items' in content:
                    endpoints['api_responses'].append({
                        'file': item['file'],
                        'structure': list(content.keys()),
                        'data': content
                    })
        
        return dict(endpoints)
    
    def generate_report(self):
        """Generate comprehensive analysis report"""
        logger.info("Loading captured data...")
        data = self.load_all_data()
        
        logger.info(f"Analyzing {len(data)} data files...")
        
        # Run all analyses
        hidden_games = self.find_hidden_games(data)
        remaining_prizes = self.find_remaining_prizes(data)
        games = self.find_game_data(data)
        api_endpoints = self.analyze_api_endpoints(data)
        
        # Compile report
        report = {
            'summary': {
                'total_files_analyzed': len(data),
                'hidden_games_found': len(hidden_games),
                'remaining_prizes_found': len(remaining_prizes),
                'games_found': len(games),
                'api_endpoints_found': len(api_endpoints)
            },
            'hidden_games': hidden_games,
            'remaining_prizes': remaining_prizes,
            'games': games,
            'api_endpoints': api_endpoints
        }
        
        # Save report
        report_file = self.data_dir / "analysis_report.json"
        with open(report_file, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
        
        # Print summary
        print("\n" + "="*50)
        print("GA LOTTERY SCRAPER ANALYSIS REPORT")
        print("="*50)
        print(f"Files analyzed: {len(data)}")
        print(f"Hidden games found: {len(hidden_games)}")
        print(f"Remaining prizes found: {len(remaining_prizes)}")
        print(f"Games found: {len(games)}")
        print(f"API endpoints found: {len(api_endpoints)}")
        print(f"\nFull report saved to: {report_file}")
        
        if hidden_games:
            print("\nHIDDEN GAMES DETECTED:")
            for game in hidden_games:
                print(f"  - {game['file']}: {game['pattern']}")
        
        if remaining_prizes:
            print("\nREMAINING PRIZES FOUND:")
            for prize in remaining_prizes:
                print(f"  - {prize['file']}: {prize['pattern']}")
        
        return report

def main():
    analyzer = LotteryDataAnalyzer()
    analyzer.generate_report()

if __name__ == "__main__":
    main()
