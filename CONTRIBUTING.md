# Contributing to Document Processor

Thank you for your interest in contributing to the Document Processor project! This document provides guidelines for contributing to this project.

## How to Contribute

### Reporting Issues

Before creating bug reports, please check the existing issues to see if the problem has already been reported.

When creating a bug report, please include:

- A clear and descriptive title
- A detailed description of the issue
- Steps to reproduce the problem
- Expected behavior vs actual behavior
- Your operating system and Python version
- Any error messages or logs

### Suggesting Enhancements

We welcome feature requests! When suggesting enhancements:

- Describe the feature in detail
- Explain why this feature would be useful
- Provide examples of how it would work

### Code Contributions

#### Development Setup

1. Fork the repository
2. Clone your fork locally
3. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```
4. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

#### Making Changes

1. Create a new branch for your feature/fix
2. Make your changes
3. Test your changes thoroughly
4. Ensure the code follows the existing style
5. Update documentation if necessary

#### Code Style

- Follow PEP 8 style guidelines
- Use meaningful variable and function names
- Add comments for complex logic
- Keep functions focused and concise

#### Testing

Before submitting a pull request:

1. Test with different document formats (PDF, EPUB, etc.)
2. Test with various file sizes
3. Verify error handling works correctly
4. Ensure the script runs without errors

#### Submitting Changes

1. Commit your changes with clear, descriptive commit messages
2. Push to your fork
3. Create a pull request with:
   - A clear description of the changes
   - Any relevant issue numbers
   - Screenshots if UI changes are involved

## Code of Conduct

- Be respectful and inclusive
- Focus on constructive feedback
- Help others learn and grow

## Questions?

If you have questions about contributing, feel free to open an issue or reach out to the maintainers.

Thank you for contributing to Document Processor! 