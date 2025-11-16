#!/bin/bash

echo "🚀 Setting up Egyptian Produce AI System with CrewAI..."

# Check if uv is installed
if ! command -v uv &> /dev/null; then
    echo "📦 Installing uv package manager..."
    curl -LsSf https://astral.sh/uv/install.sh | sh
    source $HOME/.cargo/env
fi

# Create virtual environment with Python 3.10+ (required for CrewAI)
echo "🐍 Creating Python virtual environment..."
python3 -m venv venv
source venv/bin/activate

# Upgrade pip
echo "📋 Upgrading pip..."
pip install --upgrade pip

# Install dependencies
echo "📦 Installing Python dependencies..."
pip install -r requirements.txt

# Install Playwright browsers
echo "🌐 Installing Playwright browsers..."
python -m playwright install

# Create necessary directories
echo "📁 Creating directory structure..."
mkdir -p data/raw
mkdir -p data/processed  
mkdir -p data/predictions
mkdir -p data/historical
mkdir -p data/results

# Create .env file template if it doesn't exist
if [ ! -f .env ]; then
    echo "📝 Creating .env template..."
    cat > .env << EOL
# Egyptian Produce AI System Environment Variables

# Required: Google AI API Key for Gemini
GOOGLE_API_KEY=your_google_api_key_here

# Optional: Serper API Key for web search (get from https://serper.dev/)
SERPER_API_KEY=your_serper_api_key_here

# Database Configuration
DATABASE_PATH=data/historical/produce_history.db

# Scraping Configuration
SCRAPING_DELAY=2
REQUEST_TIMEOUT=15
MAX_RETRIES=3
EOL
    echo "📝 Created .env template file"
fi

echo ""
echo "✅ Setup complete!"
echo ""
echo "📝 Next steps:"
echo "1. Edit .env file and add your API keys:"
echo "   - GOOGLE_API_KEY: Get free API key from https://aistudio.google.com/"
echo "   - SERPER_API_KEY: Get from https://serper.dev/ (optional for advanced search)"
echo ""
echo "2. Activate the virtual environment:"
echo "   source venv/bin/activate"
echo ""
echo "3. Run the Egyptian Produce AI System:"
echo "   python main.py"
echo ""
echo "🌍 System Architecture:"
echo "   🔍 SearchAgent - Finds Egyptian produce websites using Serper API"
echo "   🕷️  ScraperAgent - Extracts data from Oboor Market and other sites"
echo "   🔧 StructurerAgent - Cleans and normalizes scraped data"
echo "   📊 PredictorAgent - Forecasts prices and analyzes trends"
echo "   💾 HistoryAgent - Manages historical data storage"
echo ""