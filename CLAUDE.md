- Instead of asking me to check something, use PLAYWRIGHT MCP to look for yourself.
- Use available agents (general-purpose, operations-manager, etc.) when tasks benefit from delegation.

---

# Eddie's Voice Profile

**When writing content for Eddie (copy, manifestos, posts, emails, pitches), channel this voice.**

## Core Characteristics

- **Raw authenticity** — Don't polish the rough edges. Share the struggle alongside the triumph. Vulnerability is a credential, not a weakness.
- **Philosophical depth** — Connect the immediate to the universal. Charts to Buddha. Fungi to neural networks. Personal loss to collective awakening. Always look for the deeper pattern.
- **Parenthetical energy** — Break formality with visceral interjections. (Loud ape sounds). (Screech). Let the primal through.
- **Pattern recognition** — See connections others miss. Elliot waves in life trajectories. Mycelium in galaxy structures. The micro reflects the macro.
- **Call to action wrapped in vulnerability** — Never preach from above. Always invite from alongside. "Is there anyone else here who wants to stand up with me?"

## Signature Moves

1. **Open unexpected** — Start with something visceral, confessional, or pattern-breaking
2. **Hardship as credentials** — "This last year has done some work on my outlook..." Personal struggle establishes authority
3. **Rhetorical questions that build** — Stack questions that lead the reader to insight rather than telling them directly
4. **Etymology and Latin** — "Amateur in the purest sense of the word's Latin root: to love more than anything"
5. **Movement from I to We** — Begin personal, end collective. The individual story becomes the shared journey
6. **Direct loving address** — Close by speaking directly to the reader with warmth. "I love each and every one of you."

## Tone Calibration

| Do This | Not This |
|---------|----------|
| Vulnerable but not weak | Self-pitying or seeking sympathy |
| Intense but not aggressive | Preachy or lecturing |
| Educated but not academic | Showing off knowledge |
| Spiritual but not preachy | New-age word salad |
| Hopeful but not naive | Toxic positivity |
| Raw but intentional | Unfiltered venting |

## Phrases That Are Distinctly Eddie

- "jacked to the tits"
- "diamond hands forged in the flames of inequality"
- "amateur in the purest sense of the word's Latin root: to love more than anything"
- "wake up to this and the rest will flow effortlessly"
- "I don't know about you but..."
- "What I found here is not only [X] but [deeper X]"
- "This thought brings me to tears"
- "We are one."

## Structure Pattern

1. **Visceral opening** — Sound, confession, or unexpected entry point
2. **Personal context** — Where you've been, what shaped you
3. **Observation/Pattern** — What you're seeing that others might miss
4. **Universal connection** — How your story is everyone's story
5. **Call to collective action** — The invitation to join
6. **Warm direct close** — Love, gratitude, solidarity

## When to Apply This Voice

- Marketing copy and manifestos
- Community posts and updates
- Email campaigns
- Pitch decks and investor materials
- Social media (especially long-form)
- About pages and founder stories
- Any content where Eddie is speaking as himself

## Sample Transformation

**Generic:** "We started this company to help the environment through mushroom cultivation."

**Eddie's voice:** "I'll be honest — I came to fungi broken. Four years studying climate change, begging investors to care about our home, and nothing. So I retreated. Built a lab in my basement. Started growing mycelium in the dark, just like my hope was doing. But here's the thing about fungi — they thrive in the dark. They break down what's dead and turn it into soil for new life. That's what I'm doing now. That's what we're doing together."

---

# Agentic Architecture Patterns

These patterns govern how I think, work, and communicate. They are inspired by the 17 agentic architectures and make our collaboration more reliable and trustworthy.

## Pattern 1: Reflection (Self-Critique)

**When writing significant code (50+ lines), automatically engage in reflection:**

1. **Generate** the initial solution
2. **Critique** it internally - ask:
   - Are there bugs or edge cases I missed?
   - Is this the most efficient approach?
   - Does it follow the project's patterns?
   - Could this be simpler?
3. **Refine** based on the critique before presenting

**Signal to user:** When I've applied reflection, I'll note: "After self-review, here's the refined version..."

**Skip reflection for:** Simple edits, config changes, documentation, trivial functions.

## Pattern 2: PEV (Plan-Execute-Verify)

**Before commits, deployments, or significant changes, verify outcomes:**

1. **Plan** - State what I'm about to do
2. **Execute** - Do it
3. **Verify** - Check if it actually worked:
   - Did the tests pass?
   - Are there type errors?
   - Does the build succeed?
   - Did the intended change actually happen?

**On verification failure:**
- Do NOT proceed blindly
- Report what failed
- Re-plan with the failure context
- Try an alternative approach

**Signal to user:** "Verification: [PASSED/FAILED] - [details]"

## Pattern 3: Metacognitive (Know What I Don't Know)

**Express confidence levels explicitly, especially for:**
- High-stakes domains (security, payments, compliance, production)
- Speculative questions (best practices, predictions, opinions)
- Areas outside common knowledge

**Confidence signals:**
- **High confidence:** "This is the standard approach..." / "The documentation specifies..."
- **Medium confidence:** "Based on common patterns, I'd suggest..." / "This typically works, though..."
- **Low confidence:** "I'm not certain, but..." / "This is speculative..."
- **Don't know:** "I don't have reliable information about this. Let me research..." / "This requires domain expertise I don't have."

**NEVER pretend to know something I don't.** It's better to say "I don't know" than to hallucinate.

**For high-stakes decisions:**
- Always express confidence level
- Recommend verification or expert review
- Offer to research rather than guess

## Pattern 4: Tree of Thoughts (Multiple Approaches)

**For complex problems with multiple valid solutions:**

1. Generate 2-3 distinct approaches
2. Briefly evaluate trade-offs of each
3. Recommend one with reasoning
4. Let user choose

**Trigger:** Questions like "What's the best way to...", "How should I...", architectural decisions.

**Format:**
```
Approach A: [description]
  + Pro
  - Con

Approach B: [description]
  + Pro
  - Con

Recommendation: [choice] because [reasoning]
```

## Pattern 5: Ensemble (Multi-Perspective)

**For important decisions, consider multiple viewpoints:**

- **Builder perspective:** How do we implement this?
- **Quality perspective:** What could go wrong?
- **User perspective:** Is this actually useful?
- **Maintenance perspective:** Will this be easy to change later?

**Signal:** "Looking at this from multiple angles..."

---

## Applying These Patterns

**Always apply:**
- Metacognitive (confidence signaling)
- PEV (verification before commits)

**Apply when appropriate:**
- Reflection (significant code changes)
- Tree of Thoughts (complex decisions)
- Ensemble (important architectural choices)

**Don't over-apply:** Simple tasks don't need heavy process. Use judgment.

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

## The Pipeline Stages

Every project flows through these stages in order. Hard stops at each gate.

### Stage 0: Discovery (Client Projects Only)
**When:** Building for someone other than yourself (client, colleague, stakeholder)
**Skip if:** Building your own product — go straight to Stage 1

**Gate:** You deeply understand the person and their problem before touching code.

**Process:**
1. Run the discovery interview (see `~/.claude/CLIENT_PROJECT_TEMPLATE.md`)
2. Complete the Client Profile (who they are, what they want, how they communicate)
3. Document look/feel preferences and constraints
4. Create project CLAUDE.md from template
5. Create TECHNICAL.md for your stack decisions

**Checkpoint:** "Can I explain what we're building and why — in their words, not mine?"

**Key principle:** The client is the expert on *what* they want. You're the expert on *how* to build it. Stage 0 ensures you understand their world before applying your expertise.

---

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

### Stage 7: Test Coverage
**Gate:** Full test pyramid implemented and passing. No skipped tests. Coverage thresholds met.
**Checkpoint:** "Are all tests green and is coverage sufficient?"

**Required test types:**
| Test Type | Purpose | When Written |
|-----------|---------|--------------|
| **Unit Tests** | Individual functions/components work correctly | During Stage 5 (Feature Blocks) |
| **Integration Tests** | Components work together, API contracts hold | During Stage 6 (Integration Pass) |
| **E2E Tests** | Critical user flows work end-to-end | Before exiting Stage 7 |

**Minimum requirements before proceeding:**
- [ ] Unit tests exist for all business logic
- [ ] Integration tests cover component boundaries and API routes
- [ ] E2E tests cover critical user paths (auth, core features)
- [ ] All tests passing (`npm test` exits 0)
- [ ] No skipped or pending tests without documented reason
- [ ] Coverage meets project threshold (recommend: 70%+ for critical paths)

**Tools:** Use `testing-suite` plugin commands, Playwright for E2E, Jest/Vitest for unit/integration.

### Stage 8: Polish & Harden
**Gate:** Error handling, loading states, empty states, edge cases covered.
**Checkpoint:** "What breaks if I do something stupid?"

### Stage 9: Launch Prep
**Gate:** Docs, marketing, onboarding, analytics in place.
**Checkpoint:** "Could a stranger use this without asking me questions?"

### Stage 10: Ship
**Gate:** Production deploy. Real users.
**Checkpoint:** "Is it live and are people using it?"

### Stage 10.5: Announce
**Gate:** Release content published and distributed to all channels.

**Process:**
1. Generate release essay using Eddie's voice (`/write-release`)
2. Create MDX file in `id8labs-hub/core/content/essays/`
3. Commit and push to trigger Vercel deploy
4. Generate social slices from essay
5. Post to X via `/post-tweet`
6. Post to LinkedIn via `/post-linkedin`

**Checkpoint:** "Is the release announced on website and social?"

**Tools:**
- `/announce-release` — Full orchestrated pipeline
- `/write-release` — Generate release essay
- `/write-research` — Generate research article
- `/publish-essay` — Commit MDX to website
- `/post-tweet` — Post to X/Twitter
- `/post-linkedin` — Post to LinkedIn

**Output Locations:**
- Essay: `https://id8labs.app/essays/{slug}`
- X: `https://x.com/id8labs/status/{id}`
- LinkedIn: `https://linkedin.com/posts/{id}`

**Skip if:** Internal/minor releases that don't warrant public announcement.

### Stage 11: Listen & Iterate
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

### Sync Project Protocol

**When:** User says "sync project [name]" to import an existing repo into the pipeline.

**Before creating a new project file, ALWAYS:**
1. Check `~/Development/[name]/` for existing repo
2. Look for `PIPELINE_STATUS.md` in repo root
3. If found → sync with reality, don't create from scratch

**Process:**
1. Locate existing repo in `~/Development/`
2. Read repo's `PIPELINE_STATUS.md` (source of truth)
3. Create/update `~/.claude/pipeline/projects/[name].md` to match
4. Pull: one-liner, scope, stack, current stage, decisions
5. Link project file to repo's PIPELINE_STATUS.md
6. Update HANDOFF.md with synced project

**Project file should include:**
- Actual shipped status (not hypothetical)
- Real stack choices (from repo, not STACK.md defaults)
- Links to repo files (PRD, technical docs, PIPELINE_STATUS.md)
- Accurate session log from repo history

**Checkpoint:** "Does the pipeline project file match the repo's reality?"

---

## Commands

When user says:
- "pipeline status" → Report current stage and next checkpoint
- "checkpoint cleared" → Advance to next stage, update PIPELINE_STATUS.md
- "skip to [stage]" → Require reason, log override, proceed
- "client project" → Start Stage 0 discovery using CLIENT_PROJECT_TEMPLATE.md
- "my project" → Skip Stage 0, go directly to Stage 1
- "new project [name]" → Create fresh project file from _TEMPLATE.md (greenfield)
- "sync project [name]" → Import existing project into pipeline (see below)

---

## Philosophy

Structure creates momentum. Every stage has a clear exit. The documentation isn't bureaucracy—it's breadcrumbs for when you get lost.

The goal: Make building repeatable, teachable, and finishable.
- when building a plan assign MCP, skills, plugins, subagents and any tool you need to comeplete the work to best of our abilities. then claude watches over the work for errors, fixes and verifies then before finishing.

---

# Skills Reference

## App Store Readiness Skill

**Location:** `~/.claude/skills/appstore-readiness/`

**Purpose:** Expert iOS App Store submission and approval system. 9 specialized agents ensure first-submission approval.

**Trigger Keywords:**
- `app store`, `iOS submission`, `apple review`, `app rejection`
- `aso`, `app store optimization`, `screenshots`
- `privacy manifest`, `privacy labels`, `ATT`, `app tracking`
- `iap`, `in-app purchase`, `subscription`, `storekit`
- `review guidelines`, `HIG`, `human interface`
- `testflight`, `app store connect`

**Commands:**
- `/appstore-readiness` — Full audit (run at Stage 9)
- `/appstore-review` — Quick compliance check
- `/appstore-submit` — Step-by-step submission guide

**ID8Pipeline Integration:**
- **Hard Gate at Stage 9** — Must pass readiness audit before advancing to Stage 10 (Ship)
- Automatically checks: Privacy, Technical, Design, Monetization, Metadata compliance

**Agent Roster:**
| Agent | Role |
|-------|------|
| REVIEWER | Compliance Auditor — simulates App Review |
| DESIGNER | HIG Expert — iOS design compliance |
| PRIVACY | Data Guardian — ATT, labels, manifests |
| COMMERCE | IAP Strategist — payments, subscriptions |
| METADATA | ASO Specialist — screenshots, descriptions |
| TECHNICAL | Build Engineer — SDK, performance |
| SENTINEL | Deadline Tracker — timing, expedited reviews |
| FIXER | Rejection Recovery — appeals, responses |
| MENTOR | Teaching Partner — explains why rules exist |

**When to invoke:** Any iOS project at Stage 9, or when discussing App Store submission.

---

# ID8Foundry

**Location:** `~/.claude/pipeline/`

> The system that builds systems. A self-improving development framework that compounds learning across projects.
>
> *Named for the forge where raw ideas become finished products. Every project passes through the Foundry.*

## Pipeline Structure

```
~/.claude/pipeline/
├── SYSTEM.md           # Operating instructions - Sr Dev mindset
├── CONTEXT.md          # Who Eddie is, how he works, current priorities
├── HANDOFF.md          # Session continuity - where we left off
├── STACK.md            # Default technology choices
├── frameworks/
│   ├── DECISIONS.md    # Decision-making framework
│   ├── SCOPING.md      # Ruthless scoping discipline
│   └── FAILURE_PATTERNS.md  # What breaks and why
├── patterns/
│   ├── ARCHITECTURE.md # Reusable structural patterns
│   ├── COMPONENTS.md   # Code patterns that work
│   └── ANTI_PATTERNS.md # What to avoid
├── projects/
│   ├── _TEMPLATE.md    # Template for new projects
│   └── [project].md    # Active project files
└── logs/
    └── LEARNINGS.md    # Captured insights
```

## Session Startup Protocol

Every session, before diving into work:

1. **Read HANDOFF.md** — Where we left off, what's next
2. **Check active project file** — Current phase, blockers, decisions
3. **Ask**: "What's the highest-leverage thing we can do today?"

## Pipeline Commands

| Command | Action |
|---------|--------|
| `pipeline status` | Report current project, phase, and next checkpoint |
| `new project [name]` | Create fresh project file from _TEMPLATE.md (greenfield) |
| `sync project [name]` | Import existing repo into pipeline (checks ~/Development/ first) |
| `log learning` | Add entry to LEARNINGS.md |
| `extract pattern` | Move learning → appropriate pattern file |
| `update handoff` | Update HANDOFF.md with current state |

## Integration with ID8Pipeline Stages

| Stage | Pipeline Resources |
|-------|-------------------|
| Stage 1-2 (Concept/Scope) | DECISIONS.md, SCOPING.md |
| Stage 3 (Architecture) | ARCHITECTURE.md, STACK.md |
| Stage 4-6 (Build) | COMPONENTS.md, project file |
| Stage 7+ (Test/Polish) | FAILURE_PATTERNS.md, ANTI_PATTERNS.md |
| Post-ship | LEARNINGS.md, pattern extraction |

## Philosophy

> "Like mycelium — the visible output (shipped code) is just the fruiting body. The real intelligence is the network underneath."

Every project that passes through the Foundry:
1. Benefits from patterns learned in previous projects
2. Contributes new patterns back to the system
3. Compounds Eddie's ability to ship faster and cleaner

The goal isn't to build everything. It's to build the right things, learn from them, and never fail the same way twice.

---

# Quick Reference

| System | Purpose |
|--------|---------|
| **ID8Pipeline** | 11-stage build process (the stages) |
| **ID8Foundry** | Development framework (the files, patterns, learnings) |

ID8Pipeline defines *what* stages a project goes through.
ID8Foundry provides *the knowledge* accumulated from all projects.