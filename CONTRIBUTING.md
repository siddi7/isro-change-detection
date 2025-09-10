# Contributing to ISRO Change Detection

Thank you for your interest in contributing to the ISRO Change Detection project! We welcome contributions from the community to help improve this project.

## Code of Conduct

This project and everyone participating in it is governed by our [Code of Conduct](CODE_OF_CONDUCT.md). By participating, you are expected to uphold this code.

## How to Contribute

### Reporting Issues

If you find a bug or have a feature request, please check the [existing issues](https://github.com/yourusername/isro-change-detection/issues) to see if it has already been reported. If not, please open a new issue with the following information:

- A clear and descriptive title
- A detailed description of the issue or feature request
- Steps to reproduce the issue (if applicable)
- Expected vs. actual behavior
- Screenshots or error messages (if applicable)
- Your environment (OS, Python version, etc.)

### Making Changes

1. **Fork the repository** on GitHub
2. **Clone your fork** to your local machine
   ```bash
   git clone https://github.com/yourusername/isro-change-detection.git
   cd isro-change-detection
   ```

3. **Create a new branch** for your changes
   ```bash
   git checkout -b feature/your-feature-name
   # or
   git checkout -b bugfix/description-of-fix
   ```

4. **Set up the development environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   pre-commit install
   ```

5. **Make your changes** following the coding standards

6. **Run tests** to ensure nothing is broken
   ```bash
   pytest
   ```

7. **Commit your changes** with a clear and concise commit message
   ```bash
   git add .
   git commit -m "Brief description of changes"
   ```

8. **Push your changes** to your fork
   ```bash
   git push origin your-branch-name
   ```

9. **Create a Pull Request** (PR) from your fork to the main repository
   - Provide a clear title and description
   - Reference any related issues
   - Request reviews from maintainers if needed

## Development Guidelines

### Code Style

We use the following tools to maintain code quality:

- **Black** for code formatting
- **isort** for import sorting
- **Flake8** for linting
- **Mypy** for static type checking

Run these tools before committing:
```bash
black .
isort .
flake8
mypy .
```

### Testing

- Write tests for new features and bug fixes
- Ensure all tests pass before submitting a PR
- Use descriptive test function names
- Follow the Arrange-Act-Assert pattern

### Documentation

- Update documentation when adding new features or changing behavior
- Use Google-style docstrings for functions and classes
- Keep the README up to date

## Review Process

1. A maintainer will review your PR as soon as possible
2. You may be asked to make changes or provide additional information
3. Once approved, your changes will be merged into the main branch

## Getting Help

If you have any questions or need help, please:

1. Check the [documentation](README.md)
2. Search the [issues](https://github.com/yourusername/isro-change-detection/issues)
3. Open a new issue if your question hasn't been answered

## Thank You!

Your contributions help make this project better for everyone. We appreciate your time and effort!
