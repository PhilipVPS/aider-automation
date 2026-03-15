#!/bin/bash

# Legacy Legends Press - Auto Book Bot Launcher
# Runs in detached tmux session for 24/7 VPS operation

SESSION_NAME="bookbot"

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
sleep 2

# Verify no Python bots are running
RUNNING_BOTS=$(ps aux | grep -v grep | grep telegram_bot.py | wc -l)
if [ $RUNNING_BOTS -gt 0 ]; then
    echo "⚠️  Warning: Found $RUNNING_BOTS running telegram bots"
    ps aux | grep -v grep | grep telegram_bot.py
    echo "Force killing..."
    pkill -9 -f telegram_bot.py
    sleep 2
fi

# Check for existing tmux sessions
EXISTING_SESSIONS=$(tmux ls 2>/dev/null | wc -l)
if [ $EXISTING_SESSIONS -gt 0 ]; then
    echo "📋 Existing tmux sessions:"
    tmux ls
fi

# Create new tmux session
echo "🚀 Starting new tmux session: $SESSION_NAME"
tmux new-session -d -s $SESSION_NAME

# Load environment variables and start the bot
tmux send-keys -t $SESSION_NAME "cd ~/ai-book-empire" Enter
tmux send-keys -t $SESSION_NAME "export \$(cat .env | grep -v '^#' | xargs) 2>/dev/null" Enter
tmux send-keys -t $SESSION_NAME "python telegram_bot.py" Enter

# Wait for bot to start
sleep 3

echo "✅ Legacy Legends Press Bot started successfully!"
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
echo "  /nextchapter                       # Continue writing"
echo "  /stop                              # Pause writing"
echo ""
echo "📁 Books will be saved to: ~/ai-book-empire/books/"
