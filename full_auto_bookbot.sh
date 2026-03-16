#!/bin/bash

# Legacy Legends Press - Auto Book Bot Launcher
# Runs in detached tmux session for 24/7 VPS operation

SESSION_NAME="bookbot"
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" &> /dev/null && pwd )"

echo "🚀 Legacy Legends Press - Autonomous Biography Bot"
echo "📁 Working directory: $SCRIPT_DIR"

# Function to check if session exists
session_exists() {
    tmux has-session -t $SESSION_NAME 2>/dev/null
}

# Stop any existing Python telegram bots
echo "🛑 Stopping any existing bots..."
pkill -f telegram_bot.py 2>/dev/null

# Kill existing sessions
tmux kill-session -t bookbot 2>/dev/null
tmux kill-session -t agent_session 2>/dev/null
tmux kill-session -t empire 2>/dev/null

# Wait a moment for cleanup
sleep 3

# Verify no Python bots are running
RUNNING_BOTS=$(ps aux | grep -v grep | grep telegram_bot.py | wc -l)
if [ $RUNNING_BOTS -gt 0 ]; then
    echo "⚠️  Warning: Found $RUNNING_BOTS running telegram bots"
    ps aux | grep -v grep | grep telegram_bot.py
    echo "Force killing..."
    pkill -9 -f telegram_bot.py
    sleep 3
fi

# Check for existing tmux sessions
EXISTING_SESSIONS=$(tmux ls 2>/dev/null | wc -l)
if [ $EXISTING_SESSIONS -gt 0 ]; then
    echo "📋 Existing tmux sessions:"
    tmux ls
fi

# Verify environment file exists
if [ ! -f "$SCRIPT_DIR/.env" ]; then
    echo "❌ Error: .env file not found in $SCRIPT_DIR"
    echo "Please create .env file with:"
    echo "TELEGRAM_BOT_TOKEN=your_token_here"
    echo "OPENROUTER_API_KEY=your_key_here"
    echo "MODEL=openai/gpt-4o-mini"
    exit 1
fi

# Create books and output directories if they don't exist
mkdir -p "$SCRIPT_DIR/books"
mkdir -p "$SCRIPT_DIR/output_books"

# Create new tmux session
echo "🚀 Starting new tmux session: $SESSION_NAME"
tmux new-session -d -s $SESSION_NAME

# Load environment variables and start the bot
tmux send-keys -t $SESSION_NAME "cd $SCRIPT_DIR" Enter
tmux send-keys -t $SESSION_NAME "export \$(cat .env | grep -v '^#' | xargs) 2>/dev/null" Enter
tmux send-keys -t $SESSION_NAME "export MODEL=openai/gpt-4o-mini" Enter
tmux send-keys -t $SESSION_NAME "echo \"Model set to: \$MODEL\"" Enter
tmux send-keys -t $SESSION_NAME "python3 telegram_bot.py" Enter

# Wait for bot to start
sleep 5

# Check if bot started successfully
if tmux capture-pane -t $SESSION_NAME -p | grep -q "Bot running"; then
    echo "✅ Legacy Legends Press Bot started successfully!"
else
    echo "⚠️  Bot may have failed to start. Check the session:"
    echo "  tmux attach -t $SESSION_NAME"
fi

echo "📱 Session: $SESSION_NAME"
echo "🔄 Running autonomously in background"
echo ""
echo "📋 Management Commands:"
echo "  tmux attach -t $SESSION_NAME       # View bot session"
echo "  tmux kill-session -t $SESSION_NAME # Stop bot"
echo "  tmux ls                            # List all sessions"
echo "  ps aux | grep python               # Check running processes"
echo ""
echo "💬 Telegram Commands:"
echo "  /start                             # Bot info"
echo "  /writebook [Person Name]           # Start new biography"
echo "  /status                            # Check progress"
echo "  /stop                              # Pause writing"
echo ""
echo "📁 Individual sections: $SCRIPT_DIR/books/"
echo "📚 Complete books: $SCRIPT_DIR/output_books/"
echo ""
echo "🔍 To monitor the bot:"
echo "  tmux attach -t $SESSION_NAME"
echo "  Press Ctrl+B then D to detach without stopping"
