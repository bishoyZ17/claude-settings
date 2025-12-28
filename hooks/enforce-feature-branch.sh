#!/bin/bash
# Feature Branch Enforcement Hook
# Blocks code modifications on main/master/develop branches
# Forces proper Git Flow workflow

# Get current branch
if ! git rev-parse --git-dir > /dev/null 2>&1; then
  # Not a git repo, allow operation
  exit 0
fi

CURRENT_BRANCH=$(git branch --show-current 2>/dev/null)

# Protected branches (main, master, develop)
PROTECTED_BRANCHES=("main" "master" "develop")

# Check if current branch is protected
for protected in "${PROTECTED_BRANCHES[@]}"; do
  if [[ "$CURRENT_BRANCH" == "$protected" ]]; then
    echo ""
    echo "🛑 ═══════════════════════════════════════════════════════════════"
    echo "   BLOCKED: Cannot modify code on '$CURRENT_BRANCH' branch"
    echo "═══════════════════════════════════════════════════════════════════"
    echo ""
    echo "📋 You must create a feature branch first:"
    echo ""
    echo "   Quick options:"
    echo "   ─────────────────────────────────────────────────────────────"
    echo "   • /feature <name>     - Use Git Flow skill to create branch"
    echo "   • git checkout -b feature/<your-feature-name>"
    echo ""
    echo "📜 Git Flow Protocol:"
    echo "   ─────────────────────────────────────────────────────────────"
    echo "   1. Create feature branch from develop (or main)"
    echo "   2. Make changes on feature branch"
    echo "   3. Commit incrementally"
    echo "   4. Create PR when done"
    echo "   5. Merge via PR (never direct push to protected)"
    echo ""
    echo "💡 Tip: Ask Claude to create a feature branch for you!"
    echo "═══════════════════════════════════════════════════════════════════"
    echo ""
    exit 2  # Exit code 2 = blocked by hook
  fi
done

# If on a valid feature/hotfix/release branch, allow
if [[ "$CURRENT_BRANCH" =~ ^(feature|hotfix|release|fix|bugfix)/ ]]; then
  echo "✅ Working on branch: $CURRENT_BRANCH"
  exit 0
fi

# For other branches, warn but allow
echo "⚠️ Working on non-standard branch: $CURRENT_BRANCH"
echo "   Consider using feature/ prefix for better organization"
exit 0
