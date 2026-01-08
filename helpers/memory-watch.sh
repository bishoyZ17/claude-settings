#!/bin/bash
# Memory Watch - warns at 100GB virtual, YOU decide to kill
# Run: memory-watch (starts monitoring)
# Stop: Ctrl+C

WARN_THRESHOLD_GB=100
CHECK_INTERVAL=60  # seconds

echo "🔍 Memory Watch started (warning at ${WARN_THRESHOLD_GB}GB virtual)"
echo "   Press Ctrl+C to stop"
echo ""

while true; do
    # Find processes with virtual memory over threshold
    LEAKS=$(ps aux | awk -v thresh="$WARN_THRESHOLD_GB" '
        NR>1 {
            virt_gb = $5/1024/1024
            if (virt_gb > thresh) {
                printf "%s|%s|%.1f\n", $2, $11, virt_gb
            }
        }
    ')

    if [ -n "$LEAKS" ]; then
        # Sound alert
        afplay /System/Library/Sounds/Basso.aiff 2>/dev/null &

        echo ""
        echo "⚠️  ==================== MEMORY LEAK DETECTED ===================="
        echo "   $(date '+%H:%M:%S')"
        echo ""

        echo "$LEAKS" | while IFS='|' read pid cmd virt; do
            echo "   🔴 PID $pid: $cmd"
            echo "      Virtual: ${virt}GB"
            echo ""
            echo "   To kill:  kill -9 $pid"
        done

        echo "================================================================="
        echo ""

        # macOS notification
        osascript -e "display notification \"Process using ${virt}GB+ virtual memory\" with title \"⚠️ Memory Leak Warning\" sound name \"Basso\"" 2>/dev/null
    fi

    sleep $CHECK_INTERVAL
done
