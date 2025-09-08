# Supabase Integration for GA Lottery Data
import os
import csv
import pandas as pd
from pathlib import Path
from supabase import create_client, Client
from dotenv import load_dotenv
import logging
from datetime import datetime

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class SupabaseLotteryIntegration:
    def __init__(self):
        # Load environment variables
        load_dotenv()
        
        # Initialize Supabase client
        self.supabase_url = os.getenv('SUPABASE_URL')
        self.supabase_key = os.getenv('SUPABASE_KEY')
        
        if not self.supabase_url or not self.supabase_key:
            logger.error("Supabase credentials not found. Please set SUPABASE_URL and SUPABASE_KEY in your .env file")
            logger.info("See supabase_config_example.txt for configuration details")
            raise ValueError("Missing Supabase credentials")
        
        self.supabase: Client = create_client(self.supabase_url, self.supabase_key)
        logger.info("Supabase client initialized successfully")
    
    def create_tables(self):
        """Create the necessary tables in Supabase"""
        logger.info("Creating database tables...")
        
        # SQL to create tables
        create_tables_sql = """
        -- Create lottery_games table
        CREATE TABLE IF NOT EXISTS lottery_games (
            id SERIAL PRIMARY KEY,
            game_id INTEGER UNIQUE NOT NULL,
            game_name TEXT NOT NULL,
            ticket_price DECIMAL(10,2) NOT NULL,
            total_winning_tickets INTEGER,
            total_paid_tickets INTEGER,
            total_remaining_tickets INTEGER,
            overall_odds DECIMAL(10,8),
            ev_total DECIMAL(15,2),
            ev_remaining DECIMAL(15,2),
            return_percent_total DECIMAL(10,2),
            return_percent_remaining DECIMAL(10,2),
            total_prize_value DECIMAL(20,2),
            remaining_prize_value DECIMAL(20,2),
            created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
            updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
        );
        
        -- Create prize_tiers table
        CREATE TABLE IF NOT EXISTS prize_tiers (
            id SERIAL PRIMARY KEY,
            game_id INTEGER REFERENCES lottery_games(game_id),
            tier_number INTEGER,
            prize_amount DECIMAL(15,2),
            winning_tickets INTEGER,
            paid_tickets INTEGER,
            remaining_tickets INTEGER,
            created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
        );
        
        -- Create analysis_sessions table
        CREATE TABLE IF NOT EXISTS analysis_sessions (
            id SERIAL PRIMARY KEY,
            session_name TEXT NOT NULL,
            total_games INTEGER,
            games_with_positive_ev INTEGER,
            average_ev DECIMAL(15,2),
            highest_ev DECIMAL(15,2),
            created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
        );
        
        -- Create indexes for better performance
        CREATE INDEX IF NOT EXISTS idx_lottery_games_game_id ON lottery_games(game_id);
        CREATE INDEX IF NOT EXISTS idx_lottery_games_ev_remaining ON lottery_games(ev_remaining);
        CREATE INDEX IF NOT EXISTS idx_prize_tiers_game_id ON prize_tiers(game_id);
        """
        
        try:
            # Execute the SQL
            result = self.supabase.rpc('exec_sql', {'sql': create_tables_sql})
            logger.info("Database tables created successfully")
            return True
        except Exception as e:
            logger.error(f"Error creating tables: {e}")
            logger.info("You may need to run this SQL manually in your Supabase SQL editor")
            return False
    
    def upload_csv_data(self, csv_file_path):
        """Upload data from CSV file to Supabase"""
        csv_path = Path(csv_file_path)
        if not csv_path.exists():
            logger.error(f"CSV file not found: {csv_file_path}")
            return False
        
        logger.info(f"Reading CSV file: {csv_file_path}")
        
        try:
            # Read CSV file
            df = pd.read_csv(csv_path)
            logger.info(f"Loaded {len(df)} records from CSV")
            
            # Convert DataFrame to list of dictionaries
            records = df.to_dict('records')
            
            # Clean and prepare data
            cleaned_records = []
            for record in records:
                cleaned_record = {
                    'game_id': int(record.get('Game ID', 0)),
                    'game_name': str(record.get('Game Name', '')),
                    'ticket_price': float(record.get('Ticket Price', 0)),
                    'total_winning_tickets': int(record.get('Total Prizes', 0)) if pd.notna(record.get('Total Prizes')) else None,
                    'total_remaining_tickets': int(record.get('Remaining Prizes', 0)) if pd.notna(record.get('Remaining Prizes')) else None,
                    'overall_odds': float(record.get('Overall Odds', 0)) if pd.notna(record.get('Overall Odds')) else None,
                    'ev_total': float(record.get('EV (Total)', 0)) if pd.notna(record.get('EV (Total)')) else None,
                    'ev_remaining': float(record.get('EV (Remaining)', 0)) if pd.notna(record.get('EV (Remaining)')) else None,
                    'return_percent_total': float(record.get('EV Ratio', 0)) if pd.notna(record.get('EV Ratio')) else None,
                    'total_prize_value': float(record.get('Total Prize Value', 0)) if pd.notna(record.get('Total Prize Value')) else None,
                    'remaining_prize_value': float(record.get('Remaining Prize Value', 0)) if pd.notna(record.get('Remaining Prize Value')) else None,
                }
                cleaned_records.append(cleaned_record)
            
            # Upload to Supabase
            logger.info("Uploading data to Supabase...")
            result = self.supabase.table('lottery_games').upsert(cleaned_records).execute()
            
            logger.info(f"Successfully uploaded {len(cleaned_records)} records to Supabase")
            return True
            
        except Exception as e:
            logger.error(f"Error uploading data: {e}")
            return False
    
    def query_top_opportunities(self, limit=10):
        """Query the top opportunities from Supabase"""
        try:
            result = self.supabase.table('lottery_games')\
                .select('*')\
                .gt('ev_remaining', 0)\
                .order('ev_remaining', desc=True)\
                .limit(limit)\
                .execute()
            
            logger.info(f"Found {len(result.data)} top opportunities")
            return result.data
            
        except Exception as e:
            logger.error(f"Error querying data: {e}")
            return []
    
    def get_game_analysis(self, game_id):
        """Get detailed analysis for a specific game"""
        try:
            result = self.supabase.table('lottery_games')\
                .select('*')\
                .eq('game_id', game_id)\
                .execute()
            
            if result.data:
                return result.data[0]
            return None
            
        except Exception as e:
            logger.error(f"Error getting game analysis: {e}")
            return None
    
    def create_analysis_session(self, session_name, total_games, positive_ev_games, avg_ev, highest_ev):
        """Create a new analysis session record"""
        try:
            session_data = {
                'session_name': session_name,
                'total_games': total_games,
                'games_with_positive_ev': positive_ev_games,
                'average_ev': avg_ev,
                'highest_ev': highest_ev
            }
            
            result = self.supabase.table('analysis_sessions').insert(session_data).execute()
            logger.info(f"Created analysis session: {session_name}")
            return result.data[0] if result.data else None
            
        except Exception as e:
            logger.error(f"Error creating analysis session: {e}")
            return None

def main():
    """Main function to demonstrate Supabase integration"""
    try:
        # Initialize Supabase integration
        integration = SupabaseLotteryIntegration()
        
        # Create tables (you may need to do this manually in Supabase dashboard)
        # integration.create_tables()
        
        # Upload the summary report data
        csv_file = "analysis_results/reports/summary_report.csv"
        if Path(csv_file).exists():
            success = integration.upload_csv_data(csv_file)
            if success:
                logger.info("Data uploaded successfully!")
                
                # Query top opportunities
                top_opportunities = integration.query_top_opportunities(5)
                logger.info("Top 5 opportunities:")
                for i, game in enumerate(top_opportunities, 1):
                    logger.info(f"{i}. {game['game_name']} - EV: ${game['ev_remaining']:.2f}")
            else:
                logger.error("Failed to upload data")
        else:
            logger.error(f"CSV file not found: {csv_file}")
            
    except Exception as e:
        logger.error(f"Error in main: {e}")

if __name__ == "__main__":
    main()
