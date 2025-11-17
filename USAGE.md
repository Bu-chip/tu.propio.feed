# Usage Guide - Deriva

How to use Deriva to break your algorithmic filter bubble.

---

## Quick Start

### 1. Initialize Deriva

```bash
python -m deriva init
```

### 2. Set Your Seed Concepts

```bash
# View current seeds
python -m deriva seeds

# Add your interests
python -m deriva add-seed "marine biology"
python -m deriva add-seed "acoustic engineering"
python -m deriva add-seed "machine learning"
```

### 3. Run a Drift Session

```bash
# Manual one-time run
python -m deriva run --manual

# With custom chaos level (0.0-1.0)
python -m deriva run --manual --chaos 0.7

# With custom seed concepts
python -m deriva run --manual --seeds "whales,sonar,morse code"
```

---

## Understanding Drift Parameters

### Chaos Level (0.0 - 1.0)

Controls how far Deriva strays from your current interests:

- **0.0 - 0.3**: Conservative drift
  - Example: "whales" → "dolphin communication" → "bioacoustics"
  - Use when: You want to stay close to your field

- **0.4 - 0.6**: Moderate drift (default)
  - Example: "whales" → "underwater acoustics" → "sonar engineering"
  - Use when: Balanced exploration

- **0.7 - 1.0**: Chaotic drift
  - Example: "whales" → "naval history" → "morse code cryptography"
  - Use when: Maximum serendipity

**Set chaos level:**
```bash
# Via CLI
python -m deriva run --chaos 0.8

# Via config (config/user_config.json)
{
  "drift": {
    "chaos_level": 0.8
  }
}
```

### Drift Distance

Number of "hops" in the knowledge graph:

- **Distance 1**: Direct neighbors (too close, reinforces bubble)
- **Distance 2-3**: Tangential concepts (sweet spot ✓)
- **Distance 4+**: Too random, loses connection

**Configure in config/user_config.json:**
```json
{
  "drift": {
    "drift_distance": [2, 3]
  }
}
```

---

## Platform Configuration

### YouTube (Enabled by Default)

```json
{
  "platforms": {
    "youtube": {
      "enabled": true,
      "videos_per_query": 2,
      "min_watch_time": 12,
      "max_watch_time": 75,
      "scroll_intensity": [3, 5],
      "click_related_probability": 0.6
    }
  }
}
```

**Parameters:**
- `videos_per_query`: How many videos to watch per search query
- `min_watch_time`: Minimum seconds to watch each video
- `max_watch_time`: Maximum seconds to watch each video
- `scroll_intensity`: [min, max] number of scrolls before clicking
- `click_related_probability`: Chance of clicking related video vs going back

### Reddit (Disabled by Default)

```json
{
  "platforms": {
    "reddit": {
      "enabled": true,
      "subreddits_per_concept": 2,
      "posts_per_subreddit": 3,
      "min_read_time": 15,
      "max_read_time": 45,
      "upvote_probability": 0.1
    }
  }
}
```

### Google Search (Disabled by Default)

```json
{
  "platforms": {
    "google": {
      "enabled": true,
      "results_to_visit": 3,
      "min_page_time": 10,
      "max_page_time": 30
    }
  }
}
```

### Instagram (Not Yet Implemented)

Coming in Phase 2.

---

## Scheduling

### Run Once (Manual Mode)

```bash
python -m deriva run --manual
```

### Schedule Regular Runs

**Edit config/user_config.json:**

```json
{
  "schedule": {
    "frequency": "24h",
    "preferred_hours": [22, 23, 0, 1, 2, 3, 4, 5, 6],
    "randomize_time": true,
    "max_jitter_minutes": 30
  }
}
```

**Frequency options:**
- `"1h"`: Every hour
- `"6h"`: Every 6 hours
- `"24h"`: Once per day
- `"7d"`: Once per week
- `"manual"`: Never (manual only)

**Preferred hours:**
- List of hours (0-23) when drift can run
- Example: `[22, 23, 0, 1, 2]` = only late night/early morning
- Leave empty to allow any time

**Randomization:**
- `randomize_time: true`: Adds random jitter to avoid patterns
- `max_jitter_minutes`: Maximum random offset (0-120)

---

## Viewing Activity

### Recent Activity Log

```bash
python -m deriva logs --recent
```

Shows:
- Timestamp of each action
- Platform (YouTube, Reddit, etc.)
- Concept being explored
- Search query used
- Success/failure status

### Statistics

```bash
# Last 7 days (default)
python -m deriva logs --stats

# Last 30 days
python -m deriva logs --stats --days 30
```

Shows:
- Total activities
- Successful vs failed
- Active days
- Platforms used
- Unique concepts explored

---

## Exporting Data

### Export to CSV

```bash
# Export all data
python -m deriva export --output my_data.csv

# Export last 30 days
python -m deriva export --output recent.csv --days 30
```

Use exported data for:
- Creating visualizations
- Analyzing drift patterns
- Sharing with others
- Academic research

---

## Managing Seed Concepts

### View Current Seeds

```bash
python -m deriva seeds
```

### Add New Seeds

```bash
python -m deriva add-seed "quantum computing"
python -m deriva add-seed "medieval history"
```

### Edit Seeds Manually

Edit `data/seeds.json`:

```json
{
  "seeds": [
    "whale communication",
    "bioacoustics",
    "machine learning",
    "oceanography",
    "signal processing"
  ]
}
```

---

## Best Practices

### 1. Start Conservative

- Use `chaos_level: 0.3-0.5` initially
- Run manually a few times to see results
- Gradually increase chaos if you want more variety

### 2. Use Secondary Account (Recommended)

- Create a separate Google/YouTube account
- Let Deriva operate on that account
- Avoids polluting your main recommendations

### 3. Run During Off-Hours

- Schedule for late night/early morning
- Mimics realistic browsing patterns
- Less likely to interfere with your actual usage

### 4. Monitor Periodically

```bash
# Check what's been done
python -m deriva logs --recent --days 1
```

### 5. Adjust Based on Results

- If drift is too random: Lower chaos level
- If still in bubble: Increase chaos level or distance
- If getting detected: Increase delays, reduce frequency

---

## Advanced Usage

### Custom Seed Concepts Per Run

Override your saved seeds for a single run:

```bash
python -m deriva run --manual --seeds "topic1,topic2,topic3"
```

### Debug Mode

See detailed logging:

```bash
python -m deriva run --manual --debug
```

### Configuration Profiles

Create multiple config files:

```bash
# Conservative profile
python -m deriva --config config/conservative.json run

# Chaotic profile
python -m deriva --config config/chaotic.json run
```

---

## Understanding Results

### What to Expect

**After 1 week:**
- Small changes in recommendations
- New categories appearing occasionally

**After 2-4 weeks:**
- Noticeable diversity increase
- Surprising but logical recommendations
- Broader topic coverage

**After 1-2 months:**
- Significantly expanded recommendation space
- Serendipitous discoveries
- Broken filter bubble

### Measuring Success

Track diversity using logs:

```bash
python -m deriva logs --stats --days 30
```

Look for:
- Increasing unique concepts count
- Multiple platforms engaged
- Consistent activity

---

## Safety & Privacy

### Data Storage

All data stored locally:
- `data/deriva.db`: SQLite database
- `logs/deriva.log`: Application logs
- `config/user_config.json`: Your settings

**No data sent to external servers** (except platform APIs you're targeting).

### Clearing Data

```bash
# Delete database
rm data/deriva.db

# Delete logs
rm logs/*.log

# Re-initialize
python -m deriva init
```

### Detection Risk

Deriva tries to be undetectable, but:
- No guarantees against platform detection
- Use at your own risk
- Recommended: use secondary account
- If detected: Platform may show CAPTCHAs or temporarily restrict account

---

## Troubleshooting

### "No videos found" error

- YouTube layout may have changed
- Update Deriva to latest version
- Report issue on GitHub

### Drift produces weird concepts

- This is normal with high chaos levels
- Reduce `chaos_level` or `drift_distance`
- Check your seed concepts are clear

### Browser keeps closing

- Check for errors in logs
- Ensure sufficient RAM (500MB+)
- Try reducing `videos_per_query`

---

## Getting Help

- **Documentation:** Check README.md and INSTALL.md
- **Issues:** https://github.com/yourusername/deriva/issues
- **Discussions:** https://github.com/yourusername/deriva/discussions
- **Debug logs:** Run with `--debug` flag

---

**Remember:** The goal is epistemic expansion, not chaos. Start small, observe results, adjust gradually.

**Happy drifting! 🌊**
