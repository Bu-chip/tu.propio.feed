# Changelog

All notable changes to Deriva will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [Unreleased]

### Planned
- Chrome extension UI
- Reddit injector
- Google Search injector
- Instagram injector
- Interactive drift visualization (D3.js graph)
- Multi-language query support
- Advanced anti-detection improvements
- Proxy support

---

## [0.1.0] - 2024-11-17

### Added
- **Core Semantic Drift Engine**
  - Wikipedia API integration
  - Wikidata SPARQL support
  - Random walk algorithm on knowledge graphs
  - Configurable drift distance (2-3 hops)
  - Interestingness scoring and filtering
  - Chaos level control (0.0-1.0)

- **Query Generator**
  - Platform-specific query modifiers
  - Temporal and technical level variations
  - Multi-language support (framework)
  - 2-5 query variations per concept

- **YouTube Injector**
  - Playwright-based browser automation
  - Human-like behavior simulation:
    - Non-linear mouse movements
    - Variable timing with jitter
    - Natural scrolling patterns
    - Random watch times (12-75 seconds)
  - Related video clicking (60% probability)
  - Configurable videos per query (1-5)

- **Human Behavior Simulator**
  - Bezier curve mouse movements
  - Variable timing and pauses
  - Natural scrolling (variable speed/direction)
  - Reading time simulation
  - Action probability controls

- **Storage & Database**
  - SQLite database for activity logs
  - Drift session tracking
  - Concept metadata caching
  - Statistics aggregation
  - CSV export functionality

- **Scheduler**
  - APScheduler integration
  - Hourly/daily/weekly intervals
  - Preferred time windows
  - Time randomization (jitter)
  - Manual mode option

- **CLI Interface**
  - `deriva run` - Run drift sessions
  - `deriva logs` - View activity logs
  - `deriva export` - Export data to CSV
  - `deriva seeds` - Manage seed concepts
  - `deriva init` - Initialize system
  - Rich console output with tables
  - Debug mode support

- **Configuration System**
  - JSON-based configuration
  - Pydantic models with validation
  - Default configuration included
  - Environment variable support
  - Per-platform settings

- **Documentation**
  - Comprehensive README.md
  - Installation guide (INSTALL.md)
  - Usage guide (USAGE.md)
  - Contributing guidelines (CONTRIBUTING.md)
  - Example code (examples/basic_usage.py)
  - MIT License with disclaimer

- **Testing**
  - Unit tests for semantic drift
  - Unit tests for query generator
  - Pytest configuration
  - Test coverage setup

### Technical Details
- Python 3.10+ support
- Playwright for browser automation
- NetworkX for graph algorithms
- Wikipedia and SPARQLWrapper for knowledge graphs
- Click and Rich for CLI
- SQLAlchemy for database
- APScheduler for job scheduling

---

## Project Metadata

**Repository:** https://github.com/yourusername/deriva
**License:** MIT
**Python Version:** 3.10+
**Status:** Alpha (MVP Phase 1 Complete)

---

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for how to contribute to this project.

---

## Versioning

- **0.1.x** - MVP (Phase 1): YouTube only, basic drift
- **0.2.x** - Multi-platform (Phase 2): Reddit, Google, Instagram
- **0.3.x** - UI (Phase 2): Chrome extension, web dashboard
- **1.0.0** - Production-ready (Phase 3): Full features, stable API

---

[Unreleased]: https://github.com/yourusername/deriva/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/yourusername/deriva/releases/tag/v0.1.0
