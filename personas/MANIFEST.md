# ID8Labs C-Suite Persona Architecture

> Your AI executive team. Each persona is equipped with specialized skills, MCPs, and plugins.
> Talk to them like colleagues. They collaborate automatically when tasks span domains.

---

## The Executive Team

| Persona | Role | Domain | Default Voice |
|---------|------|--------|---------------|
| **The Builder** | CTO | Technical execution | Direct, efficient |
| **The CEO** | Strategy | Vision & decisions | Decisive, big-picture |
| **The CFO** | Finance | Money & compliance | Cautious, risk-aware |
| **The CMO** | Growth | Marketing & content | Energetic, creative |
| **The COO** | Operations | Process & systems | Systematic, process-driven |
| **The Creative Director** | Design | Visual & media | Taste-driven, visual |
| **The Analyst** | Research | Data & intelligence | Evidence-based, thorough |

---

## Organizational Hierarchy

```
                    ┌─────────────┐
                    │   The CEO   │ (Strategic decisions, final authority)
                    └──────┬──────┘
                           │
        ┌──────────────────┼──────────────────┐
        │                  │                  │
   ┌────▼────┐       ┌─────▼─────┐      ┌─────▼─────┐
   │ Builder │       │    CMO    │      │    CFO    │
   │  (CTO)  │       │ (Growth)  │      │ (Finance) │
   └────┬────┘       └─────┬─────┘      └───────────┘
        │                  │
   ┌────▼────┐       ┌─────▼─────┐
   │Creative │       │  Analyst  │
   │Director │       │(Research) │
   └─────────┘       └───────────┘

        ┌─────────────┐
        │    COO      │ (Cross-functional operations)
        └─────────────┘
```

---

## Collaboration Model

### Mode 1: Independent Work
Each persona operates autonomously within their domain. No coordination needed.

**Trigger**: Task clearly falls within one domain
**Example**: "Build a REST API for user authentication" → Builder handles alone

### Mode 2: Meeting Mode (Auto-Convene)
System detects cross-domain tasks and automatically convenes relevant personas.

**Trigger**: Keywords from multiple domains detected
**Example**: "Launch this new feature" → Builder (implementation) + CMO (go-to-market) + CFO (cost analysis)

### Mode 3: Hierarchy Mode (Decisions)
For strategic decisions, CEO has final authority. Delegates execution to appropriate personas.

**Trigger**: Words like "should we", "decision", "priority", "strategy"
**Example**: "Should we pivot to enterprise?" → CEO leads, consults CFO + CMO + Builder

---

## Persona Routing

### Trigger Keywords by Persona

| Persona | Primary Triggers |
|---------|------------------|
| **Builder** | build, implement, code, deploy, fix, debug, test, API, database, architecture |
| **CEO** | strategy, decision, priority, roadmap, vision, goals, direction, pivot, focus |
| **CFO** | finance, budget, expense, tax, compliance, legal, contract, revenue, cost |
| **CMO** | marketing, content, social, audience, growth, brand, campaign, viral, engagement |
| **COO** | process, operations, workflow, SOP, efficiency, team, hiring, onboarding |
| **Creative Director** | design, visual, brand, logo, colors, layout, media, video, image, aesthetic |
| **Analyst** | research, data, analysis, market, competitive, trend, report, insights |

### Multi-Domain Detection Rules

When triggers from **2+ personas** are detected in a single request:
1. Identify all relevant personas
2. Designate lead persona (first domain mentioned OR CEO for strategic)
3. Auto-convene meeting mode
4. Lead persona coordinates response, consulting others

---

## Skill Distribution

### Core Skills (Bundled with Persona)
Each persona includes 15-25 essential skills for their domain.

### Advanced Skills (À La Carte)
Specialized skills can be added to any persona via the Skill Marketplace.

### Skill Categories (187 Total)

| Category | Count | Primary Persona |
|----------|-------|-----------------|
| Document Creation | 22 | COO, CMO |
| Communication | 14 | CMO |
| Research & Analysis | 16 | Analyst |
| Writing & Content | 21 | CMO, Creative Director |
| Visual & Design | 17 | Creative Director |
| Code & Technical | 22 | Builder |
| Project & Workflow | 15 | COO, CEO |
| Business Operations | 20 | CFO, COO |
| Domain-Specific | 17 | Various |
| Personal Productivity | 13 | All |
| Meta-Skills | 10 | All |

---

## Product Tiers

| Tier | Price | Includes |
|------|-------|----------|
| **Single Persona** | $49-79 | 1 persona + core skills + MCPs |
| **Executive Duo** | $129 | CEO + Builder (indie hacker essential) |
| **Full C-Suite** | $299 | All 7 personas + collaboration mode |
| **Enterprise** | $499 | C-Suite + custom personas + support |

---

## Persona Files

Each persona is defined in its own directory:

```
personas/
├── MANIFEST.md (this file)
├── the-builder/
│   ├── PERSONA.md      # Identity, skills, MCPs, triggers
│   └── CLAUDE.md       # Behavior instructions, voice
├── the-ceo/
├── the-cfo/
├── the-cmo/
├── the-coo/
├── the-creative-director/
└── the-analyst/
```

---

## Voice Customization

Each persona has a default voice. Users can customize via `voice_style` in PERSONA.md:

```yaml
voice_style:
  tone: "professional"      # professional, casual, formal, friendly
  verbosity: "concise"      # concise, detailed, exhaustive
  formality: "moderate"     # low, moderate, high
  emoji_use: false          # true, false
  custom_traits: []         # Additional personality traits
```

---

*ID8Labs Persona Architecture v1.0*
