# Complete GitHub + Supabase Setup Guide

## Prerequisites
- GitHub account
- Supabase account (free tier available)

## Step 1: Install Git (if not already installed)

### Windows:
1. Go to [git-scm.com](https://git-scm.com/download/win)
2. Download the latest version for Windows
3. Run the installer with default settings
4. Restart your terminal/command prompt

### Verify Installation:
```bash
git --version
```

## Step 2: Initialize Git Repository

```bash
# Navigate to your project directory
cd C:\Users\ctham\ga_lottery_scraper

# Initialize Git repository
git init

# Add all files
git add .

# Create initial commit
git commit -m "Initial GA Lottery scraper with Supabase integration"
```

## Step 3: Create GitHub Repository

### Option A: Using GitHub Website
1. Go to [github.com](https://github.com)
2. Click the "+" icon → "New repository"
3. Name: `ga-lottery-analyzer`
4. Description: "Georgia Lottery data scraper and analysis tool"
5. Make it **Public** (for easier Supabase integration)
6. **Don't** initialize with README (we already have files)
7. Click "Create repository"

### Option B: Using GitHub CLI (if installed)
```bash
gh repo create ga-lottery-analyzer --public --description "Georgia Lottery data scraper and analysis tool"
```

## Step 4: Connect Local Repository to GitHub

```bash
# Add GitHub remote (replace YOUR_USERNAME with your GitHub username)
git remote add origin https://github.com/YOUR_USERNAME/ga-lottery-analyzer.git

# Push to GitHub
git branch -M main
git push -u origin main
```

## Step 5: Set Up Supabase Account

1. Go to [supabase.com](https://supabase.com)
2. Sign up with your GitHub account (recommended)
3. Verify your email

## Step 6: Connect GitHub to Supabase

1. In Supabase dashboard, click your profile → **Settings**
2. Go to **Integrations** → **GitHub**
3. Click **Connect GitHub**
4. Authorize Supabase to access your repositories

## Step 7: Create Supabase Project

1. In Supabase dashboard, click **New Project**
2. Choose your organization
3. Project details:
   - **Name**: `ga-lottery-analyzer`
   - **Database Password**: Choose a strong password (save it!)
   - **Region**: Choose closest to you
4. Click **Create new project**
5. Wait for project to be ready (2-3 minutes)

## Step 8: Get Supabase Credentials

1. In your project dashboard, go to **Settings** → **API**
2. Copy these values:
   - **Project URL** (looks like: `https://your-project-id.supabase.co`)
   - **anon public key** (starts with `eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...`)

## Step 9: Configure Environment

```bash
# Run our setup helper
python quick_supabase_setup.py
```

When prompted, enter:
- Supabase URL: `https://your-project-id.supabase.co`
- Supabase Key: `eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...`

## Step 10: Create Database Tables

1. In Supabase dashboard, go to **SQL Editor**
2. Click **New Query**
3. Copy and paste this SQL:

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

-- Create indexes for better performance
CREATE INDEX IF NOT EXISTS idx_lottery_games_game_id ON lottery_games(game_id);
CREATE INDEX IF NOT EXISTS idx_lottery_games_ev_remaining ON lottery_games(ev_remaining);
```

4. Click **Run** to execute

## Step 11: Upload Your Data

```bash
# Upload lottery data to Supabase
python supabase_integration.py
```

## Step 12: Verify Everything Works

1. In Supabase dashboard, go to **Table Editor**
2. You should see your `lottery_games` table with data
3. Try running a query in **SQL Editor**:

```sql
SELECT game_name, ticket_price, ev_remaining 
FROM lottery_games 
WHERE ev_remaining > 0 
ORDER BY ev_remaining DESC 
LIMIT 10;
```

## Step 13: Set Up GitHub Integration (Optional)

1. In Supabase project settings, go to **Integrations**
2. Find your GitHub repository
3. Enable integration for automatic deployments

## Troubleshooting

### Git not found:
- Install Git from [git-scm.com](https://git-scm.com/download/win)
- Restart terminal after installation

### Permission denied:
- Make sure you're logged into GitHub
- Check your repository URL

### Supabase connection failed:
- Verify your URL and API key
- Check that your project is fully created

### Data upload failed:
- Ensure database tables are created
- Check your .env file has correct credentials

## Next Steps

Once everything is set up:
1. Your data is now in Supabase
2. You can query it via SQL, REST API, or real-time subscriptions
3. Build dashboards, mobile apps, or web applications
4. Set up automated data updates

## Useful Commands

```bash
# Update your repository
git add .
git commit -m "Update lottery data"
git push

# Check Supabase connection
python -c "from supabase_integration import SupabaseLotteryIntegration; s = SupabaseLotteryIntegration(); print('Connected!')"

# Query top opportunities
python -c "from supabase_integration import SupabaseLotteryIntegration; s = SupabaseLotteryIntegration(); print(s.query_top_opportunities(5))"
```

🎉 **You're all set!** Your GA Lottery data is now in the cloud and ready for analysis!
