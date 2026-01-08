#!/bin/bash
# MCP Memory Monitor - warns when MCP servers use too much memory
# Threshold: 500MB combined

MCP_MEMORY=$(ps aux | grep -E "mcp-server|npm exec.*mcp" | grep -v grep | awk '{sum+=$6} END {print sum+0}')
MCP_COUNT=$(ps aux | grep -E "mcp-server" | grep -v grep | wc -l | tr -d ' ')
THRESHOLD_KB=512000  # 500MB in KB

if [ "$MCP_MEMORY" -gt "$THRESHOLD_KB" ]; then
    MCP_MB=$((MCP_MEMORY / 1024))
    echo "⚠️  MCP MEMORY WARNING: ${MCP_MB}MB used by ${MCP_COUNT} servers (threshold: 500MB)"
    echo "   Run: pkill -f mcp-server"
    exit 2
fi

# Return count for statusline
echo "${MCP_COUNT:-0}"
