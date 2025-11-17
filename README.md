# 🌊 DERIVA - Semantic Drift System

**Break your algorithmic filter bubble through controlled epistemic expansion.**

## 🎯 What is Deriva?

Deriva is an open-source system that injects **tangentially related content** into your online behavior to break algorithmic filter bubbles. Using knowledge graphs (Wikipedia/Wikidata), it performs semantic random walks from your current interests to discover connected but unexpected concepts, then simulates human browsing behavior to "contaminate" recommendation algorithms.

## 🧠 Core Concept

**Problem:** Recommendation algorithms (YouTube, Reddit, Instagram, Google) create increasingly narrow filter bubbles, reducing the epistemic space you can access.

**Solution:** Controlled semantic drift through knowledge graph exploration.

### Example Flow:

```
Your interests: ["whale communication", "animal bioacoustics"]
                           ↓
              [2-3 hop random walk on Wikipedia]
                           ↓
Tangential concepts: ["underwater cavitation", "morse code patterns",
                      "ethnomusicology", "military sonar", "phonograph records"]
                           ↓
              [Generate search queries]
                           ↓
              [Simulate human browsing]
                           ↓
           [Your algorithm learns new patterns]
```

**Distance matters:**
- ❌ Distance 1 (whales → dolphins): Reinforces bubble
- ✅ Distance 2-3 (whales → sonar → morse code): Tangential expansion
- ❌ Distance 4+ (whales → polish recipes): Meaningless noise

## ⚠️ Important Disclaimers

**Legal & Ethical:**
- This tool likely violates Terms of Service of platforms it interacts with
- Use at your own risk and responsibility
- Recommended: use with secondary accounts
- Purpose: educational, research, artistic documentation
- Open source for full transparency

**Privacy:**
- All processing happens locally on your machine
- No data sent to external servers
- No credentials stored
- You maintain full control

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     DERIVA SYSTEM                           │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  [Interest Analyzer] → [Semantic Drift Engine]            │
│         ↓                        ↓                          │
│  Extract seeds          Wikipedia/Wikidata API             │
│  from behavior          Random walk (NetworkX)             │
│                         Concept filtering                   │
│                                                             │
│                         ↓                                   │
│                  [Query Generator]                          │
│                   Add context/modifiers                     │
│                   Multiple variations                       │
│                                                             │
│                         ↓                                   │
│              [Multi-Platform Injectors]                     │
│         YouTube | Reddit | Google | Instagram               │
│                                                             │
│                         ↓                                   │
│            [Human Behavior Simulation]                      │
│         Mouse curves | Random timing | Natural scrolls      │
│                                                             │
│                         ↓                                   │
│            [Logging & Scheduling]                           │
│              SQLite storage | APScheduler                   │
└─────────────────────────────────────────────────────────────┘
```

## 🚀 Quick Start

### Prerequisites

- Python 3.10+
- Chrome/Chromium browser
- 500MB+ RAM
- Internet connection

### Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/deriva.git
cd deriva

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Install Playwright browsers
playwright install chromium

# Initialize Deriva
python -m deriva init
```

### Option 1: Web Interface (Recommended)

```bash
# Start the web interface
python -m deriva web

# Open in browser: http://127.0.0.1:8000
```

**Features:**
- 🖥️ Beautiful dark theme dashboard
- 📊 Real-time statistics and monitoring
- ⚙️ Visual configuration controls
- 📝 Activity logs with filtering
- 🔀 Interactive drift graph visualization (D3.js)
- 🔄 Live session updates via WebSocket
- 📥 CSV export functionality

See [WEB_INTERFACE.md](WEB_INTERFACE.md) for detailed documentation.

### Option 2: Command Line Interface

```bash
# Run single drift session (manual mode)
python -m deriva run --manual

# Run with custom chaos level (0.0-1.0)
python -m deriva run --chaos 0.7

# View recent activity
python -m deriva logs --recent

# Export activity data
python -m deriva export --format csv
```

### Configuration

Create `config/user_config.json`:

```json
{
  "chaos_level": 0.5,
  "drift_distance": [2, 3],
  "platforms": {
    "youtube": {
      "enabled": true,
      "videos_per_query": 2,
      "min_watch_time": 12,
      "max_watch_time": 75
    },
    "reddit": {
      "enabled": true,
      "posts_per_subreddit": 3
    },
    "google": {
      "enabled": true,
      "results_to_visit": 3
    },
    "instagram": {
      "enabled": false
    }
  },
  "schedule": {
    "frequency": "24h",
    "preferred_hours": [22, 23, 0, 1, 2, 3, 4, 5, 6]
  },
  "behavior": {
    "scroll_intensity": [3, 5],
    "pause_range": [2, 6],
    "human_jitter": 0.2
  }
}
```

## 📊 Monitoring

### CLI Dashboard

```bash
python -m deriva dashboard
```

Shows:
- Current drift status
- Last execution time
- Current seed concepts
- Recent injected concepts
- Success/failure rates

### Logs

All activity logged to:
- `logs/deriva.log` - General application logs
- `data/activity.db` - SQLite database with full history

## 🔧 Development

### Project Structure

```
deriva/
├── deriva/
│   ├── core/              # Core drift logic
│   │   ├── semantic_drift.py    # Knowledge graph walks
│   │   ├── query_generator.py   # Search query creation
│   │   └── interest_analyzer.py # Seed extraction
│   ├── injectors/         # Platform-specific injectors
│   │   ├── base.py              # Base injector class
│   │   ├── youtube.py           # YouTube automation
│   │   ├── reddit.py            # Reddit automation
│   │   └── google.py            # Google Search automation
│   ├── simulation/        # Human behavior simulation
│   │   └── human_behavior.py    # Mouse, timing, scrolling
│   ├── storage/           # Data persistence
│   │   └── database.py          # SQLite operations
│   └── scheduler/         # Job scheduling
│       └── jobs.py              # APScheduler setup
├── tests/                 # Unit and integration tests
├── config/                # Configuration management
└── logs/                  # Application logs
```

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=deriva --cov-report=html

# Run specific test suite
pytest tests/test_semantic_drift.py
```

### Technology Stack

- **Language:** Python 3.10+
- **Browser Automation:** Playwright (headful mode)
- **Knowledge Graphs:** Wikipedia API, Wikidata SPARQL
- **Graph Processing:** NetworkX
- **Scheduling:** APScheduler
- **Storage:** SQLite
- **HTTP:** httpx (async)
- **CLI:** Click

## 📈 Metrics & Success

**Effectiveness:**
- Measure recommendation diversity before/after 7 days
- Track unique category count in feeds

**Stealth:**
- Block rate < 5%
- No detectable repetitive patterns

**Performance:**
- CPU usage < 10% during injection
- RAM usage < 500MB
- Full session < 30 minutes

## 🛣️ Roadmap

### Phase 1: MVP ✅ (Current)
- [x] Semantic drift engine (Wikipedia)
- [x] YouTube injector
- [x] Basic configuration
- [x] Activity logging
- [ ] CLI interface

### Phase 2: Multi-Platform
- [ ] Reddit injector
- [ ] Google Search injector
- [ ] Instagram injector (requires authentication)
- [ ] Chrome extension UI
- [ ] Interactive drift visualization (D3.js graph)

### Phase 3: Advanced Features
- [ ] Advanced human behavior simulation
- [ ] Proxy support
- [ ] Detection avoidance improvements
- [ ] Export to visualization formats
- [ ] Multi-language support

### Phase 4: Community
- [ ] Public GitHub release
- [ ] Documentation wiki
- [ ] Contribution guidelines
- [ ] Bug reporting system

## 🤝 Contributing

Contributions welcome! Please read `CONTRIBUTING.md` first.

**Areas needing help:**
- Platform injector improvements
- Anti-detection techniques
- UI/UX design
- Documentation
- Translation

## 📚 Research & References

**Academic Papers:**
- "Diversity, Serendipity, Novelty, and Coverage: A Survey" (Kaminskas & Bridge, 2016)
- "WikiWalk: Random walks on Wikipedia for semantic relatedness" (Yeh et al., 2009)
- "Pixie: A System for Recommending 3+ Billion Items" (Pinterest, 2018)

**Similar Projects:**
- [TrackMeNot](https://trackmenot.io/) - Search obfuscation
- [IdentiSwap](https://github.com/identity-swap) - YouTube bubble visualization
- [AlgoTransparency](https://algotransparency.org/) - Algorithm auditing

**APIs Used:**
- [Wikidata Query Service](https://query.wikidata.org/)
- [Wikipedia API](https://www.mediawiki.org/wiki/API)
- [DBpedia SPARQL](https://dbpedia.org/sparql)

## 📄 License

MIT License - see `LICENSE` file for details.

## ⚡ Support

- **Issues:** [GitHub Issues](https://github.com/yourusername/deriva/issues)
- **Discussions:** [GitHub Discussions](https://github.com/yourusername/deriva/discussions)
- **Wiki:** [Project Wiki](https://github.com/yourusername/deriva/wiki)

---

**Built with the philosophy that users should own their algorithmic experience.**

**"The algorithm doesn't own you. You own your curiosity."**
