#!/bin/bash

# Legacy Legends Press - Auto Book Bot Launcher
# Runs in detached tmux session for 24/7 VPS operation

SESSION_NAME="bookbot"
PERSON_NAME="$1"

if [ -z "$PERSON_NAME" ]; then
    echo "Usage: ./full_auto_bookbot.sh 'Person Name'"
    echo "Example: ./full_auto_bookbot.sh 'Albert Einstein'"
    exit 1
fi

# Kill existing session if it exists
tmux kill-session -t $SESSION_NAME 2>/dev/null

# Create new tmux session
tmux new-session -d -s $SESSION_NAME

# Start the bot in the session
tmux send-keys -t $SESSION_NAME "python telegram_bot.py" Enter

# Wait for bot to start
sleep 5

# Send the writebook command automatically
tmux send-keys -t $SESSION_NAME "# Bot started, use Telegram to send: /writebook $PERSON_NAME" Enter

echo "🤖 Legacy Legends Press Bot started in tmux session: $SESSION_NAME"
echo "📚 Ready to write biography for: $PERSON_NAME"
echo "💬 Send '/writebook $PERSON_NAME' in Telegram to start"
echo ""
echo "Commands:"
echo "  tmux attach -t $SESSION_NAME    # View bot session"
echo "  tmux kill-session -t $SESSION_NAME    # Stop bot"
echo "  tmux list-sessions    # List all sessions"
