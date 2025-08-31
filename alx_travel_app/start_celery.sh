#!/bin/bash

# ALX Travel App - Celery Startup Script
# This script helps you start the Celery worker and Django server

echo "🚀 Starting ALX Travel App with Celery Background Tasks..."
echo "=================================================="

# Check if virtual environment is activated
if [[ "$VIRTUAL_ENV" == "" ]]; then
    echo "⚠️  Warning: Virtual environment not detected!"
    echo "   Please activate your virtual environment first:"
    echo "   source venv/bin/activate"
    echo ""
fi

# Check if RabbitMQ is running
echo "🔍 Checking RabbitMQ status..."
if systemctl is-active --quiet rabbitmq-server 2>/dev/null; then
    echo "✅ RabbitMQ is running"
elif brew services list | grep -q "rabbitmq.*started" 2>/dev/null; then
    echo "✅ RabbitMQ is running (Homebrew)"
else
    echo "❌ RabbitMQ is not running!"
    echo "   Please start RabbitMQ first:"
    echo "   Ubuntu/Debian: sudo systemctl start rabbitmq-server"
    echo "   macOS: brew services start rabbitmq"
    echo "   Windows: Start RabbitMQ service manually"
    echo ""
    read -p "Press Enter to continue anyway..."
fi

# Function to cleanup background processes
cleanup() {
    echo ""
    echo "🛑 Shutting down services..."
    if [[ ! -z "$CELERY_PID" ]]; then
        kill $CELERY_PID 2>/dev/null
        echo "   Celery worker stopped"
    fi
    if [[ ! -z "$DJANGO_PID" ]]; then
        kill $DJANGO_PID 2>/dev/null
        echo "   Django server stopped"
    fi
    echo "✅ All services stopped"
    exit 0
}

# Set up signal handlers
trap cleanup SIGINT SIGTERM

# Start Celery worker in background
echo "🐰 Starting Celery worker..."
cd "$(dirname "$0")"
celery -A core worker --loglevel=info &
CELERY_PID=$!
echo "   Celery worker started with PID: $CELERY_PID"

# Wait a moment for Celery to start
sleep 3

# Start Django server in background
echo "🌐 Starting Django server..."
python manage.py runserver &
DJANGO_PID=$!
echo "   Django server started with PID: $DJANGO_PID"

echo ""
echo "🎉 All services are now running!"
echo "=================================================="
echo "📱 Django Server: http://127.0.0.1:8000/"
echo "🐰 Celery Worker: Running in background (PID: $CELERY_PID)"
echo "📧 Email Backend: Console (check terminal output)"
echo ""
echo "📋 To test the setup:"
echo "   1. Open http://127.0.0.1:8000/admin/ in your browser"
echo "   2. Create a test booking through the API"
echo "   3. Check Celery worker logs for email task execution"
echo ""
echo "🛑 Press Ctrl+C to stop all services"
echo ""

# Wait for user to stop
wait
