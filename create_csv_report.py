# CSV Report Generator for GA Lottery Analysis
import json
import csv
from pathlib import Path
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def create_csv_report():
    """Convert the comprehensive analysis into CSV format."""
    
    # Load the EV analysis data
    ev_file = Path("analysis_results/ev_analysis/ev_analysis.csv")
    odds_file = Path("analysis_results/odds_analysis/odds_analysis.csv")
    
    if not ev_file.exists() or not odds_file.exists():
        logger.error("Required analysis files not found. Please run advanced_ev_analyzer.py first.")
        return
    
    # Read EV data
    ev_data = []
    with open(ev_file, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        ev_data = list(reader)
    
    # Read odds data
    odds_data = []
    with open(odds_file, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        odds_data = list(reader)
    
    # Create a combined report
    combined_report = []
    
    for ev_game in ev_data:
        game_id = ev_game['Game ID']
        
        # Find matching odds data
        odds_game = next((g for g in odds_data if g['Game ID'] == game_id), {})
        
        combined_report.append({
            'Game ID': game_id,
            'Game Name': ev_game['Game Name'],
            'Ticket Price': ev_game['Ticket Price'],
            'Total Prizes': ev_game['Total Winning Tickets'],
            'Remaining Prizes': ev_game['Total Remaining Tickets'],
            'Total Prize Value': ev_game['Total Prize Value'],
            'Remaining Prize Value': ev_game['Remaining Prize Value'],
            'EV (Total)': ev_game['EV (Total)'],
            'EV (Remaining)': ev_game['EV (Remaining)'],
            'EV Ratio': ev_game['Return % (Remaining)'],
            'Overall Odds': ev_game['Overall Odds'],
            'Odds Text': odds_game.get('Odds Text', 'N/A'),
            'Prize Tiers': 'N/A',  # Not available in current CSV
            'Remaining Tiers': 'N/A'  # Not available in current CSV
        })
    
    # Sort by EV (Remaining) descending
    combined_report.sort(key=lambda x: float(x['EV (Remaining)']) if x['EV (Remaining)'] != 'N/A' else 0, reverse=True)
    
    # Write comprehensive CSV report
    output_file = Path("analysis_results/reports/comprehensive_analysis_report.csv")
    with open(output_file, 'w', newline='', encoding='utf-8') as f:
        fieldnames = [
            'Game ID', 'Game Name', 'Ticket Price', 'Total Prizes', 'Remaining Prizes',
            'Total Prize Value', 'Remaining Prize Value', 'EV (Total)', 'EV (Remaining)',
            'EV Ratio', 'Overall Odds', 'Odds Text', 'Prize Tiers', 'Remaining Tiers'
        ]
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(combined_report)
    
    logger.info(f"Comprehensive CSV report created: {output_file}")
    
    # Create a summary CSV with key metrics
    summary_file = Path("analysis_results/reports/summary_report.csv")
    with open(summary_file, 'w', newline='', encoding='utf-8') as f:
        fieldnames = [
            'Game ID', 'Game Name', 'Ticket Price', 'EV (Remaining)', 'EV Ratio',
            'Overall Odds', 'Remaining Prizes', 'Remaining Prize Value'
        ]
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        
        for game in combined_report:
            writer.writerow({
                'Game ID': game['Game ID'],
                'Game Name': game['Game Name'],
                'Ticket Price': game['Ticket Price'],
                'EV (Remaining)': game['EV (Remaining)'],
                'EV Ratio': game['EV Ratio'],
                'Overall Odds': game['Overall Odds'],
                'Remaining Prizes': game['Remaining Prizes'],
                'Remaining Prize Value': game['Remaining Prize Value']
            })
    
    logger.info(f"Summary CSV report created: {summary_file}")
    
    # Create a top opportunities CSV
    top_opportunities = [game for game in combined_report if float(game['EV (Remaining)']) > 0]
    top_opportunities = top_opportunities[:50]  # Top 50 opportunities
    
    opportunities_file = Path("analysis_results/reports/top_opportunities.csv")
    with open(opportunities_file, 'w', newline='', encoding='utf-8') as f:
        fieldnames = [
            'Game ID', 'Game Name', 'Ticket Price', 'EV (Remaining)', 'EV Ratio',
            'Overall Odds', 'Remaining Prizes', 'Remaining Prize Value'
        ]
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        
        for game in top_opportunities:
            writer.writerow({
                'Game ID': game['Game ID'],
                'Game Name': game['Game Name'],
                'Ticket Price': game['Ticket Price'],
                'EV (Remaining)': game['EV (Remaining)'],
                'EV Ratio': game['EV Ratio'],
                'Overall Odds': game['Overall Odds'],
                'Remaining Prizes': game['Remaining Prizes'],
                'Remaining Prize Value': game['Remaining Prize Value']
            })
    
    logger.info(f"Top opportunities CSV created: {opportunities_file}")
    
    print(f"\n📊 CSV Reports Created:")
    print(f"   📁 Comprehensive Report: {output_file}")
    print(f"   📁 Summary Report: {summary_file}")
    print(f"   📁 Top Opportunities: {opportunities_file}")
    print(f"\n🎯 Total Games Analyzed: {len(combined_report)}")
    print(f"🎯 Games with Positive EV: {len(top_opportunities)}")

if __name__ == "__main__":
    create_csv_report()
