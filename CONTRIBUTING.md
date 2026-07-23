# Contributing to FM Indoor Positioning

Thank you for your interest in contributing! This project welcomes contributions from everyone.

## How to Contribute

### Reporting Bugs
- Check if the bug has already been reported in Issues
- Include system information (OS, Python version, RTL-SDR model)
- Provide steps to reproduce
- Include error logs from `fm_locator.log`

### Suggesting Features
- Check if the feature has already been requested
- Explain the use case and benefits
- Consider if it fits the project scope

### Submitting Code
1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Make your changes
4. Test thoroughly
5. Commit with clear messages (`git commit -m 'Add amazing feature'`)
6. Push to your branch (`git push origin feature/amazing-feature`)
7. Open a Pull Request

## Development Setup

```bash
# Clone your fork
git clone https://github.com/YOUR-USERNAME/fm-indoor-positioning.git
cd fm-indoor-positioning

# Create virtual environment
python -m venv venv
source venv/bin/activate  # or .\venv\Scripts\Activate.ps1 on Windows

# Install dependencies
pip install -r requirements.txt

# Run tests
python diagnostic.py
```

## Code Style
- Follow PEP 8 guidelines
- Add docstrings to functions
- Keep functions focused and modular
- Add comments for complex logic

## Testing
- Test with demo data first
- Test with real RTL-SDR hardware if available
- Check cross-platform compatibility
- Run diagnostic tool to verify

## Areas for Contribution

### High Priority
- Machine learning classifiers (Random Forest, KNN)
- Mobile app (Android/iOS)
- Better error handling for edge cases
- Performance optimizations

### Medium Priority
- Additional visualization types
- Multi-floor support
- Integration with mapping services
- Alternative SDR hardware support

### Documentation
- Translation to other languages
- Video tutorials
- More usage examples
- Hardware setup guides

## Questions?
- Open an issue for discussion
- Check existing documentation
- Review closed issues for similar questions

Thank you for contributing! 🎉
