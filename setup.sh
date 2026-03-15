#!/bin/bash

# Legacy Legends Press - Setup Script
# Ensures all dependencies are installed for autonomous operation

echo "🔧 Setting up Legacy Legends Press Bot..."

# Create directory structure
mkdir -p ~/ai-book-empire/agents
mkdir -p ~/ai-book-empire/books

# Install Python dependencies
echo "📦 Installing Python dependencies..."
pip install --upgrade pip
pip install python-telegram-bot aiohttp aiofiles python-dotenv

# Make scripts executable
chmod +x ~/ai-book-empire/full_auto_bookbot.sh

# Check for .env file
if [ ! -f ~/ai-book-empire/.env ]; then
    echo "⚠️  Creating .env template..."
    cat > ~/ai-book-empire/.env << 'EOF'
# Legacy Legends Press Environment Variables
OPENROUTER_API_KEY=sk-your-openrouter-key-here
MODEL=google/gemini-2.0-flash-exp:free
TELEGRAM_BOT_TOKEN=your-telegram-bot-token-here
EOF
    echo "📝 Please edit ~/ai-book-empire/.env with your actual API keys"
else
    echo "✅ .env file already exists"
fi

echo ""
echo "✅ Setup complete!"
echo "📝 Next steps:"
echo "1. Edit ~/ai-book-empire/.env with your API keys"
echo "2. Run: ./full_auto_bookbot.sh"
echo "3. Use Telegram commands to start writing biographies"
