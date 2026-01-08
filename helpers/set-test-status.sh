#!/bin/bash
# Set test status for a project
# Usage: set-test-status.sh pass|fail[:count] [project-dir]
# Example: set-test-status.sh fail:3
#          set-test-status.sh pass

STATUS="$1"
PROJECT_DIR="${2:-$(pwd)}"
STATUS_FILE="$PROJECT_DIR/.test-status"

if [ -z "$STATUS" ]; then
    echo "Usage: set-test-status.sh pass|fail[:count] [project-dir]"
    exit 1
fi

# Write status to file
echo "$STATUS" > "$STATUS_FILE"
