#!/usr/bin/env bash
set -e

# Colors and formatting
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color
BOLD='\033[1m'

print_step() {
  echo -e "\n${BOLD}${GREEN}=== $1 ===${NC}\n"
}

print_warning() {
  echo -e "${YELLOW}WARNING: $1${NC}"
}

print_error() {
  echo -e "${RED}ERROR: $1${NC}"
}

confirm() {
  echo -e -n "${BOLD}$1 (y/N) ${NC}"
  read -r response
  [[ "$response" == "y" ]]
}

# Header
echo -e "${BOLD}${GREEN}"
echo "╔════════════════════════════════════╗"
echo "║   anywidget-glsl release script    ║"
echo "╚════════════════════════════════════╝"
echo -e "${NC}"

# Check if version is provided
if [ -z "$1" ]; then
  echo -e "\nUsage: ./release.sh <version>"
  echo "  Example: ./release.sh 1.0.0"
  print_error "Please specify version"
  exit 1
fi

NEW_VERSION=$1

# Validate version format (semver)
if [[ ! "$NEW_VERSION" =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]]; then
  print_error "Invalid version format. Use semver: X.Y.Z (e.g., 1.0.0)"
  exit 1
fi

# Check if on main branch
print_step "Checking git branch"
BRANCH=$(git branch --show-current)
if [ "$BRANCH" != "main" ]; then
  print_error "Not on main branch. Current branch: $BRANCH"
  echo "Please run: git checkout main"
  exit 1
fi

# Check git state
print_step "Checking git status"
if [ -n "$(git status --porcelain)" ]; then
  print_error "Git working directory is not clean"
  echo "Please commit or stash your changes first:"
  git status
  exit 1
fi

# Pull latest changes
print_step "Pulling latest changes"
git pull origin main

# Get current version
CURRENT_VERSION=$(grep '^version = ' pyproject.toml | cut -d '"' -f 2)

# Run tests
print_step "Running tests"
if ! uv run pytest; then
  print_error "Tests failed. Fix issues before releasing."
  exit 1
fi
echo -e "${GREEN}✓ All tests passed${NC}"

# Run linting
print_step "Running linter"
if ! uv run ruff check .; then
  print_error "Linting failed. Fix issues before releasing."
  exit 1
fi
echo -e "${GREEN}✓ Linting passed${NC}"

# Run formatter check
print_step "Checking code formatting"
if ! uv run ruff format --check .; then
  print_warning "Code is not formatted. Running formatter..."
  uv run ruff format .
fi
echo -e "${GREEN}✓ Code formatting OK${NC}"

# Summary and confirmation
echo -e "\n${BOLD}Release Summary:${NC}"
echo "  • Current Version: $CURRENT_VERSION"
echo "  • New Version: $NEW_VERSION"
echo "  • Files to be committed:"
echo "    - pyproject.toml"
echo "    - anywidget_glsl/__init__.py"
echo "    - CHANGELOG.md"
echo "    - RELEASE_CHECKLIST.md"

if ! confirm "Version numbers look correct?"; then
  print_warning "Please update version numbers manually and run this script again"
  exit 1
fi

if ! confirm "CHANGELOG.md is up to date?"; then
  print_warning "Please update CHANGELOG.md and run this script again"
  exit 1
fi

if ! confirm "Proceed with release?"; then
  print_warning "Release cancelled"
  exit 1
fi

# Commit version change
print_step "Committing release"
git add pyproject.toml anywidget_glsl/__init__.py CHANGELOG.md RELEASE_CHECKLIST.md
git commit -m "chore: prepare release v$NEW_VERSION"

# Push changes
if confirm "Push changes to remote?"; then
  git push origin main
  echo -e "${GREEN}✓ Changes pushed successfully${NC}"
else
  print_warning "Changes committed locally but not pushed"
fi

# Create and push tag
if confirm "Create and push tag v$NEW_VERSION?"; then
  git tag -a "v$NEW_VERSION" -m "Release v$NEW_VERSION"
  git push origin --tags
  echo -e "${GREEN}✓ Tag pushed successfully${NC}"

  # Provide GitHub release URL
  REPO_URL=$(git config --get remote.origin.url | sed 's/\.git$//' | sed 's/git@github.com:/https:\/\/github.com\//')
  echo -e "\n${BOLD}${GREEN}🎉 Release v$NEW_VERSION completed successfully! 🎉${NC}\n"
  echo -e "${YELLOW}Next steps:${NC}"
  echo "  1. Monitor the CI/CD: $REPO_URL/actions"
  echo "  2. Create GitHub release: $REPO_URL/releases/new?tag=v$NEW_VERSION"
  echo "  3. Verify PyPI publication: https://pypi.org/project/anywidget-glsl/$NEW_VERSION/"
  echo "  4. Test installation: pip install anywidget-glsl==$NEW_VERSION"
else
  print_warning "Tag not created. You can create it later with:"
  echo "  git tag -a \"v$NEW_VERSION\" -m \"Release v$NEW_VERSION\""
  echo "  git push origin --tags"
fi
