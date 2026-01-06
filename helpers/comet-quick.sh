#!/bin/bash
# Quick Comet management helper
# Usage: comet-quick.sh [start|stop|status|restart]

LAUNCH_SCRIPT="$HOME/mcp-comet-bridge/launch-comet-debug.sh"

case "$1" in
    start)
        if lsof -i :9222 > /dev/null 2>&1; then
            echo "✅ Comet is already running with debug port"
        else
            if [ -f "$LAUNCH_SCRIPT" ]; then
                echo "🚀 Launching Comet with debug port..."
                "$LAUNCH_SCRIPT"
            else
                echo "❌ Launch script not found at: $LAUNCH_SCRIPT"
                exit 1
            fi
        fi
        ;;
    stop)
        if lsof -i :9222 > /dev/null 2>&1; then
            echo "🛑 Stopping Comet..."
            pkill -f "Comet.*remote-debugging-port=9222"
            sleep 1
            if lsof -i :9222 > /dev/null 2>&1; then
                echo "⚠️  Comet still running, force killing..."
                pkill -9 -f "Comet.*remote-debugging-port=9222"
            fi
            echo "✅ Comet stopped"
        else
            echo "ℹ️  Comet is not running"
        fi
        ;;
    status)
        if lsof -i :9222 > /dev/null 2>&1; then
            echo "✅ Comet is running with debug port on :9222"
        else
            echo "❌ Comet is not running (or debug port not open)"
        fi
        ;;
    restart)
        $0 stop
        sleep 2
        $0 start
        ;;
    *)
        echo "Usage: comet-quick.sh [start|stop|status|restart]"
        echo ""
        echo "Commands:"
        echo "  start   - Launch Comet with debug port"
        echo "  stop    - Stop Comet"
        echo "  status  - Check if Comet is running"
        echo "  restart - Restart Comet"
        exit 1
        ;;
esac
