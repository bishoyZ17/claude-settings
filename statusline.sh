#!/bin/bash
# Claude Code Status Line
# Displays: hostname | directory | git branch | model | context bar | Comet status | test status | costs

# Read JSON input from stdin
input=$(cat)

# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

# Extract JSON values
get_model_name() { echo "$input" | jq -r '.model.display_name' | sed 's/Claude //' | sed 's/ Sonnet//'; }
get_current_dir() { echo "$input" | jq -r '.workspace.current_dir'; }
get_output_style() { echo "$input" | jq -r '.output_style.name'; }
get_cost() { echo "$input" | jq -r '.cost.total_cost_usd'; }
get_lines_added() { echo "$input" | jq -r '.cost.total_lines_added'; }
get_lines_removed() { echo "$input" | jq -r '.cost.total_lines_removed'; }

# Context window
get_context_size() { echo "$input" | jq -r '.context_window.context_window_size // 200000'; }
get_context_usage() { echo "$input" | jq -r '.context_window.current_usage'; }

# ============================================================================
# STATUS COMPONENTS
# ============================================================================

# Basic info
hostname=$(hostname -s)
timestamp=$(date +%H:%M:%S)
cwd=$(get_current_dir)
cwd_display="${cwd/#$HOME/~}"
model=$(get_model_name)
output_style=$(get_output_style)

# Git status
git_info=""
if git -C "$cwd" rev-parse --git-dir > /dev/null 2>&1; then
    branch=$(git -C "$cwd" --no-optional-locks branch --show-current 2>/dev/null)
    if ! git -C "$cwd" --no-optional-locks diff-index --quiet HEAD 2>/dev/null; then
        git_status="*"
    else
        git_status=""
    fi

    # Color all branches in salmon for visibility
    salmon=$(printf '\033[38;5;210m')
    reset=$(printf '\033[0m')
    git_info=" (${salmon}${branch}${git_status}${reset})"
fi

# Comet browser status (check if debug port is open)
comet_status=""
if lsof -i :9222 > /dev/null 2>&1; then
    green=$(printf '\033[38;5;34m')
    reset=$(printf '\033[0m')
    comet_status=" ${green}🌐${reset}"
fi

# Test status (if helper script exists)
test_status=""
if [ -f ~/.claude/helpers/get-test-status.sh ]; then
    test_result=$(~/.claude/helpers/get-test-status.sh "$cwd" 2>/dev/null)
    if [ -n "$test_result" ]; then
        test_status=" $test_result"
    fi
fi

# Cost tracking
cost=$(get_cost)
cost_display=""
if [ "$cost" != "null" ] && [ "$cost" != "0" ]; then
    lines_added=$(get_lines_added)
    lines_removed=$(get_lines_removed)
    yellow=$(printf '\033[38;5;220m')
    reset=$(printf '\033[0m')

    # Format cost
    cost_str=$(printf "%.4f" "$cost")
    cost_display=" ${yellow}💰\$${cost_str}${reset}"

    # Add line changes if available
    if [ "$lines_added" != "null" ] && [ "$lines_added" != "0" ]; then
        cost_display="${cost_display} ${yellow}(+${lines_added}/-${lines_removed})${reset}"
    fi
fi

# Context window progress bar
context_display=""
context_size=$(get_context_size)
context_usage=$(get_context_usage)

if [ "$context_usage" != "null" ] && [ "$context_size" != "null" ]; then
    # Get current tokens used
    input_tokens=$(echo "$context_usage" | jq -r '.input_tokens // 0')
    cache_create=$(echo "$context_usage" | jq -r '.cache_creation_input_tokens // 0')
    cache_read=$(echo "$context_usage" | jq -r '.cache_read_input_tokens // 0')

    # Calculate total and percentage
    total_tokens=$((input_tokens + cache_create + cache_read))
    if [ "$context_size" -gt 0 ]; then
        percent=$((total_tokens * 100 / context_size))
    else
        percent=0
    fi

    # Build progress bar (10 chars wide)
    bar_width=10
    filled=$((percent * bar_width / 100))
    [ $filled -gt $bar_width ] && filled=$bar_width
    empty=$((bar_width - filled))

    # Color based on usage
    if [ $percent -ge 80 ]; then
        bar_color=$(printf '\033[38;5;196m')  # Red
    elif [ $percent -ge 60 ]; then
        bar_color=$(printf '\033[38;5;208m')  # Orange/Amber
    else
        bar_color=$(printf '\033[38;5;34m')   # Green
    fi
    reset=$(printf '\033[0m')
    dim=$(printf '\033[2m')

    # Build the bar
    bar="${bar_color}"
    for ((i=0; i<filled; i++)); do bar+="█"; done
    bar+="${dim}"
    for ((i=0; i<empty; i++)); do bar+="░"; done
    bar+="${reset}"

    context_display=" [${bar}${reset} ${percent}%]"
fi

# ============================================================================
# BUILD STATUS LINE
# ============================================================================

status="${hostname}@${timestamp} | ${cwd_display}${git_info} | ${model}${context_display}"

# Add output style if not default
if [ "$output_style" != "default" ] && [ "$output_style" != "null" ]; then
    status="${status} | ${output_style}"
fi

# Add optional components
status="${status}${comet_status}${test_status}${cost_display}"

# Output the final status line
printf "%s" "$status"
