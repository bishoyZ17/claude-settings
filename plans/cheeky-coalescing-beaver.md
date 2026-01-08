# Plan: C-Suite Persona Architecture for Agent Kits

## Summary
Restructure ID8Labs Agent Kits from **task-based kits** to **role-based personas** ("The Builder", "The CEO", "The CFO", etc.) that are each equipped with relevant skills, MCPs, and plugins from the 187-skill library.

## Why This Matters
- **Current model**: "Which kit solves my problem?" → leads to multiple purchases, unclear routing
- **New model**: "Who do I talk to?" → natural delegation, clear mental model, cross-domain collaboration

## Phase 1: Marketing Reframe (Quick Win)

### Deliverables
1. Update `/app/products/agent-kits/page.tsx` to present kits as personas
2. Create persona landing pages with clear "This persona handles..." messaging
3. Map existing kits to personas:
   - TMNT Elite → **The Builder** (CTO)
   - LLC Ops → **The CFO** (Accountant/Finance)
   - Pipeline → Shared methodology across all personas
   - Foundry → **Meta-learning** layer that improves all personas
   - Factory → **The Creative Director**

### Files to Modify
- `/Users/eddiebelaval/Development/id8/id8labs/app/products/agent-kits/page.tsx`

---

## Phase 2: Persona Definition Architecture

### The 7 Core Personas

#### 1. The Builder (CTO/Technical Lead)
**Identity**: Senior technical leader who ships production code
**Skills (from 187)**:
- Code & Technical (22): python, javascript, react, node, sql, api-integration, docker, github-actions, etc.
- Visual/UI (6): wireframes, frontend-design, react-components, landing-pages
- Technical Writing: api-docs, readme, documentation, code-comments
**MCPs**: GitHub, Supabase, Playwright
**Plugins**: testing-suite, feature-dev, git-workflow
**Existing Kit**: TMNT Elite agents

#### 2. The CEO (Strategic Lead)
**Identity**: Visionary founder who makes decisions and sets direction
**Skills (from 187)**:
- Project & Workflow (15): project-plan, roadmap, okr, risk-assessment, prioritization
- Research - Synthesis: report-synthesis, meeting-notes
- Strategy: strategy-framework, swot-analysis
**MCPs**: Memory (context), Notion
**Plugins**: operations-manager, strategic-think-tank
**Existing Kit**: Pipeline methodology + new strategic layer

#### 3. The CFO (Finance & Compliance)
**Identity**: Fractional CFO who handles money and legal
**Skills (from 187)**:
- Finance (5): financial-model, budget-template, expense-report, invoice-processing, revenue-forecast
- Legal (5): nda, terms-of-service, privacy-policy, contract-review, compliance-checklist
- Business Ops: invoice, business-plan
**MCPs**: Supabase (financial data)
**Plugins**: llc-ops (all 9 agents)
**Existing Kit**: LLC Ops

#### 4. The CMO (Growth & Content)
**Identity**: Growth-obsessed marketer who builds audience
**Skills (from 187)**:
- Communication (14): email-composer, cold-outreach, newsletter, linkedin-posts, twitter-threads
- Writing & Content (21): blog-posts, copywriting, ad-copy, storytelling
- Sales & Marketing (5): sales-playbook, customer-persona, marketing-brief, gtm-plan
**MCPs**: Firecrawl (research), social APIs
**Plugins**: social-media-manager, content-publishing, x-viral-optimizer
**Existing Kit**: New (combines content skills)

#### 5. The COO (Operations & Process)
**Identity**: Systems thinker who makes things run smoothly
**Skills (from 187)**:
- Project & Workflow (15): task-breakdown, sop, checklist-generator, meeting-agenda
- HR (5): job-description, interview-questions, onboarding-docs
- Collaboration: facilitation-guide, retrospective, raci-matrix
**MCPs**: Notion
**Plugins**: operations-manager
**Existing Kit**: Portion of Pipeline

#### 6. The Creative Director
**Identity**: Taste-maker who creates visual identity and media
**Skills (from 187)**:
- Visual & Design (17): logo-concepts, brand-guidelines, infographics, mood-boards
- Creative Writing (6): storytelling, scripts, podcast-outlines
- Media & Production (7): script-breakdown, shot-list, story-beats, treatment
**MCPs**: Midjourney (via browser)
**Plugins**: nana-image-generator, notebooklm-producer
**Existing Kit**: Factory

#### 7. The Analyst (Research & Intelligence)
**Identity**: Deep researcher who finds and synthesizes information
**Skills (from 187)**:
- Research & Analysis (16): web-research, competitive-analysis, market-research, academic-research
- Data Analysis: exploratory-analysis, sentiment-analysis, trend-analysis
**MCPs**: Perplexity, Firecrawl
**Plugins**: market-intelligence-analyst
**Existing Kit**: New (combines research skills)

---

## Phase 3: Technical Implementation

### Persona Definition Files
Create `/Users/eddiebelaval/.claude/personas/` directory:
```
personas/
├── MANIFEST.md           # Master persona registry
├── the-builder/
│   ├── PERSONA.md        # Identity, skills list, MCP list
│   ├── CLAUDE.md         # Behavior instructions
│   └── routing.yaml      # Skill routing rules
├── the-ceo/
├── the-cfo/
├── the-cmo/
├── the-coo/
├── the-creative-director/
└── the-analyst/
```

### PERSONA.md Schema
```yaml
---
name: the-builder
display_name: "The Builder"
tagline: "Ships production code"
identity: "Senior technical leader with 15 years experience..."
skills:
  - python
  - javascript
  - react
  # ... (list from 187)
mcps:
  - github
  - supabase
  - playwright
plugins:
  - testing-suite
  - feature-dev
  - git-workflow
triggers:
  - "build"
  - "implement"
  - "code"
  - "deploy"
collaboration:
  reports_to: the-ceo
  works_with: [the-creative-director, the-analyst]
  delegates_to: []
---
```

### Collaboration Model
```
                    ┌─────────────┐
                    │   The CEO   │ (Strategic decisions)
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
        │    COO      │ (Cross-functional ops)
        └─────────────┘
```

### Routing Logic
1. **Independent work**: Each persona handles their domain autonomously
2. **Meeting mode**: When task spans domains, relevant personas "convene"
3. **Hierarchy mode**: For decisions, CEO has final say; delegates execution

---

## Phase 4: Product Restructuring

### New Product Structure
| Product | Price | What's Included |
|---------|-------|-----------------|
| **Individual Persona** | $49-79 | 1 persona + their skills/MCPs/plugins |
| **Executive Duo** | $129 | CEO + Builder (indie hacker combo) |
| **Full C-Suite** | $299 | All 7 personas + collaboration mode |
| **Enterprise** | $499 | C-Suite + custom personas + priority support |

### Migration Path
- Existing TMNT Elite → Becomes "The Builder" persona
- Existing LLC Ops → Becomes "The CFO" persona
- Existing Factory → Becomes "The Creative Director" persona
- Pipeline → Becomes shared methodology available to all personas
- Foundry → Becomes meta-learning layer that improves all personas over time

---

## Implementation Steps

### Immediate (Phase 1)
1. [ ] Update agent-kits page.tsx with persona framing
2. [ ] Create persona identity descriptions
3. [ ] Map existing kits to personas

### Short-term (Phase 2)
4. [ ] Create `/personas/` directory structure
5. [ ] Define PERSONA.md for each persona
6. [ ] Create routing rules in skills-manifest.json

### Medium-term (Phase 3)
7. [ ] Implement collaboration mode (persona meetings)
8. [ ] Build hierarchy decision flow
9. [ ] Integrate 187 skills as they come online

### Long-term (Phase 4)
10. [ ] Launch new product structure
11. [ ] Customer migration from old kits
12. [ ] Persona marketplace (custom personas)

---

## Critical Files

### To Modify
- `/Users/eddiebelaval/Development/id8/id8labs/app/products/agent-kits/page.tsx`
- `/Users/eddiebelaval/.claude/skills-manifest.json`
- `/Users/eddiebelaval/.claude/CLAUDE.md`

### To Create
- `/Users/eddiebelaval/.claude/personas/MANIFEST.md`
- `/Users/eddiebelaval/.claude/personas/the-builder/PERSONA.md`
- `/Users/eddiebelaval/.claude/personas/the-builder/CLAUDE.md`
- (repeat for each persona)

---

## Resolved Design Decisions

### 1. Persona Voices ✅
**Decision**: Distinct default voices + user customization

Each persona gets a default personality:
- **Builder**: Direct, technical, efficient ("Here's the implementation. Three files modified.")
- **CEO**: Strategic, decisive, big-picture ("This aligns with our Q2 goals. Let's proceed.")
- **CFO**: Cautious, detail-oriented, risk-aware ("Before we commit, let's review the numbers.")
- **CMO**: Energetic, audience-focused, creative ("This could go viral if we position it right!")
- **COO**: Systematic, process-driven ("Let me document this as an SOP for next time.")
- **Creative Director**: Taste-driven, visual ("The visual hierarchy needs work. Let me show you.")
- **Analyst**: Thorough, evidence-based ("The data suggests three possible interpretations.")

Users can customize via `voice_style` setting in PERSONA.md.

### 2. Skill-Persona Relationship ✅
**Decision**: Hybrid approach

- **Core skills bundled**: Each persona comes with 15-25 essential skills for their domain
- **Advanced skills à la carte**: Specialized/domain-specific skills sold separately
- **Skill marketplace**: Users can add skills to any persona as needed

Example:
- The Builder includes: python, javascript, react, api-integration (core)
- User can add: rust, kubernetes, ml-ops (advanced, purchased separately)

### 3. Persona Collaboration ✅
**Decision**: Automatic detection

System detects cross-domain tasks and auto-convenes relevant personas:
- User says: "Let's launch this new feature"
- System detects: technical + marketing + financial implications
- Auto-convenes: Builder (implementation) + CMO (go-to-market) + CFO (cost analysis)

Trigger keywords mapped per persona; when multiple domains detected, collaboration mode activates.
