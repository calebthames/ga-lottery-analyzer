# Prize Analyzer for GA Lottery Scraper Results
import json
from pathlib import Path
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class PrizeAnalyzer:
    def __init__(self, data_file="network_dumps/160325_https_www.galottery.com_api_v1_instant-games_games_size_1000.json"):
        self.data_file = Path(data_file)
        self.games_data = []
        self.remaining_prizes = []

    def load_data(self):
        """Load the specific instant-games JSON file."""
        try:
            with open(self.data_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                # Handle both array and object formats
                if isinstance(data, list):
                    self.games_data = data
                elif isinstance(data, dict):
                    # If it's a dict, look for common keys that might contain the games array
                    for key in ['games', 'data', 'results', 'items']:
                        if key in data and isinstance(data[key], list):
                            self.games_data = data[key]
                            break
                    else:
                        # If no array found, treat the dict itself as a single game
                        self.games_data = [data]
                else:
                    self.games_data = []
            logger.info(f"Loaded {len(self.games_data)} games from API data")
        except json.JSONDecodeError:
            logger.error(f"Could not decode JSON from {self.data_file}. Exiting.")
            self.games_data = []
        except FileNotFoundError:
            logger.error(f"Data file not found: {self.data_file}. Exiting.")
            self.games_data = []
        except Exception as e:
            logger.error(f"Error loading {self.data_file}: {e}")

    def analyze_prizes(self):
        """Analyze games for remaining prizes."""
        self.remaining_prizes = []
        
        for game in self.games_data:
            if not isinstance(game, dict):
                continue
                
            game_id = game.get('gameId', 'Unknown')
            game_name = game.get('gameName', 'Unknown Game')
            game_price = game.get('ticketPrice', 0)
            
            prize_tiers = game.get('prizeTiers', [])
            if not prize_tiers:
                continue

            game_remaining_prizes = []
            for tier in prize_tiers:
                winning_tickets = tier.get('winningTickets', 0)
                paid_tickets = tier.get('paidTickets', 0)
                prize_amount = tier.get('prizeAmount', 0)

                if winning_tickets > paid_tickets:
                    remaining_count = winning_tickets - paid_tickets
                    game_remaining_prizes.append({
                        'tierNumber': tier.get('tierNumber'),
                        'prizeAmount': prize_amount,
                        'winningTickets': winning_tickets,
                        'paidTickets': paid_tickets,
                        'remainingTickets': remaining_count
                    })
            
            if game_remaining_prizes:
                self.remaining_prizes.append({
                    'gameId': game_id,
                    'gameName': game_name,
                    'ticketPrice': game_price,
                    'remainingPrizes': game_remaining_prizes
                })

    def generate_report(self, output_file="remaining_prizes_report.txt"):
        """Generate a human-readable report of remaining prizes."""
        with open(output_file, 'w', encoding='utf-8') as f:
            if not self.remaining_prizes:
                f.write("No remaining prizes found in the data.\n")
                logger.info("No remaining prizes found in the data.")
                return

            f.write("--- GA Lottery Remaining Prizes Report ---\n\n")
            for game_info in self.remaining_prizes:
                f.write(f"Game ID: {game_info['gameId']}\n")
                f.write(f"Game Name: {game_info['gameName']}\n")
                f.write(f"Ticket Price: ${game_info['ticketPrice'] / 100:.2f}\n") # Assuming price is in cents
                f.write("Remaining Prizes:\n")
                for prize in game_info['remainingPrizes']:
                    f.write(f"  - Tier {prize['tierNumber']}: ${prize['prizeAmount'] / 100:.2f} - {prize['remainingTickets']} tickets remaining (Total: {prize['winningTickets']}, Paid: {prize['paidTickets']})\n")
                f.write("\n")
            logger.info(f"Report saved to: {output_file}")

if __name__ == "__main__":
    analyzer = PrizeAnalyzer()
    analyzer.load_data()
    if analyzer.games_data:
        analyzer.analyze_prizes()
        analyzer.generate_report()