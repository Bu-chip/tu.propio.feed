# Contributing to Deriva

Thank you for your interest in contributing to Deriva! This document provides guidelines and information for contributors.

---

## 🎯 Project Goals

Deriva aims to:
1. Break algorithmic filter bubbles through semantic drift
2. Maintain user privacy (all local processing)
3. Be transparent and educational (open source)
4. Avoid detection while respecting platform resources

---

## 🤝 How to Contribute

### Areas Needing Help

1. **Platform Injectors**
   - Reddit injector implementation
   - Google Search improvements
   - Instagram injector (requires auth)
   - Twitter/X injector

2. **Anti-Detection**
   - Improved human behavior simulation
   - Pattern randomization
   - Stealth techniques

3. **Knowledge Graph Integration**
   - Better Wikidata SPARQL queries
   - Alternative knowledge sources (ConceptNet, DBpedia)
   - Multi-language support

4. **UI/UX**
   - Chrome extension (Phase 2)
   - Web dashboard
   - Visualization improvements

5. **Documentation**
   - Tutorials
   - Video guides
   - Translations

6. **Testing**
   - Unit tests
   - Integration tests
   - Platform-specific tests

---

## 🛠️ Development Setup

### 1. Fork & Clone

```bash
git fork https://github.com/yourusername/deriva.git
git clone https://github.com/YOUR_USERNAME/deriva.git
cd deriva
```

### 2. Setup Environment

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
playwright install chromium
```

### 3. Install Development Dependencies

```bash
pip install -r requirements-dev.txt  # TODO: Create this
```

### 4. Run Tests

```bash
pytest
pytest --cov=deriva --cov-report=html
```

### 5. Code Style

We use:
- **Black** for formatting
- **Flake8** for linting
- **mypy** for type checking

```bash
# Format code
black deriva/ tests/

# Check linting
flake8 deriva/ tests/

# Type checking
mypy deriva/
```

---

## 📝 Coding Guidelines

### Python Style

- Follow PEP 8
- Use type hints
- Write docstrings (Google style)
- Keep functions < 50 lines when possible
- Maximum line length: 120 characters

**Example:**

```python
def drift(
    self,
    seed_concepts: List[str],
    num_concepts: int = 5,
) -> List[Concept]:
    """
    Perform semantic drift from seed concepts.

    Args:
        seed_concepts: Starting concepts/keywords
        num_concepts: Number of tangential concepts to return

    Returns:
        List of tangentially related concepts

    Raises:
        ValueError: If seed_concepts is empty
    """
    pass
```

### Git Commits

Use conventional commits format:

```
feat: add Reddit injector
fix: resolve YouTube selector issue
docs: update installation guide
test: add semantic drift tests
refactor: improve query generator
```

### Branch Naming

```
feature/reddit-injector
bugfix/youtube-selector
docs/contributing-guide
```

---

## 🧪 Testing

### Writing Tests

- Place tests in `tests/` directory
- Name test files `test_*.py`
- Use descriptive test names

**Example:**

```python
def test_semantic_drift_returns_correct_distance():
    """Test that drift returns concepts at specified distance."""
    engine = SemanticDriftEngine(drift_distance=(2, 2))
    concepts = engine.drift(["Python"], num_concepts=5)

    assert all(c.distance == 2 for c in concepts)
```

### Running Tests

```bash
# All tests
pytest

# Specific file
pytest tests/test_semantic_drift.py

# With coverage
pytest --cov=deriva

# Verbose
pytest -v
```

---

## 🚀 Pull Request Process

### 1. Create Feature Branch

```bash
git checkout -b feature/your-feature-name
```

### 2. Make Changes

- Write code
- Add tests
- Update documentation

### 3. Test Thoroughly

```bash
pytest
black deriva/ tests/
flake8 deriva/ tests/
```

### 4. Commit

```bash
git add .
git commit -m "feat: your feature description"
```

### 5. Push & Create PR

```bash
git push origin feature/your-feature-name
```

Then create Pull Request on GitHub.

### PR Checklist

- [ ] Tests pass
- [ ] Code formatted with Black
- [ ] Docstrings added/updated
- [ ] Documentation updated (if needed)
- [ ] CHANGELOG.md updated (for significant changes)
- [ ] No breaking changes (or clearly documented)

---

## 🐛 Reporting Bugs

### Before Reporting

1. Check existing issues
2. Test with latest version
3. Try with minimal configuration

### Bug Report Template

```markdown
**Describe the bug**
A clear description of what the bug is.

**To Reproduce**
Steps to reproduce the behavior:
1. Run command '...'
2. See error

**Expected behavior**
What you expected to happen.

**Environment:**
- OS: [e.g., Ubuntu 22.04]
- Python version: [e.g., 3.11.5]
- Deriva version: [e.g., 0.1.0]

**Logs**
Attach relevant logs (deriva.log)

**Additional context**
Any other context about the problem.
```

---

## 💡 Feature Requests

We welcome feature ideas! Please:

1. Check existing feature requests
2. Describe the use case clearly
3. Explain expected behavior
4. Consider implementation complexity

Use GitHub Discussions for brainstorming.

---

## 🔒 Security

### Reporting Security Issues

**DO NOT** open public issues for security vulnerabilities.

Instead:
1. Email: security@deriva.example.com (TODO: Set up)
2. Provide detailed description
3. We'll respond within 48 hours

### Security Considerations

When contributing, consider:
- Never store credentials
- Minimize data collection
- Use secure communication (HTTPS)
- Avoid known CVEs in dependencies

---

## 📜 Code of Conduct

### Our Standards

- Be respectful and inclusive
- Welcome diverse perspectives
- Focus on constructive criticism
- Accept responsibility for mistakes

### Enforcement

Violations can be reported to: conduct@deriva.example.com

---

## 📚 Resources

### Documentation

- [README.md](README.md) - Project overview
- [INSTALL.md](INSTALL.md) - Installation guide
- [USAGE.md](USAGE.md) - Usage instructions
- [Architecture.md](docs/Architecture.md) - Technical architecture (TODO)

### External Resources

- [Playwright Docs](https://playwright.dev/)
- [Wikipedia API](https://www.mediawiki.org/wiki/API)
- [Wikidata SPARQL](https://query.wikidata.org/)
- [NetworkX Docs](https://networkx.org/)

---

## 🎓 Learning Path

### For Beginners

1. Read the README and USAGE guide
2. Run Deriva locally
3. Browse the code
4. Fix simple issues (labeled `good-first-issue`)
5. Join discussions

### For Advanced Contributors

1. Study the architecture
2. Review semantic drift algorithm
3. Improve anti-detection techniques
4. Add new platform injectors
5. Optimize performance

---

## 🏆 Recognition

Contributors will be:
- Listed in CONTRIBUTORS.md
- Mentioned in release notes
- Credited in documentation

---

## ❓ Questions?

- **GitHub Discussions:** For general questions
- **GitHub Issues:** For bugs and features
- **Email:** contribute@deriva.example.com (TODO)

---

**Thank you for contributing to breaking filter bubbles! 🌊**
