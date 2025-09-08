# Supabase Setup Guide for GA Lottery Data

## 1. Create a Supabase Project

1. Go to [supabase.com](https://supabase.com)
2. Sign up or log in
3. Click "New Project"
4. Choose your organization
5. Enter project details:
   - **Name**: `ga-lottery-analyzer`
   - **Database Password**: Choose a strong password
   - **Region**: Choose closest to you
6. Click "Create new project"

## 2. Get Your Project Credentials

1. In your Supabase dashboard, go to **Settings** → **API**
2. Copy the following values:
   - **Project URL** (looks like: `https://your-project-id.supabase.co`)
   - **anon public key** (starts with `eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...`)

## 3. Create Environment File

1. Create a `.env` file in your project directory
2. Add your credentials:

```env
SUPABASE_URL=https://your-project-id.supabase.co
SUPABASE_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

## 4. Create Database Tables

Go to **SQL Editor** in your Supabase dashboard and run this SQL:

```sql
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
```

## 5. Run the Integration

```bash
python supabase_integration.py
```

## 6. Useful Queries

Once your data is uploaded, you can run these queries in the Supabase SQL Editor:

### Top 10 Games by Expected Value
```sql
SELECT game_name, ticket_price, ev_remaining, remaining_prize_value
FROM lottery_games
WHERE ev_remaining > 0
ORDER BY ev_remaining DESC
LIMIT 10;
```

### Games with Highest Return Percentage
```sql
SELECT game_name, ticket_price, return_percent_remaining, ev_remaining
FROM lottery_games
WHERE return_percent_remaining > 1000
ORDER BY return_percent_remaining DESC;
```

### Games by Price Range
```sql
SELECT 
    CASE 
        WHEN ticket_price <= 5 THEN '$1-$5'
        WHEN ticket_price <= 10 THEN '$6-$10'
        WHEN ticket_price <= 20 THEN '$11-$20'
        ELSE '$20+'
    END as price_range,
    COUNT(*) as game_count,
    AVG(ev_remaining) as avg_ev
FROM lottery_games
GROUP BY price_range
ORDER BY price_range;
```

## 7. API Access

You can also access your data via the Supabase REST API:

```bash
# Get all games
curl -X GET 'https://your-project-id.supabase.co/rest/v1/lottery_games' \
  -H "apikey: YOUR_ANON_KEY" \
  -H "Authorization: Bearer YOUR_ANON_KEY"

# Get top opportunities
curl -X GET 'https://your-project-id.supabase.co/rest/v1/lottery_games?ev_remaining=gt.0&order=ev_remaining.desc&limit=10' \
  -H "apikey: YOUR_ANON_KEY" \
  -H "Authorization: Bearer YOUR_ANON_KEY"
```

## 8. Real-time Updates

Supabase supports real-time subscriptions, so you can get live updates when data changes:

```javascript
// JavaScript example
const { data, error } = await supabase
  .from('lottery_games')
  .select('*')
  .on('UPDATE', payload => {
    console.log('Game updated:', payload.new)
  })
  .subscribe()
```

## Next Steps

1. Set up your Supabase project
2. Create the `.env` file with your credentials
3. Run the SQL to create tables
4. Execute `python supabase_integration.py` to upload your data
5. Start querying and analyzing your lottery data!
