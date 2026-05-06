#!/bin/bash

# GitHub Repository Setup Script
# Run this script to authenticate and push to GitHub

echo "================================================"
echo "🚀 GitHub Repository Setup for LLM Monitoring"
echo "================================================"
echo ""

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${YELLOW}Step 1: Authenticate with GitHub CLI${NC}"
echo "Run this command and follow the prompts:"
echo ""
echo -e "${BLUE}  gh auth login${NC}"
echo ""
echo "Choose:"
echo "  - GitHub.com"
echo "  - HTTPS (recommended)"
echo "  - Login with a web browser"
echo ""
read -p "Press Enter after you've completed authentication..."

# Check if authenticated
if gh auth status &>/dev/null; then
    echo -e "${GREEN}✓ Authenticated successfully!${NC}"
    echo ""
else
    echo "Please run: gh auth login"
    exit 1
fi

echo -e "${YELLOW}Step 2: Create GitHub Repository${NC}"
echo ""
echo "Creating private repository 'llm-monitoring'..."
echo ""

gh repo create llm-monitoring \
    --private \
    --description "LLM monitoring system for cost tracking and usage analytics" \
    --source=. \
    --remote=origin \
    --push

if [ $? -eq 0 ]; then
    echo ""
    echo -e "${GREEN}================================================${NC}"
    echo -e "${GREEN}✨ Success! Repository created and code pushed!${NC}"
    echo -e "${GREEN}================================================${NC}"
    echo ""
    echo "Repository URL:"
    gh repo view --web --json url -q .url
    echo ""
    echo "To view your repository, run:"
    echo -e "${BLUE}  gh repo view --web${NC}"
    echo ""
else
    echo ""
    echo -e "${YELLOW}Alternative: Manual Setup${NC}"
    echo ""
    echo "1. Create repository on GitHub:"
    echo "   https://github.com/new"
    echo ""
    echo "2. Then run these commands:"
    echo -e "${BLUE}"
    echo "   git remote add origin https://github.com/YOUR_USERNAME/llm-monitoring.git"
    echo "   git push -u origin main"
    echo -e "${NC}"
fi
