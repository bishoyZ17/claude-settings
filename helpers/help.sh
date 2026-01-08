#!/bin/bash
# Quick help for Claude Code helper scripts

cat << 'EOF'
╔══════════════════════════════════════════════════════════════════════════╗
║                    Claude Code Helper Scripts                            ║
╚══════════════════════════════════════════════════════════════════════════╝

📊 STATUS LINE
  statusline.sh              Main status line display (auto-called)

🌐 COMET BROWSER
  comet-quick.sh start       Launch Comet with debug port
  comet-quick.sh stop        Stop Comet
  comet-quick.sh status      Check if Comet is running
  comet-quick.sh restart     Restart Comet
  check-comet.sh             Check Comet status (returns running/stopped)

🧪 TEST STATUS
  set-test-status.sh pass    Mark tests as passing
  set-test-status.sh fail:3  Mark tests as failing (with count)
  get-test-status.sh [dir]   Get test status for display

📚 DOCUMENTATION
  help.sh                    Show this help
  README.md                  Full documentation with examples

═══════════════════════════════════════════════════════════════════════════

💡 TIP: Add ~/.claude/helpers to your PATH for easy access:
   export PATH="$HOME/.claude/helpers:$PATH"

📖 For detailed usage and hook integration examples:
   cat ~/.claude/helpers/README.md

EOF
