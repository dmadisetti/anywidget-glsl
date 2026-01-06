# Contributing to anywidget-glsl

Thank you for your interest in contributing to anywidget-glsl! This document provides guidelines and information for contributors.

## Table of Contents

- [Code of Conduct](#code-of-conduct)
- [Getting Started](#getting-started)
- [Development Setup](#development-setup)
- [Project Structure](#project-structure)
- [Coding Standards](#coding-standards)
- [Testing](#testing)
- [Submitting Changes](#submitting-changes)
- [Release Process](#release-process)

## Code of Conduct

We are committed to providing a welcoming and inclusive environment. Please be respectful and constructive in all interactions.

## Getting Started

### Prerequisites

- Python ≥ 3.13
- Git
- Basic knowledge of GLSL/WebGL (for shader-related contributions)

### Finding Something to Work On

- Check the [Issues](https://github.com/manzt/anywidget-glsl/issues) page for open issues
- Look for issues labeled `good first issue` for beginner-friendly tasks
- Issues labeled `help wanted` are particularly suitable for community contributions

## Development Setup

### 1. Clone the Repository

```bash
git clone https://github.com/manzt/anywidget-glsl.git
cd anywidget-glsl
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

### 3. Install in Editable Mode

```bash
pip install -e ".[dev]"
```

This installs the package in editable mode with all development dependencies (pytest, ruff, etc.).

### 4. Verify Installation

```bash
python -c "from anywidget_glsl import ToyGLSL; print('Success!')"
```

### 5. Run Examples

```bash
# Run example notebooks
marimo edit example.py
marimo edit globe_pipeline.py
```

## Project Structure

```
anywidget-glsl/
├── anywidget_glsl/          # Main package
│   ├── __init__.py          # Package exports
│   ├── widget.py            # GLSLWidget and ToyGLSL classes
│   ├── uniform.py           # Uniform type definitions
│   ├── pipeline.py          # Vertex+Fragment pipeline API
│   ├── connectors.py        # String-free wiring system
│   ├── src/
│   │   └── glsl.js          # WebGL2 frontend (1060 lines)
│   ├── filters/             # Built-in filter effects
│   │   ├── blur.py
│   │   └── trail.py
│   └── demos/               # Demo implementations
│       └── maze.py
├── tests/                   # Test suite
├── examples/                # Example notebooks
├── docs/                    # Additional documentation
├── pyproject.toml           # Package configuration
├── README.md                # Main documentation
└── CONTRIBUTING.md          # This file
```

### Key Files

- **widget.py**: Core `GLSLWidget` class built on AnyWidget, handles Python↔JavaScript synchronization via traitlets
- **uniform.py**: Defines uniform types (Vec2, Vec3, Texture2D, etc.) with GLSL type mapping
- **src/glsl.js**: WebGL2 frontend implementation, handles shader compilation and rendering
- **pipeline.py**: Implements the vertex+fragment pipeline API
- **connectors.py**: Implements the string-free connector system using `ConnectorRef` and `Output`

## Coding Standards

### Python Code Style

- **Indentation**: 4 spaces (no tabs)
- **Line length**: 100 characters (enforced by ruff)
- **Naming**:
  - Functions and variables: `snake_case`
  - Classes: `PascalCase`
  - Constants: `UPPER_SNAKE_CASE`
- **Type hints**: Required for all new code and modified functions
- **Docstrings**: Use Google-style docstrings for public APIs

### JavaScript/GLSL Code Style

- **JavaScript** (`src/glsl.js`):
  - ES2015+ syntax
  - 2-space indentation
  - Use semicolons
- **GLSL**: Standard GLSL ES 3.00 formatting

### Linting and Formatting

We use [Ruff](https://github.com/astral-sh/ruff) for linting and formatting:

```bash
# Check for issues
ruff check .

# Auto-fix issues
ruff check . --fix

# Format code
ruff format .
```

Run these commands before committing to ensure code quality.

## Testing

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=anywidget_glsl --cov-report=html

# Run specific test file
pytest tests/test_uniform.py

# Run specific test
pytest tests/test_uniform.py::test_vec2_validation
```

### Writing Tests

- Place tests in the `tests/` directory
- Name test files `test_*.py`
- Name test functions `test_*`
- Use descriptive test names that explain what is being tested

Example test structure:

```python
import pytest
from anywidget_glsl import uniform

def test_vec2_creates_with_valid_data():
    """Test that Vec2 uniform accepts valid 2D numpy arrays."""
    import numpy as np
    vec = uniform.Vec2()
    data = np.array([1.0, 2.0], dtype=np.float32)
    vec.set(data)  # Should not raise

def test_vec2_rejects_invalid_shape():
    """Test that Vec2 uniform rejects arrays with wrong shape."""
    import numpy as np
    vec = uniform.Vec2()
    with pytest.raises(ValueError):
        vec.set(np.array([1.0, 2.0, 3.0], dtype=np.float32))
```

### Testing Coverage Goals

- Aim for >80% code coverage
- All public APIs must have tests
- Critical paths (uniform validation, shader compilation) require comprehensive tests

## Submitting Changes

### 1. Create a Branch

```bash
git checkout -b feature/my-feature-name
# or
git checkout -b fix/issue-123
```

Use prefixes:
- `feature/` - New features
- `fix/` - Bug fixes
- `docs/` - Documentation changes
- `test/` - Test additions/changes
- `refactor/` - Code refactoring

### 2. Make Your Changes

- Write clean, well-documented code
- Add tests for new functionality
- Update documentation as needed
- Follow the coding standards above

### 3. Commit Your Changes

Write clear, concise commit messages:

```
<type>(<scope>): <subject>

<optional body>

<optional footer>
```

**Types:**
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `test`: Test additions/changes
- `refactor`: Code refactoring
- `perf`: Performance improvements
- `chore`: Build/tooling changes

**Examples:**

```
feat(pipeline): add support for indexed draws

Add support for gl.drawElements with index buffers in the Pipeline API.
This enables rendering of complex meshes with shared vertices.

Closes #42
```

```
fix(uniform): validate texture dimensions before upload

Ensure texture width/height are powers of 2 for WebGL compatibility.
```

### 4. Run Tests and Linting

```bash
# Format code
ruff format .

# Check for linting issues
ruff check . --fix

# Run tests
pytest

# Check test coverage
pytest --cov=anywidget_glsl
```

### 5. Push and Create Pull Request

```bash
git push origin feature/my-feature-name
```

Then create a pull request on GitHub with:

- **Clear title** describing the change
- **Description** explaining what and why
- **Related issues** linked with `Fixes #123` or `Relates to #456`
- **Screenshots/demos** for visual changes
- **Testing instructions** for reviewers

### Pull Request Checklist

- [ ] Code follows project style guidelines
- [ ] All tests pass
- [ ] New tests added for new functionality
- [ ] Documentation updated (README, docstrings, etc.)
- [ ] No breaking changes (or clearly documented if necessary)
- [ ] Commit messages follow conventions
- [ ] PR description is clear and complete

## Development Tips

### Working with the Frontend (glsl.js)

The WebGL2 frontend is in `anywidget_glsl/src/glsl.js`. Changes to this file require reinstalling:

```bash
# After editing glsl.js
pip install -e .

# Then restart your notebook kernel
```

### Debugging Shaders

- GLSL errors are mapped back to source using `#line` directives
- Check the browser console for WebGL warnings
- Use `console.log()` in `glsl.js` for JavaScript debugging

### Testing in Notebooks

Create test notebooks in `examples/` to manually verify changes:

```python
import marimo as mo
from anywidget_glsl import ToyGLSL

class TestShader(ToyGLSL):
    time = True
    _glsl = r"""
    void mainImage(out vec4 fragColor, in vec2 fragCoord) {
        // Your test shader here
    }
    """

TestShader()
```

### Security Considerations

- Always validate numpy array shapes and dtypes before GPU upload
- Sanitize user-provided shader code is not currently supported (shaders run in browser sandbox)
- Avoid adding dependencies with known vulnerabilities

## Release Process

(For maintainers)

1. Update version in `pyproject.toml`
2. Update `CHANGELOG.md` with release notes
3. Create git tag: `git tag v1.0.0`
4. Push tag: `git push origin v1.0.0`
5. GitHub Actions will automatically build and publish to PyPI

## Questions?

- Open an [issue](https://github.com/manzt/anywidget-glsl/issues) for bugs or feature requests
- Check existing issues and documentation first
- Be respectful and constructive in all communications

## License

By contributing to anywidget-glsl, you agree that your contributions will be licensed under the Apache License 2.0.

Thank you for contributing! 🎨
