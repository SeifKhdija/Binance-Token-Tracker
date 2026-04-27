#!/bin/bash

# Binance Meme Coin Tracker - Setup Script for macOS/Linux
# This script sets up the project and starts the application

set -e

echo ""
echo "=========================================="
echo "🚀 Binance Meme Coin Tracker - Setup"
echo "=========================================="
echo ""

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check Python version
echo "🔍 Checking Python installation..."
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}✗ Python3 not found. Please install Python 3.8 or higher.${NC}"
    exit 1
fi

PYTHON_VERSION=$(python3 -c 'import sys; print(".".join(map(str, sys.version_info[:2])))')
echo -e "${GREEN}✓ Python $PYTHON_VERSION found${NC}"

# Create virtual environment
echo ""
echo "📦 Setting up virtual environment..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo -e "${GREEN}✓ Virtual environment created${NC}"
else
    echo -e "${GREEN}✓ Virtual environment already exists${NC}"
fi

# Activate virtual environment
echo ""
echo "🔗 Activating virtual environment..."
source venv/bin/activate
echo -e "${GREEN}✓ Virtual environment activated${NC}"

# Upgrade pip
echo ""
echo "🔄 Upgrading pip..."
pip install --upgrade pip setuptools wheel > /dev/null 2>&1
echo -e "${GREEN}✓ pip upgraded${NC}"

# Install requirements
echo ""
echo "📥 Installing dependencies..."
pip install -r requirements.txt
echo -e "${GREEN}✓ All dependencies installed${NC}"

# Test the analysis module
echo ""
echo "🧪 Testing analysis module..."
python3 test_analysis.py

echo ""
echo "=========================================="
echo -e "${GREEN}✓ Setup complete!${NC}"
echo "=========================================="
echo ""
echo "📱 To start the application, run:"
echo -e "${YELLOW}python3 app.py${NC}"
echo ""
echo "Then open your browser to:"
echo -e "${YELLOW}http://localhost:5000${NC}"
echo ""
echo "=========================================="
echo ""
