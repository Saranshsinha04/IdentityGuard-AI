# Contributing to IdentityGuard AI

Thank you for your interest in contributing to IdentityGuard AI! This document provides guidelines for contributing to the project.

## Code of Conduct

- Be respectful and inclusive
- Provide constructive feedback
- Focus on what is best for the community
- Show empathy towards other community members

## Getting Started

### Prerequisites

- Python 3.10+
- Node.js 18+
- Git

### Setup Development Environment

```bash
# Fork and clone the repository
git clone https://github.com/yourusername/identityguard-ai.git
cd identityguard-ai

# Set up backend
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

# Set up frontend
cd ../frontend
npm install

# Return to root
cd ..
```

## Development Workflow

### 1. Create a Branch

```bash
git checkout -b feature/your-feature-name
# or
git checkout -b fix/your-bug-fix
```

### 2. Make Changes

- Follow the existing code style
- Add type hints
- Write docstrings
- Add tests for new functionality

### 3. Test Your Changes

```bash
# Backend tests
cd backend
pytest tests/

# Frontend tests
cd frontend
npm test

# Type checking
cd backend
mypy app/
```

### 4. Commit Changes

```bash
git add .
git commit -m "feat: add new feature"  # Use conventional commits
```

### 5. Push and Create Pull Request

```bash
git push origin feature/your-feature-name
```

Then create a pull request on GitHub.

## Code Style

### Python

- Follow PEP 8
- Use type hints
- Write docstrings for functions and classes
- Maximum line length: 100 characters

```python
from typing import Dict, List, Optional

def process_document(image: np.ndarray, config: Dict) -> Optional[Dict]:
    """
    Process document image and extract information.
    
    Args:
        image: Document image as numpy array
        config: Processing configuration dictionary
        
    Returns:
        Extracted information dictionary or None if processing fails
    """
    pass
```

### TypeScript/React

- Use functional components
- Follow React best practices
- Add PropTypes or TypeScript types
- Use Tailwind CSS for styling

```typescript
interface DocumentUploadProps {
  onResult: (result: ExtractionResponse) => void;
}

export default function DocumentUpload({ onResult }: DocumentUploadProps) {
  // Component logic
}
```

## Testing

### Backend Tests

```python
# tests/test_image_processing.py
import pytest
from app.utils.image_processing import ImageProcessor

def test_blur_detection():
    processor = ImageProcessor()
    # Test implementation
    assert processor.detect_blur(test_image) > 0
```

### Frontend Tests

```typescript
// components/__tests__/DocumentUpload.test.tsx
import { render, screen } from '@testing-library/react';
import DocumentUpload from '../DocumentUpload';

test('renders upload button', () => {
  render(<DocumentUpload onResult={() => {}} />);
  expect(screen.getByText('Extract Information')).toBeInTheDocument();
});
```

## Documentation

- Update README.md for user-facing changes
- Add docstrings to new functions
- Update API documentation for new endpoints
- Add comments for complex logic

## Pull Request Guidelines

### PR Title Format

Use conventional commits:

- `feat:` New feature
- `fix:` Bug fix
- `docs:` Documentation changes
- `style:` Code style changes (formatting)
- `refactor:` Code refactoring
- `test:` Adding or updating tests
- `chore:` Maintenance tasks

### PR Description

Include:

- Description of changes
- Motivation for the change
- Related issues
- Screenshots for UI changes
- Testing performed

### Review Process

1. Automated checks (CI/CD)
2. Code review by maintainers
3. Address feedback
4. Approval and merge

## Issues

### Reporting Bugs

Use the issue template and include:

- Description of the bug
- Steps to reproduce
- Expected behavior
- Actual behavior
- Environment details

### Feature Requests

Use the issue template and include:

- Description of the feature
- Use case
- Proposed implementation
- Alternatives considered

## Questions

For questions, please:
- Check existing documentation
- Search existing issues
- Create a new issue with the "question" label

## Recognition

Contributors will be recognized in:
- CONTRIBUTORS.md file
- Release notes
- Project documentation

Thank you for contributing to IdentityGuard AI!
