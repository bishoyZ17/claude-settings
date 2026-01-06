#!/bin/bash
# =============================================================================
# PEV VERIFICATION HOOK
# Agentic Architecture Pattern #6: Plan → Execute → Verify
#
# Verifies outcomes before commits and deployments.
# Catches errors that would otherwise propagate to production.
# =============================================================================

HOOK_DIR="$(dirname "$0")"
LOG_FILE="$HOME/.claude/debug/pev-verification.log"
VERIFICATION_REPORT="$HOME/.claude/session-env/pev-report.json"

mkdir -p "$(dirname "$LOG_FILE")"
mkdir -p "$(dirname "$VERIFICATION_REPORT")"

log() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] $1" >> "$LOG_FILE"
}

# Detect what kind of operation is happening
OPERATION="${CLAUDE_OPERATION:-unknown}"
CONTEXT="${CLAUDE_CONTEXT:-}"

log "PEV verification triggered for operation: $OPERATION"

# Initialize verification results
VERIFICATION_PASSED=true
ISSUES=()
WARNINGS=()

# =============================================================================
# VERIFICATION CHECKS
# =============================================================================

# Check 1: TypeScript/JavaScript type errors
check_types() {
    if [[ -f "package.json" ]] && grep -q "typescript" package.json 2>/dev/null; then
        log "Running TypeScript check..."
        if command -v npx &>/dev/null; then
            TSC_OUTPUT=$(npx tsc --noEmit 2>&1 || true)
            if echo "$TSC_OUTPUT" | grep -q "error TS"; then
                ERROR_COUNT=$(echo "$TSC_OUTPUT" | grep -c "error TS" || echo "0")
                ISSUES+=("TypeScript: $ERROR_COUNT type errors detected")
                VERIFICATION_PASSED=false
                log "TypeScript check FAILED: $ERROR_COUNT errors"
            else
                log "TypeScript check PASSED"
            fi
        fi
    fi
}

# Check 2: Lint errors
check_lint() {
    if [[ -f "package.json" ]] && grep -q '"lint"' package.json 2>/dev/null; then
        log "Running lint check..."
        LINT_OUTPUT=$(npm run lint 2>&1 || true)
        if echo "$LINT_OUTPUT" | grep -qE "(error|Error:)"; then
            ERROR_COUNT=$(echo "$LINT_OUTPUT" | grep -cE "(error|Error:)" || echo "0")
            WARNINGS+=("Lint: $ERROR_COUNT lint issues detected")
            log "Lint check found issues: $ERROR_COUNT"
        else
            log "Lint check PASSED"
        fi
    fi
}

# Check 3: Test failures
check_tests() {
    if [[ -f "package.json" ]] && grep -q '"test"' package.json 2>/dev/null; then
        log "Running quick test check..."
        # Run tests with short timeout to catch obvious failures
        TEST_OUTPUT=$(timeout 60 npm test 2>&1 || true)
        if echo "$TEST_OUTPUT" | grep -qE "(FAIL|failed|Error:)"; then
            FAIL_COUNT=$(echo "$TEST_OUTPUT" | grep -c "FAIL" || echo "?")
            ISSUES+=("Tests: $FAIL_COUNT test suites failing")
            VERIFICATION_PASSED=false
            log "Test check FAILED"
        else
            log "Test check PASSED"
        fi
    fi
}

# Check 4: Git status sanity
check_git_status() {
    if git rev-parse --git-dir &>/dev/null; then
        log "Checking git status..."

        # Check for merge conflicts
        if git diff --name-only --diff-filter=U | grep -q .; then
            ISSUES+=("Git: Unresolved merge conflicts detected")
            VERIFICATION_PASSED=false
            log "Git check FAILED: merge conflicts"
        fi

        # Check for large uncommitted changes
        CHANGED_FILES=$(git diff --name-only | wc -l | tr -d ' ')
        if [[ "$CHANGED_FILES" -gt 20 ]]; then
            WARNINGS+=("Git: $CHANGED_FILES files changed - consider smaller commits")
            log "Git check WARNING: many changed files"
        fi

        log "Git check completed"
    fi
}

# Check 5: Security scan (basic)
check_security() {
    log "Running basic security scan..."

    # Check for exposed secrets
    if git rev-parse --git-dir &>/dev/null; then
        SECRET_PATTERNS='(API_KEY|SECRET|PASSWORD|TOKEN|PRIVATE_KEY).*=.*["\047][^"\047]{8,}'
        EXPOSED=$(git diff --cached 2>/dev/null | grep -E "$SECRET_PATTERNS" || true)
        if [[ -n "$EXPOSED" ]]; then
            ISSUES+=("Security: Potential secrets detected in staged changes")
            VERIFICATION_PASSED=false
            log "Security check FAILED: potential secrets"
        else
            log "Security check PASSED"
        fi
    fi
}

# =============================================================================
# RUN VERIFICATIONS BASED ON OPERATION TYPE
# =============================================================================

case "$OPERATION" in
    "pre-commit"|"commit")
        check_types
        check_lint
        check_git_status
        check_security
        ;;
    "pre-deploy"|"deploy")
        check_types
        check_lint
        check_tests
        check_security
        ;;
    "pre-pr"|"pr")
        check_types
        check_lint
        check_tests
        check_git_status
        check_security
        ;;
    *)
        # Default: run basic checks
        check_types
        check_git_status
        ;;
esac

# =============================================================================
# GENERATE REPORT
# =============================================================================

ISSUE_JSON=$(printf '%s\n' "${ISSUES[@]}" | jq -R . | jq -s .)
WARNING_JSON=$(printf '%s\n' "${WARNINGS[@]}" | jq -R . | jq -s .)

cat > "$VERIFICATION_REPORT" << EOF
{
    "timestamp": "$(date -u +%Y-%m-%dT%H:%M:%SZ)",
    "operation": "$OPERATION",
    "verification_passed": $VERIFICATION_PASSED,
    "issues": $ISSUE_JSON,
    "warnings": $WARNING_JSON
}
EOF

# =============================================================================
# OUTPUT TO CLAUDE
# =============================================================================

if [[ "$VERIFICATION_PASSED" == "false" ]]; then
    echo "PEV_VERIFICATION_FAILED: Verification detected critical issues:"
    for issue in "${ISSUES[@]}"; do
        echo "  - $issue"
    done
    echo "RECOMMENDATION: Address these issues before proceeding."
    exit 1
elif [[ ${#WARNINGS[@]} -gt 0 ]]; then
    echo "PEV_VERIFICATION_WARNING: Verification passed with warnings:"
    for warning in "${WARNINGS[@]}"; do
        echo "  - $warning"
    done
    echo "RECOMMENDATION: Consider addressing these warnings."
    exit 0
else
    echo "PEV_VERIFICATION_PASSED: All checks passed."
    exit 0
fi
