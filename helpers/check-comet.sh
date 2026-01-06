#!/bin/bash
# Check if Comet browser is running with debug port open
# Returns: "running" or "stopped"

if lsof -i :9222 > /dev/null 2>&1; then
    echo "running"
else
    echo "stopped"
fi
