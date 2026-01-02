# LEARNINGS.md
## ID8Foundry — Captured Insights

> Every project teaches something. This is where those lessons live.

---

## How to Use This File

**Adding entries**: After every significant session or discovery, add an entry with:
- Date
- Project tag
- What happened
- What we learned
- Whether it should become a pattern

**Reviewing entries**: Scan periodically for patterns that should be extracted to `/patterns/` or `/frameworks/`.

---

## 2026

### 2026-01-01 | Pipeline | Pipeline Architecture

**What happened**: Created the development pipeline - the system that builds systems.

**What we learned**:
- A pipeline is only useful if Claude Code reads it every session
- Structure matters: SYSTEM.md first, then CONTEXT.md, then project-specific
- Frameworks (decision, scoping, failures) should be separate from patterns (reusable code)
- Projects need their own files with session logs

**Pattern extracted**: Pipeline file structure itself is now the template.

**Energy note**: High signal, clean structure = good resonance for future work.

---

### 2026-01-01 | Pipeline | Integration into Claude Settings

**What happened**: Built and integrated pipeline into `~/.claude/pipeline/`. Added two new files beyond original design.

**What we learned**:
- HANDOFF.md is critical for session continuity — original design had LEARNINGS but no "where we left off"
- STACK.md codifies default tech choices — saves re-deciding Next.js/Supabase/Vercel every project
- CLAUDE.md should reference pipeline, not duplicate it — single source of truth
- Pipeline commands need to map to ID8Pipeline stages — not a replacement, an enhancement

**Should this become a pattern?**: Yes — the integration approach (reference vs. duplicate)

**Tags**: #architecture #process #integration

---

### 2026-01-02 | Pipeline | First Pipeline Test (MILO)

**What happened**: Tested pipeline mechanics by creating a MILO project file and running through stages. Discovered MILO already exists as a shipped Electron app (v0.3.0) at Stage 11.

**What we learned**:
- Always check `~/Development/` for existing projects before creating new pipeline files
- The pipeline needs a "sync with existing repo" command — not just "new project"
- MILO's 3-day build cycle (Dec 28-30) proves focused execution can collapse multiple stages
- Project file should link to repo's PIPELINE_STATUS.md for source of truth

**Should this become a pattern?**: Yes — add `sync project [name]` command to pull status from existing repo

**Pattern extracted**: ✅ Added to CLAUDE.md (Sync Project Protocol + command)

**Tags**: #process #testing #pipeline

---

### 2026-01-02 | Foundry | Naming & Identity

**What happened**: Renamed "Development Pipeline (The Factory)" to **ID8Foundry**. Discovered naming collision with existing "Pipeline" product (8 AI skills with decay mechanics).

**What we learned**:
- "Pipeline" was overloaded — product vs. process confusion
- "Foundry" evokes the forge metaphor: raw ideas → finished products
- Clear distinction now: ID8Pipeline (stages) vs. ID8Foundry (knowledge/files)
- Added Quick Reference table to CLAUDE.md for clarity

**Pattern extracted**: When naming internal systems, check for collision with existing products.

**Tags**: #naming #process #identity

---

## Template

```markdown
### YYYY-MM-DD | [Project] | [Brief Title]

**What happened**: 
[What we did or what occurred]

**What we learned**:
[The insight - be specific]

**Should this become a pattern?**: [Yes/No/Maybe]
[If yes, which pattern file should it go in?]

**Tags**: #architecture #debugging #process #frontend #backend #decision
```

---

## Index by Theme

### Architecture Decisions
- [2026-01-01] Pipeline structure design
- [2026-01-01] Integration into Claude settings (reference vs. duplicate)

### Debugging Lessons
- [Add as they happen]

### Process Improvements
- [2026-01-01] HANDOFF.md for session continuity

### Frontend Patterns
- [Add as they happen]

### Backend Patterns
- [Add as they happen]

### Things That Broke
- [Add as they happen]

---

## Pending Pattern Extraction

> Learnings that have appeared 2-3 times and should become formal patterns

- [ ] None yet - will populate as projects progress

---

## Quarterly Review Prompts

Every quarter, ask:

1. What themes keep appearing in learnings?
2. What failures repeated? (Those need stronger patterns)
3. What successes should be codified?
4. Is the pipeline structure still working?
5. What's missing that would have helped?
