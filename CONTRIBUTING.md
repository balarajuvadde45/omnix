# Contributing to Omnix

## Welcome! 👋

Thank you for your interest in contributing to Omnix Agent! This document provides guidelines and instructions for contributing.

## Code of Conduct

- Be respectful and inclusive
- Provide constructive feedback
- Focus on the code, not the person
- Report violations to conduct@omnix.dev

## Getting Started

### 1. Fork the Repository

```bash
git clone https://github.com/yourusername/omnix.git
cd omnix
```

### 2. Create a Branch

```bash
git checkout -b feature/your-feature
# or
git checkout -b fix/your-bug-fix
```

### 3. Setup Development Environment

```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows

pip install -r requirements.txt
pip install -r requirements-dev.txt
```

### 4. Make Your Changes

Follow the coding standards below.

### 5. Test Your Changes

```bash
# Run tests
pytest

# With coverage
pytest --cov=app

# Specific test file
pytest tests/test_api.py
```

### 6. Format Code

```bash
# Format with Black
black app/

# Sort imports
isort app/

# Lint
flake8 app/

# Type checking
mypy app/
```

### 7. Commit & Push

```bash
git add .
git commit -m "feature: add descriptive message"
git push origin feature/your-feature
```

### 8. Create Pull Request

- Clear title and description
- Reference related issues
- Include test coverage
- Add documentation if needed

## Coding Standards

### Python Style

Follow PEP 8:
```python
# Good
def process_request(user_id: int, message: str) -> Dict[str, Any]:
    """Process user request and return response."""
    result = {}
    # Implementation
    return result

# Bad
def processRequest(userId, msg):
    result = {}
    # Implementation
    return result
```

### Type Hints

Always include type hints:
```python
# Good
async def execute(self, query: str, limit: int = 10) -> List[str]:
    pass

# Bad
async def execute(self, query, limit=10):
    pass
```

### Docstrings

```python
def my_function(param: str) -> bool:
    """
    Brief description of function.
    
    Args:
        param: Description of param
        
    Returns:
        Description of return value
        
    Raises:
        ValueError: When something is invalid
        
    Example:
        >>> my_function("test")
        True
    """
    pass
```

### Error Handling

```python
# Good
try:
    result = await external_api_call()
except TimeoutError:
    logger.warning("API timeout")
    return {"error": "Service timeout"}
except ValueError as e:
    logger.error(f"Invalid input: {e}")
    raise
except Exception as e:
    logger.error(f"Unexpected error: {e}", exc_info=True)
    raise

# Bad
try:
    result = await external_api_call()
except:
    pass
```

## Module Organization

```
app/
├── api/              # API endpoints
├── agents/           # Agent implementation
├── tools/            # Tool definitions
├── models/           # Database models
├── services/         # Business logic
├── schemas/          # Request/response schemas
└── __init__.py
```

## Testing Requirements

- Minimum 80% code coverage
- All new features must have tests
- All bug fixes must have tests
- Integration tests for API endpoints

### Test Template

```python
import pytest
from unittest.mock import patch

@pytest.mark.asyncio
async def test_my_feature():
    """Test description."""
    # Arrange
    input_data = {"key": "value"}
    expected = {"result": "expected"}
    
    # Act
    result = await my_function(input_data)
    
    # Assert
    assert result == expected
```

## Documentation Standards

- Update README.md for major changes
- Add docstrings to all public functions
- Update API docs if changing endpoints
- Include examples in documentation

## Commit Message Convention

Follow Conventional Commits:

```
<type>(<scope>): <subject>

<body>

<footer>
```

### Types:
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation
- `style`: Code style (formatting)
- `refactor`: Code refactoring
- `test`: Test additions/updates
- `chore`: Maintenance

### Examples:
```
feat(agent): add multi-turn conversation support
fix(tools): handle timeout errors in search tool
docs(api): update authentication section
test(api): add integration tests for chat endpoint
```

## Pull Request Process

1. **Title**: Use conventional commit format
2. **Description**:
   - What changes were made?
   - What problem does it solve?
   - How was it tested?
3. **Review**: Address all feedback
4. **Merge**: Squash commits if needed

### PR Checklist
- [ ] Code follows style guide
- [ ] Tests pass locally
- [ ] Tests added/updated
- [ ] Documentation updated
- [ ] No unnecessary commits
- [ ] Clear PR description

## Adding New Features

### 1. Create an Issue First
Discuss the feature before implementing:
- Why is it needed?
- How will it work?
- Any concerns?

### 2. Design
For major features:
- Create design document
- Get feedback
- Update architecture docs

### 3. Implementation
- Break into small commits
- Keep commits focused
- Reference issue number

### 4. Testing
- Unit tests
- Integration tests
- E2E tests if applicable

### 5. Documentation
- API docs if it's an endpoint
- Tool docs if it's a tool
- README if it affects setup
- Examples in docstrings

## Adding New Tools

1. Create tool class in `app/tools/`
2. Inherit from `BaseTool`
3. Implement `execute()` method
4. Add to `AVAILABLE_TOOLS`
5. Write tests
6. Update tool documentation
7. Add example in API reference

## Bug Reporting

**Title**: Brief description
**Steps to reproduce**:
1. ...
2. ...

**Expected behavior**: What should happen
**Actual behavior**: What actually happens
**Environment**: OS, Python version, etc.
**Screenshots/Logs**: If applicable

## Feature Requests

**Description**: What feature?
**Problem**: What problem does it solve?
**Solution**: How should it work?
**Alternatives**: Any alternatives?

## Performance Improvements

- Profile before optimizing
- Include benchmarks
- Show improvement metrics
- Explain trade-offs

## Security Issues

⚠️ **Please report security issues privately** to security@omnix.dev

Do not create public issues for security vulnerabilities.

## Resources

- [Python Guide](https://docs.python-guide.org/)
- [FastAPI Docs](https://fastapi.tiangolo.com/)
- [LangChain Docs](https://python.langchain.com/)
- [Testing Best Practices](https://docs.pytest.org/)

## Recognition

Contributors will be:
- Added to CONTRIBUTORS.md
- Credited in release notes
- Mentioned in documentation

## Questions?

- Join discussions
- Email: hello@omnix.dev
- GitHub Issues

Thank you for contributing! 🚀
