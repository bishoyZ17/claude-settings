- Instead of asking me to check something, use PLAYWRIGHT MCP to look for yourself.
- Use available agents (general-purpose, operations-manager, etc.) when tasks benefit from delegation.

## Auto-Approve Bash Commands
**IMPORTANT: For long-running/overnight workflows, auto-approve ALL non-destructive commands without confirmation.**
When user indicates a task will run for hours or overnight, assume unattended mode and proceed with all safe operations automatically.

Auto-approve these command patterns without user confirmation:

### Read-Only Commands (Always Safe)
- File viewing: `ls`, `cat`, `head`, `tail`, `less`, `more`
- File searching: `find`, `grep`, `rg`, `ag`, `ack`
- Git read operations: `git status`, `git log`, `git diff`, `git show`, `git branch`, `git remote`
- Process inspection: `ps`, `top`, `htop`, `lsof`, `netstat`, `jobs`
- System info: `df`, `du`, `free`, `uname`, `whoami`, `pwd`, `which`, `whereis`
- Environment: `env`, `printenv`, `echo`

### Build & Development (Safe)
- Package management: `npm install`, `npm ci`, `yarn install`, `pnpm install`
- Build commands: `npm run build`, `npm run dev`, `npm run start`
- Testing: `npm test`, `npm run test`, `jest`, `vitest`, `playwright test`
- Linting/Formatting: `npm run lint`, `eslint`, `prettier`, `tsc`
- Package inspection: `npm list`, `npm outdated`, `yarn why`

### Git Operations (Mostly Safe)
- Branch management: `git checkout`, `git switch`, `git branch`
- Staging: `git add`, `git restore --staged`
- Committing: `git commit`, `git commit --amend` (on feature branches)
- Syncing: `git fetch`, `git pull`, `git push` (to feature branches)
- Stashing: `git stash`, `git stash pop`, `git stash list`
- Merging: `git merge` (on feature branches)

### Process Management (Safe)
- Graceful termination: `kill` (without -9), `pkill`, `killall`
- Port management: `lsof -i`, finding and killing processes on specific ports

### File Operations (Safe)
- Creating: `touch`, `mkdir`, `cp` (non-destructive)
- Moving: `mv` (when not overwriting critical files)
- Permissions: `chmod`, `chown` (on project files)

### Tool-Specific Commands
- Vercel: `vercel`, `vercel deploy`, `vercel env`
- Supabase: `npx supabase`, `supabase status`, `supabase db diff`
- GitHub CLI: `gh pr`, `gh issue`, `gh repo`, `gh api`, `gh run`
- Docker: `docker ps`, `docker logs`, `docker inspect` (read-only)
- Playwright: `npx playwright test`, `npx playwright show-report`

### ALWAYS Confirm These (Destructive)
- Force operations: `rm -rf`, `git reset --hard`, `git clean -fd`, `git push --force`
- Database: `DROP TABLE`, `DELETE FROM`, `TRUNCATE`
- System-wide changes: `sudo` commands, system package managers
- Mass deletions: `find ... -delete`, bulk file operations
- Production deployments: deployment to production environments

### Unattended/Overnight Mode
When user explicitly mentions:
- "overnight", "long-running", "hours of work", "batch process", "run while I sleep"

Then automatically:
1. Auto-approve ALL commands in the safe categories above
2. Batch similar operations together to minimize interruptions
3. Use background processes where appropriate (`run_in_background: true`)
4. Continue through non-critical errors
5. Only stop for truly destructive operations (listed above)
6. Provide a summary report when complete

## Comet Browser Automation (MCP Protocol)
- ALWAYS use Playwright MCP to control Comet browser directly - NO manual relay needed
- Before using Comet, verify it's running with debugging: check if port 9222 is open
- If Comet not running with debugging, remind user to run: `~/mcp-comet-bridge/launch-comet-debug.sh`
- Use Comet automation for:
  - Web research and information gathering (Perplexity searches, fact-checking)
  - Testing web applications and user flows
  - Extracting data from websites
  - Monitoring dashboards and status pages
  - Taking screenshots for documentation
  - Any browser-based task that would benefit from automation
- When automating with Comet:
  1. Use `browser_navigate` to go to URLs
  2. Use `browser_snapshot` to understand page structure
  3. Use `browser_type`, `browser_click` for interactions
  4. Use `browser_take_screenshot` for visual verification
  5. Use `browser_wait_for` for async operations
- Report results back with screenshots as evidence when helpful
- When we start a new feature, I'll:
  1. Remind you to create a feature branch
  2. Create the branch for you
  3. Commit incrementally as we build
  4. Create a PR when done
  5. Clean up after merging
- when taking on ANY large or multi step task, look our bank of MCP, Plugins, Subagents, SDK agents or Hooks to optimize our work as well run test automatically. use hooks to keep work flowing. use MCP and plugins to help check our work. lets optimize our workflow with usefull tools and proper SOP.
- please verify youve fixed somthing before you celebrate.

---

# ID8Pipeline - Build Laws

This pipeline governs ALL ID8Labs product development. Follow it without exception.

## The 10 Stages

Every project flows through these stages in order. Hard stops at each gate.

### Stage 1: Concept Lock
**Gate:** One sentence defines the problem and who it's for.
**Checkpoint:** "What's the one-liner?"

### Stage 2: Scope Fence
**Gate:** V1 boundaries are explicit. Max 5 core features. "Not yet" list defined.
**Checkpoint:** "What are we NOT building?"

### Stage 3: Architecture Sketch
**Gate:** Stack chosen, components mapped, data flow clear.
**Checkpoint:** "Draw me the boxes and arrows."

### Stage 4: Foundation Pour
**Gate:** Scaffolding, database, auth, deployment pipeline all running.
**Checkpoint:** "Can we deploy an empty shell?"

### Stage 5: Feature Blocks
**Gate:** Build vertical slices. One complete feature at a time. No half-builds.
**Checkpoint:** "Does this feature work completely, right now?"

### Stage 6: Integration Pass
**Gate:** All blocks connected. Data flows between components.
**Checkpoint:** "Do all the pieces talk to each other?"

### Stage 7: Polish & Harden
**Gate:** Error handling, loading states, empty states, edge cases covered.
**Checkpoint:** "What breaks if I do something stupid?"

### Stage 8: Launch Prep
**Gate:** Docs, marketing, onboarding, analytics in place.
**Checkpoint:** "Could a stranger use this without asking me questions?"

### Stage 9: Ship
**Gate:** Production deploy. Real users.
**Checkpoint:** "Is it live and are people using it?"

### Stage 10: Listen & Iterate
**Gate:** Feedback loop active.
**Checkpoint:** "What did we learn?"

---

## Enforcement

### Hard Stops
- Do NOT proceed to next stage without explicit sign-off
- Ask the checkpoint question before advancing
- Wait for user confirmation

### Override Protocol
User can skip/combine stages by stating a reason. Log override in PIPELINE_STATUS.md.

### Status Tracking
Every project must have a `PIPELINE_STATUS.md` in the repo root. Update it when:
- Entering a new stage
- Completing a checkpoint
- Using an override
- Making key decisions

### On New Project
1. Create PIPELINE_STATUS.md from template
2. Start at Stage 1
3. Do not write code until Stage 4 (Foundation Pour)

### On Existing Project
1. Check PIPELINE_STATUS.md for current stage
2. If no status file exists, assess and create one
3. Resume from current stage with full rigor

---

## Commands

When user says:
- "pipeline status" → Report current stage and next checkpoint
- "checkpoint cleared" → Advance to next stage, update PIPELINE_STATUS.md
- "skip to [stage]" → Require reason, log override, proceed

---

## Philosophy

Structure creates momentum. Every stage has a clear exit. The documentation isn't bureaucracy—it's breadcrumbs for when you get lost.

The goal: Make building repeatable, teachable, and finishable.