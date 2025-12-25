#!/bin/bash

# ========================================
# Facebook Group Crawler - Project Setup
# ========================================

echo "🚀 Initializing Facebook Group Crawler..."
echo ""

# Create virtual environment
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
else
    echo "✅ Virtual environment already exists"
fi

# Activate virtual environment
echo "🔌 Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo "⬆️  Upgrading pip..."
pip install --upgrade pip -q

# Install dependencies
echo "📥 Installing dependencies..."
pip install -r requirements.txt

# Install Playwright browser
echo "🌐 Installing browser for Playwright..."
playwright install 

echo ""
echo "✅ Setup complete!"
echo ""
echo "To start using the project:"
echo "  source venv/bin/activate"
echo "  python main.py"
echo ""
