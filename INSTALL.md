# Installation Guide - Deriva

Complete installation instructions for the Deriva semantic drift system.

---

## Prerequisites

Before installing Deriva, ensure you have:

- **Python 3.10 or higher**
- **pip** package manager
- **Git** (for cloning repository)
- **500MB+ free RAM**
- **Internet connection** (for Wikipedia/Wikidata APIs and browser automation)
- **Chrome/Chromium browser** (will be installed automatically by Playwright)

---

## Step-by-Step Installation

### 1. Clone the Repository

```bash
git clone https://github.com/yourusername/deriva.git
cd deriva
```

### 2. Create Virtual Environment

**Recommended**: Use a virtual environment to isolate dependencies.

**Linux/macOS:**
```bash
python3 -m venv venv
source venv/bin/activate
```

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

### 3. Install Python Dependencies

```bash
pip install -r requirements.txt
```

This will install:
- Playwright (browser automation)
- NetworkX (graph algorithms)
- Wikipedia/Wikidata APIs
- APScheduler (scheduling)
- Click & Rich (CLI)
- SQLAlchemy (database)
- And other dependencies

### 4. Install Playwright Browsers

Playwright requires browser binaries to be installed:

```bash
playwright install chromium
```

This downloads Chromium (~150MB). You can optionally install other browsers:

```bash
playwright install  # Installs all browsers (chromium, firefox, webkit)
```

### 5. Initialize Deriva

Run the initialization command to set up database and configuration:

```bash
python -m deriva init
```

This will:
- Create `config/user_config.json` (your settings)
- Initialize SQLite database at `data/deriva.db`
- Create default seed concepts at `data/seeds.json`

### 6. Configure Your Settings (Optional)

Edit `config/user_config.json` to customize:

```json
{
  "drift": {
    "chaos_level": 0.5,
    "drift_distance": [2, 3]
  },
  "platforms": {
    "youtube": {
      "enabled": true,
      "videos_per_query": 2,
      "min_watch_time": 12,
      "max_watch_time": 75
    }
  }
}
```

See `config/default_config.json` for all options.

### 7. Add Your Seed Concepts

Edit your interests/seed concepts:

```bash
# View current seeds
python -m deriva seeds

# Add a new seed
python -m deriva add-seed "quantum computing"

# Or manually edit data/seeds.json
```

---

## Verify Installation

Test that everything works:

```bash
# Run a single drift session (manual mode)
python -m deriva run --manual
```

This will:
1. Load your seed concepts
2. Perform semantic drift on Wikipedia
3. Generate search queries
4. Open Chrome and simulate YouTube browsing
5. Log all activity to database

**Expected behavior:**
- Browser window opens (visible, not headless)
- YouTube searches are performed
- Videos are watched for random durations
- Activity is logged

---

## Troubleshooting

### Issue: `playwright: command not found`

**Solution:** Ensure you're in the virtual environment and Playwright is installed:
```bash
source venv/bin/activate  # Activate venv
pip install playwright
playwright install chromium
```

### Issue: `ModuleNotFoundError: No module named 'deriva'`

**Solution:** Either:
1. Run from project root: `python -m deriva [command]`
2. Or install in development mode: `pip install -e .`

### Issue: Browser automation detected/blocked

**Solution:**
- Ensure `headless: false` in config (visible mode is less detectable)
- Use `user_data_dir` to use your actual Chrome profile (advanced)
- Adjust timing parameters to be more human-like

### Issue: Wikipedia API rate limiting

**Solution:**
- Reduce `concepts_per_session` in config
- Increase delays between drift sessions
- Wikipedia API is generally permissive, but avoid rapid-fire requests

### Issue: SQLite database locked

**Solution:**
- Ensure no other instances of Deriva are running
- Delete `data/deriva.db` and re-run `deriva init`

---

## Advanced Configuration

### Using Your Existing Chrome Profile

To use cookies/login state from your actual browser:

1. Find your Chrome user data directory:
   - **Linux:** `~/.config/google-chrome/`
   - **macOS:** `~/Library/Application Support/Google/Chrome/`
   - **Windows:** `%LOCALAPPDATA%\Google\Chrome\User Data`

2. In `config/user_config.json`:
```json
{
  "user_data_dir": "/path/to/your/chrome/profile"
}
```

**⚠️ Warning:** This gives Deriva access to your actual browser profile. Use with caution.

### Running in Headless Mode (Not Recommended)

Headless mode is more easily detected as automation:

```json
{
  "headless": true
}
```

### Debugging

Enable debug logging:

```bash
python -m deriva run --manual --debug
```

Or in config:
```json
{
  "debug": true
}
```

---

## Next Steps

Once installed:

1. **Customize seeds:** `python -m deriva add-seed "your interest"`
2. **Run test session:** `python -m deriva run --manual`
3. **Check logs:** `python -m deriva logs --recent`
4. **View stats:** `python -m deriva logs --stats`
5. **Export data:** `python -m deriva export --output my_data.csv`

---

## Uninstallation

To remove Deriva:

1. Deactivate virtual environment: `deactivate`
2. Delete project directory: `rm -rf deriva/`
3. Optionally remove Playwright browsers: `~/.cache/ms-playwright/`

---

## Support

- **Issues:** https://github.com/yourusername/deriva/issues
- **Docs:** https://github.com/yourusername/deriva/wiki
- **Discussions:** https://github.com/yourusername/deriva/discussions
