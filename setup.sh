#!/bin/bash

# Legacy Legends Press - Setup Script
# Ensures all dependencies are installed for autonomous operation

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" &> /dev/null && pwd )"

echo "🔧 Setting up Legacy Legends Press Bot..."
echo "📁 Installation directory: $SCRIPT_DIR"

# Update system packages
echo "📦 Updating system packages..."
sudo apt update

# Install Python 3 and pip if not present
if ! command -v python3 &> /dev/null; then
    echo "🐍 Installing Python 3..."
    sudo apt install -y python3 python3-pip
fi

# Install tmux if not present
if ! command -v tmux &> /dev/null; then
    echo "🖥️  Installing tmux..."
    sudo apt install -y tmux
fi

# Create directory structure
mkdir -p "$SCRIPT_DIR/agents"
mkdir -p "$SCRIPT_DIR/books"

# Install Python dependencies
echo "📦 Installing Python dependencies..."
pip3 install --upgrade pip
pip3 install python-telegram-bot aiohttp aiofiles python-dotenv

# Make scripts executable
chmod +x "$SCRIPT_DIR/full_auto_bookbot.sh"

# Check for .env file
if [ ! -f "$SCRIPT_DIR/.env" ]; then
    echo "⚠️  Creating .env template..."
    cat > "$SCRIPT_DIR/.env" << 'EOF'
# Legacy Legends Press Environment Variables
OPENROUTER_API_KEY=sk-your-openrouter-key-here
MODEL=openrouter/google/gemini-2.0
TELEGRAM_BOT_TOKEN=your-telegram-bot-token-here
EOF
    echo "📝 Please edit $SCRIPT_DIR/.env with your actual API keys"
else
    echo "✅ .env file already exists"
fi

# Test Python imports
echo "🧪 Testing Python dependencies..."
python3 -c "
import telegram
import aiohttp
import aiofiles
import dotenv
print('✅ All Python dependencies installed successfully!')
" 2>/dev/null || echo "⚠️  Some Python dependencies may not be installed correctly"

echo ""
echo "✅ Setup complete!"
echo "📝 Next steps:"
echo "1. Edit $SCRIPT_DIR/.env with your API keys"
echo "   - Get Telegram Bot Token from @BotFather"
echo "   - Get OpenRouter API Key from https://openrouter.ai/"
echo "2. Run: ./full_auto_bookbot.sh"
echo "3. Use Telegram commands to start writing biographies"
echo ""
echo "🔧 Troubleshooting:"
echo "  - Check logs: tmux attach -t bookbot"
echo "  - Verify .env file has correct API keys"
echo "  - Ensure Python 3.8+ is installed"
