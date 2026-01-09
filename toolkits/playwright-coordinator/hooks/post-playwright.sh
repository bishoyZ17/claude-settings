#!/bin/bash
# Post-Playwright Hook
# Sends heartbeat after Playwright tool calls to keep reservation alive

set -e

# Get session ID
AGENT_ID="${CLAUDE_SESSION_ID:-session-$$}"

# Read tool input from stdin
INPUT=$(cat)

# Extract tool name
TOOL_NAME=$(echo "$INPUT" | jq -r '.tool_name // empty')

# Check if this is a Playwright tool
if [[ "$TOOL_NAME" == mcp__playwright-server__* ]]; then
  # Send heartbeat
  COORDINATOR_DIR="$HOME/.claude/playwright-coordinator"
  cd "$COORDINATOR_DIR" && npx ts-node cli.ts heartbeat "$AGENT_ID" >/dev/null 2>&1 || true
  echo "[Playwright Coordinator] Heartbeat sent for: $AGENT_ID" >&2
fi

exit 0
