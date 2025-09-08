# Advanced EV Analyzer for GA Lottery Data
import json
import csv
from pathlib import Path
import logging
from datetime import datetime
import statistics

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class AdvancedEVAnalyzer:
    def __init__(self, data_file="analysis_results/raw_data/160325_https_www.galottery.com_api_v1_instant-games_games_size_1000.json"):
        self.data_file = Path(data_file)
        self.games_data = []
        self.ev_analysis = []
        self.odds_analysis = []
        
    def load_data(self):
        """Load the instant-games JSON file."""
        try:
            with open(self.data_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                if isinstance(data, list):
                    self.games_data = data
                elif isinstance(data, dict):
                    for key in ['games', 'data', 'results', 'items']:
                        if key in data and isinstance(data[key], list):
                            self.games_data = data[key]
                            break
                    else:
                        self.games_data = [data]
                else:
                    self.games_data = []
            logger.info(f"Loaded {len(self.games_data)} games from API data")
        except Exception as e:
            logger.error(f"Error loading data: {e}")
            self.games_data = []

    def calculate_ev_for_game(self, game):
        """Calculate Expected Value for a single game."""
        game_id = game.get('gameId', 'Unknown')
        game_name = game.get('gameName', 'Unknown Game')
        ticket_price = game.get('ticketPrice', 0) / 100  # Convert from cents to dollars
        prize_tiers = game.get('prizeTiers', [])
        
        if not prize_tiers:
            return None
            
        total_winning_tickets = 0
        total_paid_tickets = 0
        total_remaining_tickets = 0
        total_prize_value = 0
        remaining_prize_value = 0
        
        tier_details = []
        
        for tier in prize_tiers:
            winning_tickets = tier.get('winningTickets', 0)
            paid_tickets = tier.get('paidTickets', 0)
            prize_amount = tier.get('prizeAmount', 0) / 100  # Convert from cents to dollars
            remaining_tickets = winning_tickets - paid_tickets
            
            total_winning_tickets += winning_tickets
            total_paid_tickets += paid_tickets
            total_remaining_tickets += remaining_tickets
            total_prize_value += winning_tickets * prize_amount
            remaining_prize_value += remaining_tickets * prize_amount
            
            tier_details.append({
                'tier_number': tier.get('tierNumber'),
                'prize_amount': prize_amount,
                'winning_tickets': winning_tickets,
                'paid_tickets': paid_tickets,
                'remaining_tickets': remaining_tickets,
                'tier_ev': (remaining_tickets * prize_amount) if total_remaining_tickets > 0 else 0
            })
        
        # Calculate overall odds
        overall_odds = total_winning_tickets / (total_winning_tickets + total_paid_tickets) if (total_winning_tickets + total_paid_tickets) > 0 else 0
        
        # Calculate EV based on remaining prizes
        ev_remaining = remaining_prize_value / total_remaining_tickets if total_remaining_tickets > 0 else 0
        
        # Calculate EV based on total prizes (original odds)
        ev_total = total_prize_value / total_winning_tickets if total_winning_tickets > 0 else 0
        
        # Calculate return percentage
        return_percentage_remaining = (ev_remaining / ticket_price * 100) if ticket_price > 0 else 0
        return_percentage_total = (ev_total / ticket_price * 100) if ticket_price > 0 else 0
        
        return {
            'game_id': game_id,
            'game_name': game_name,
            'ticket_price': ticket_price,
            'total_winning_tickets': total_winning_tickets,
            'total_paid_tickets': total_paid_tickets,
            'total_remaining_tickets': total_remaining_tickets,
            'overall_odds': overall_odds,
            'ev_remaining': ev_remaining,
            'ev_total': ev_total,
            'return_percentage_remaining': return_percentage_remaining,
            'return_percentage_total': return_percentage_total,
            'total_prize_value': total_prize_value,
            'remaining_prize_value': remaining_prize_value,
            'tier_details': tier_details
        }

    def analyze_all_games(self):
        """Analyze all games for EV and odds."""
        self.ev_analysis = []
        self.odds_analysis = []
        
        for game in self.games_data:
            if not isinstance(game, dict):
                continue
                
            ev_data = self.calculate_ev_for_game(game)
            if ev_data:
                self.ev_analysis.append(ev_data)
                
                # Extract odds information
                odds_data = {
                    'game_id': ev_data['game_id'],
                    'game_name': ev_data['game_name'],
                    'ticket_price': ev_data['ticket_price'],
                    'overall_odds': ev_data['overall_odds'],
                    'odds_ratio': f"1 in {1/ev_data['overall_odds']:.2f}" if ev_data['overall_odds'] > 0 else "N/A",
                    'total_tickets': ev_data['total_winning_tickets'] + ev_data['total_paid_tickets'],
                    'winning_tickets': ev_data['total_winning_tickets'],
                    'paid_tickets': ev_data['total_paid_tickets']
                }
                self.odds_analysis.append(odds_data)
        
        logger.info(f"Analyzed {len(self.ev_analysis)} games for EV and odds")

    def save_ev_analysis_csv(self):
        """Save EV analysis to CSV."""
        csv_file = Path("analysis_results/ev_analysis/ev_analysis.csv")
        csv_file.parent.mkdir(exist_ok=True)
        
        with open(csv_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow([
                'Game ID', 'Game Name', 'Ticket Price', 'Total Winning Tickets', 
                'Total Paid Tickets', 'Total Remaining Tickets', 'Overall Odds',
                'EV (Remaining)', 'EV (Total)', 'Return % (Remaining)', 'Return % (Total)',
                'Total Prize Value', 'Remaining Prize Value'
            ])
            
            for game in self.ev_analysis:
                writer.writerow([
                    game['game_id'], game['game_name'], game['ticket_price'],
                    game['total_winning_tickets'], game['total_paid_tickets'],
                    game['total_remaining_tickets'], game['overall_odds'],
                    game['ev_remaining'], game['ev_total'],
                    game['return_percentage_remaining'], game['return_percentage_total'],
                    game['total_prize_value'], game['remaining_prize_value']
                ])
        
        logger.info(f"EV analysis saved to {csv_file}")

    def save_odds_analysis_csv(self):
        """Save odds analysis to CSV."""
        csv_file = Path("analysis_results/odds_analysis/odds_analysis.csv")
        csv_file.parent.mkdir(exist_ok=True)
        
        with open(csv_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow([
                'Game ID', 'Game Name', 'Ticket Price', 'Overall Odds', 
                'Odds Ratio', 'Total Tickets', 'Winning Tickets', 'Paid Tickets'
            ])
            
            for game in self.odds_analysis:
                writer.writerow([
                    game['game_id'], game['game_name'], game['ticket_price'],
                    game['overall_odds'], game['odds_ratio'],
                    game['total_tickets'], game['winning_tickets'], game['paid_tickets']
                ])
        
        logger.info(f"Odds analysis saved to {csv_file}")

    def generate_comprehensive_report(self):
        """Generate a comprehensive analysis report."""
        report_file = Path("analysis_results/reports/comprehensive_analysis_report.txt")
        report_file.parent.mkdir(exist_ok=True)
        
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write("=== GA LOTTERY COMPREHENSIVE ANALYSIS REPORT ===\n")
            f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            
            # Summary statistics
            f.write("=== SUMMARY STATISTICS ===\n")
            f.write(f"Total Games Analyzed: {len(self.ev_analysis)}\n")
            
            if self.ev_analysis:
                ev_remaining_values = [game['ev_remaining'] for game in self.ev_analysis if game['ev_remaining'] > 0]
                ev_total_values = [game['ev_total'] for game in self.ev_analysis if game['ev_total'] > 0]
                return_percentages = [game['return_percentage_remaining'] for game in self.ev_analysis if game['return_percentage_remaining'] > 0]
                
                f.write(f"Games with Remaining Prizes: {len(ev_remaining_values)}\n")
                f.write(f"Average EV (Remaining): ${statistics.mean(ev_remaining_values):.2f}\n")
                f.write(f"Average EV (Total): ${statistics.mean(ev_total_values):.2f}\n")
                f.write(f"Average Return % (Remaining): {statistics.mean(return_percentages):.1f}%\n")
                f.write(f"Highest EV (Remaining): ${max(ev_remaining_values):.2f}\n")
                f.write(f"Highest Return % (Remaining): {max(return_percentages):.1f}%\n\n")
            
            # Top 10 games by EV (Remaining)
            f.write("=== TOP 10 GAMES BY EV (REMAINING PRIZES) ===\n")
            sorted_by_ev = sorted(self.ev_analysis, key=lambda x: x['ev_remaining'], reverse=True)[:10]
            for i, game in enumerate(sorted_by_ev, 1):
                f.write(f"{i:2d}. {game['game_name']} (${game['ticket_price']:.2f})\n")
                f.write(f"    EV: ${game['ev_remaining']:.2f} | Return: {game['return_percentage_remaining']:.1f}% | Remaining: {game['total_remaining_tickets']:,} tickets\n\n")
            
            # Top 10 games by Return Percentage
            f.write("=== TOP 10 GAMES BY RETURN PERCENTAGE (REMAINING) ===\n")
            sorted_by_return = sorted(self.ev_analysis, key=lambda x: x['return_percentage_remaining'], reverse=True)[:10]
            for i, game in enumerate(sorted_by_return, 1):
                f.write(f"{i:2d}. {game['game_name']} (${game['ticket_price']:.2f})\n")
                f.write(f"    Return: {game['return_percentage_remaining']:.1f}% | EV: ${game['ev_remaining']:.2f} | Remaining: {game['total_remaining_tickets']:,} tickets\n\n")
            
            # Best odds games
            f.write("=== TOP 10 GAMES BY OVERALL ODDS ===\n")
            sorted_by_odds = sorted(self.odds_analysis, key=lambda x: x['overall_odds'], reverse=True)[:10]
            for i, game in enumerate(sorted_by_odds, 1):
                f.write(f"{i:2d}. {game['game_name']} (${game['ticket_price']:.2f})\n")
                f.write(f"    Odds: {game['overall_odds']:.4f} ({game['odds_ratio']}) | Total Tickets: {game['total_tickets']:,}\n\n")
            
            # Games with highest remaining prize values
            f.write("=== TOP 10 GAMES BY REMAINING PRIZE VALUE ===\n")
            sorted_by_remaining_value = sorted(self.ev_analysis, key=lambda x: x['remaining_prize_value'], reverse=True)[:10]
            for i, game in enumerate(sorted_by_remaining_value, 1):
                f.write(f"{i:2d}. {game['game_name']} (${game['ticket_price']:.2f})\n")
                f.write(f"    Remaining Value: ${game['remaining_prize_value']:,.2f} | Remaining Tickets: {game['total_remaining_tickets']:,}\n\n")
        
        logger.info(f"Comprehensive report saved to {report_file}")

    def save_detailed_tier_analysis(self):
        """Save detailed tier analysis for each game."""
        json_file = Path("analysis_results/ev_analysis/detailed_tier_analysis.json")
        json_file.parent.mkdir(exist_ok=True)
        
        detailed_data = []
        for game in self.ev_analysis:
            game_data = {
                'game_id': game['game_id'],
                'game_name': game['game_name'],
                'ticket_price': game['ticket_price'],
                'summary': {
                    'total_winning_tickets': game['total_winning_tickets'],
                    'total_paid_tickets': game['total_paid_tickets'],
                    'total_remaining_tickets': game['total_remaining_tickets'],
                    'overall_odds': game['overall_odds'],
                    'ev_remaining': game['ev_remaining'],
                    'ev_total': game['ev_total'],
                    'return_percentage_remaining': game['return_percentage_remaining'],
                    'return_percentage_total': game['return_percentage_total']
                },
                'tiers': game['tier_details']
            }
            detailed_data.append(game_data)
        
        with open(json_file, 'w', encoding='utf-8') as f:
            json.dump(detailed_data, f, indent=2)
        
        logger.info(f"Detailed tier analysis saved to {json_file}")

if __name__ == "__main__":
    analyzer = AdvancedEVAnalyzer()
    analyzer.load_data()
    if analyzer.games_data:
        analyzer.analyze_all_games()
        analyzer.save_ev_analysis_csv()
        analyzer.save_odds_analysis_csv()
        analyzer.generate_comprehensive_report()
        analyzer.save_detailed_tier_analysis()
        print("Analysis complete! Check the analysis_results folder for all outputs.")
    else:
        print("No data loaded. Please check the data file path.")
