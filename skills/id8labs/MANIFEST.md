# ID8Labs Agent Suite - Manifest

**Version:** 1.0.0
**Purpose:** Complete idea-to-exit pipeline for ID8Labs products
**Philosophy:** Claude Code IS the orchestrator. Each skill shapes Claude's approach for a specific lifecycle phase.

---

## Quick Reference

| Skill | Purpose | Trigger |
|-------|---------|---------|
| **id8today** | Daily task management, methods library, cross-domain | "today", daily tasks, productivity methods |
| **id8tracker** | Pipeline heartbeat, decay mechanics, dashboards | "status", "dashboard", project tracking |
| **id8scout** | Market validation, competitive analysis | "validate idea", "should I build", "market research" |
| **id8architect** | Technical architecture, stack selection | "how to build", "architecture", "system design" |
| **id8launch** | Go-to-market, positioning, launch sequencing | "launch", "GTM", "pricing", "Product Hunt" |
| **id8growth** | Growth loops, analytics, optimization | "grow", "scale", "metrics", "experiments" |
| **id8ops** | SOPs, systems, delegation, team | "operations", "systematize", "SOP", "hire" |
| **id8exit** | Exit prep, valuation, due diligence | "exit", "sell", "acquisition", "valuation" |

---

## Skill Categories

### Daily Operations
- **id8today/** - Daily command center. Manages tasks across ID8 projects, TV production, and life admin. Library of 14 productivity methods with context-aware suggestions.

### Pipeline Control
- **id8tracker/** - The nervous system. Tracks all projects through lifecycle states, enforces quality gates, calculates decay, generates dashboards, runs review rituals.

### Validation
- **id8scout/** - Market validation engine. Researches TAM/SAM/SOM, analyzes competitors, mines community signals, renders BUILD/PIVOT/KILL verdicts.

### Build
- **id8architect/** - Technical design. Creates architecture docs, selects stack, designs data models, produces build roadmaps.

### Launch
- **id8launch/** - Go-to-market execution. Positioning, pricing, launch sequencing, landing page copy, press kits.

### Growth
- **id8growth/** - Scale engine. Growth loops, analytics dashboards, acquisition channels, retention optimization, A/B testing.

### Operations
- **id8ops/** - Operational systems. SOPs, delegation frameworks, customer success, team building.

### Exit
- **id8exit/** - Exit preparation. Valuation, due diligence, data rooms, deal structure, term sheet analysis.

---

## Pipeline Stages

```
                    id8scout
                       |
          [CAPTURED] ──────> [VALIDATING] ──────> [VALIDATED]
                                                       |
                                                  id8architect
                                                       |
                                               [ARCHITECTING]
                                                       |
                                          ┌──── 11-stage pipeline ────┐
                                          │      (actual build)       │
                                          └───────────────────────────┘
                                                       |
                                                 [BUILDING]
                                                       |
                                                  id8launch
                                                       |
                                                [LAUNCHING]
                                                       |
                                                  id8growth
                                                       |
                                                 [GROWING]
                                                       |
                                                   id8ops
                                                       |
                                                [OPERATING]
                                                       |
                                                  id8exit
                                                       |
                                                 [EXITING]
                                                       |
                                                  [EXITED]
```

---

## Routing Logic

### When to invoke id8today
- User starts a work day and needs to organize tasks
- User asks "what should I do today" or "help me prioritize"
- User wants to apply a productivity method (Eisenhower, GTD, Pomodoro, etc.)
- User needs to capture tasks across domains (ID8/TV/Life)
- User asks for method suggestion based on context
- End of day review or tomorrow setup
- Morning setup ritual

### When to invoke id8tracker
- User asks for "status", "dashboard", or "how's the project"
- User starts a session (suggest daily pulse if not run today)
- User wants to create, update, ice, or kill a project
- After completing any other ID8Labs skill (log activity)
- Weekly/monthly review rituals

### When to invoke id8scout
- User has a new idea to evaluate
- User asks "should I build X?"
- User wants market research on a concept
- User needs competitive analysis
- User wants to understand if there's demand
- Project is in CAPTURED or VALIDATING state

### When to invoke id8architect
- id8scout returned BUILD verdict
- User asks "how should I build X?"
- User needs stack recommendations
- User needs database schema design
- User needs API structure
- Project is in VALIDATED state

### When to invoke id8launch
- Product is built and ready for users
- User asks "how do I launch X?"
- User needs landing page copy
- User needs launch strategy
- User needs pricing help
- User preparing for Product Hunt
- Project is in BUILDING (near complete) or LAUNCHING state

### When to invoke id8growth
- Product is live with initial users
- User asks "how do I grow X?"
- User needs help with retention/churn
- User wants analytics guidance
- User considering paid acquisition
- User wants to build viral loops
- Project is in LAUNCHING or GROWING state

### When to invoke id8ops
- Product has enough traction to need systems
- User is drowning in operational tasks
- User needs to document processes
- User considering hiring/delegation
- User needs customer support strategy
- Project is in GROWING or OPERATING state

### When to invoke id8exit
- User thinking about exit strategy
- User has received acquisition interest
- User wants to understand valuation
- User needs to prepare for due diligence
- User evaluating term sheet
- Project is in OPERATING or EXITING state

---

## Skill Relationships

### Output → Input Chains

| From Skill | Output | To Skill | Input |
|------------|--------|----------|-------|
| id8scout | Validation Report (BUILD) | id8architect | Requirements |
| id8architect | Architecture Doc + Roadmap | 11-stage pipeline | Build plan |
| 11-stage pipeline | Built product | id8launch | Launch candidate |
| id8launch | Live product | id8growth | Growth baseline |
| id8growth | Stable metrics | id8ops | Ops requirements |
| id8ops | Systematized business | id8exit | Exit candidate |

### Tracker Integration

ALL skills log activity to id8tracker on completion:

```
After completing work:
1. Save outputs to appropriate location
2. Log to tracker: `/tracker log {project-slug} "{skill}: {summary}"`
3. If state transition warranted, suggest: `/tracker update {project-slug} {new-state}`
```

---

## MCP Tool Assignments

| Skill | Primary MCPs | Purpose |
|-------|--------------|---------|
| id8today | - | Uses id8tracker for project tasks |
| id8tracker | Memory | Store cross-project patterns |
| id8scout | Perplexity, Firecrawl | Market research, competitor scraping |
| id8architect | - | Uses existing skills (database-design, supabase-expert) |
| id8launch | Perplexity, Firecrawl | Positioning research, landing page analysis |
| id8growth | Supabase | Query user data for analysis |
| id8ops | Supabase | Operational data queries |
| id8exit | Perplexity, GitHub | Comparable exits, repo cleanup |

---

## Subagent Assignments

| Skill | Primary Subagent | Purpose |
|-------|------------------|---------|
| id8today | operations-manager | Daily task coordination |
| id8scout | market-intelligence-analyst | Research support |
| id8architect | backend-architect | Technical design |
| id8launch | frontend-developer | Landing page copy |
| id8growth | - | Claude direct |
| id8ops | operations-manager | Ops coordination |
| id8exit | strategic-think-tank | Exit strategy |

---

## Existing Skills Integration

ID8Labs works alongside these existing skills:

### UI/UX
- **landing-page-designer** - Used by id8launch for conversion-focused pages
- **ui-builder** - Used during BUILD phase for components

### Database
- **database-design** - Used by id8architect for schema patterns
- **supabase-expert** - Used by id8architect for Supabase-specific patterns

### Analytics
- **analytics-tracking** - Used by id8growth for instrumentation

### Testing
- **testing-qa** - Used during BUILD phase (11-stage pipeline)

---

## Commands

All ID8Labs skills are invoked as slash commands:

| Command | Skill | Description |
|---------|-------|-------------|
| `/today` | id8today | Show today's task view |
| `/today add <task>` | id8today | Capture a new task |
| `/today done <task>` | id8today | Mark task complete |
| `/today apply <method>` | id8today | Apply productivity method |
| `/today suggest` | id8today | Get context-aware method suggestion |
| `/today close` | id8today | End-of-day review |
| `/today tomorrow` | id8today | Set up tomorrow's priorities |
| `/today week` | id8today | Weekly planning view |
| `/tracker status` | id8tracker | Show portfolio dashboard |
| `/tracker pulse` | id8tracker | Daily 2-minute check |
| `/tracker review` | id8tracker | Weekly 15-minute review |
| `/tracker strategy` | id8tracker | Monthly 30-minute strategy |
| `/tracker new <slug> <name>` | id8tracker | Create new project |
| `/tracker update <slug> <state>` | id8tracker | Transition project state |
| `/tracker ice <slug>` | id8tracker | Freeze project |
| `/tracker thaw <slug>` | id8tracker | Revive frozen project |
| `/tracker kill <slug>` | id8tracker | Terminate project |
| `/tracker log <slug> <activity>` | id8tracker | Log activity |
| `/scout <idea>` | id8scout | Validate an idea |
| `/architect <project>` | id8architect | Design architecture |
| `/launch <project>` | id8launch | Create launch plan |
| `/growth <project>` | id8growth | Create growth model |
| `/ops <project>` | id8ops | Create ops playbook |
| `/exit <project>` | id8exit | Create exit memo |

---

## Data Locations

```
.id8labs/
├── projects/
│   ├── active/          # Active project cards (.md)
│   ├── ice/             # Frozen projects
│   └── archive/         # Completed/killed projects
├── dashboard/
│   └── DASHBOARD.md     # Auto-generated portfolio view
├── today/
│   ├── today.md         # Current day's tasks
│   ├── tomorrow.md      # Tomorrow's planned priorities
│   ├── parking-lot.md   # Captured tasks for processing
│   └── preferences.md   # Method preferences, defaults
└── config/
    └── settings.yaml    # Reminder/decay configuration
```

---

## Philosophy

**ID8Labs** is an ideation studio for nonlinear thinking tools.

This pipeline embodies:
1. **Decay mechanics** - Ideas that don't move forward decay and freeze
2. **Stage gates** - Quality checkpoints prevent premature advancement
3. **Calibration** - All estimates assume AI-augmented solo builder, not enterprise dev teams
4. **Review rituals** - Sustainable discipline through daily/weekly/monthly rhythms
5. **Skill chaining** - Outputs from one phase feed naturally into the next

The goal: Make building repeatable, teachable, and finishable.

---

*Manifest Version 1.1.0 - Updated 2025-12-21 (Added ID8TODAY)*
