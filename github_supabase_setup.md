# GitHub + Supabase Integration Setup

## Method 1: GitHub Integration (Recommended)

### 1. Connect GitHub to Supabase
1. Go to [supabase.com](https://supabase.com) and sign in
2. Click on your profile → **Settings**
3. Go to **Integrations** → **GitHub**
4. Click **Connect GitHub** and authorize Supabase
5. This allows you to:
   - Deploy projects directly from GitHub repos
   - Use GitHub Actions for CI/CD
   - Manage multiple projects easily

### 2. Create Project from GitHub
1. In Supabase dashboard, click **New Project**
2. Choose **Import from GitHub** (if available)
3. Select your repository
4. Supabase will automatically set up the project

### 3. Alternative: Manual Project Creation
If GitHub import isn't available:
1. Create project manually in Supabase
2. Connect it to your GitHub repo later
3. Use GitHub Actions for deployments

## Method 2: Manual Setup (Traditional)

### 1. Create Supabase Project
1. Go to [supabase.com](https://supabase.com)
2. Click **New Project**
3. Fill in project details
4. Choose region and database password

### 2. Get Credentials
1. Go to **Settings** → **API**
2. Copy Project URL and anon key
3. Add to your `.env` file

## Benefits of GitHub Integration

✅ **Version Control**: Your database schema and migrations are tracked in Git
✅ **CI/CD**: Automatic deployments from GitHub
✅ **Collaboration**: Team members can contribute via GitHub
✅ **Backup**: Your project configuration is in version control
✅ **Rollbacks**: Easy to revert changes

## Quick Start Commands

```bash
# 1. Initialize Git repo (if not already done)
git init
git add .
git commit -m "Initial GA Lottery scraper"

# 2. Create GitHub repo and push
# (Do this on GitHub.com or via GitHub CLI)

# 3. Run our setup script
python quick_supabase_setup.py

# 4. Upload data to Supabase
python supabase_integration.py
```

## GitHub Actions Integration

You can also set up automated workflows:

```yaml
# .github/workflows/supabase-deploy.yml
name: Deploy to Supabase
on:
  push:
    branches: [main]
jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Deploy to Supabase
        uses: supabase/setup-cli@v1
        with:
          supabase-url: ${{ secrets.SUPABASE_URL }}
          supabase-key: ${{ secrets.SUPABASE_ANON_KEY }}
```

## Next Steps

1. **Choose your method** (GitHub integration recommended)
2. **Create Supabase project**
3. **Run our setup scripts**
4. **Upload your lottery data**
5. **Start querying and analyzing!**

The GitHub integration makes everything much smoother for ongoing development and collaboration!
