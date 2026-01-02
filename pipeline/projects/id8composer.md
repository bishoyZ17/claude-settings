# ID8Composer

**Status**: [x] Active | [ ] Shipped | [ ] Maintenance
**Started**: 2024 (ongoing)
**Target Ship**: v1.1 - Q1 2026

## One-Liner

A story development platform with semantic version control for writers and showrunners.

---

## Problem Statement

**Writers and story producers** spend enormous time **managing versions of creative documents** (treatments, outlines, scripts) with **no good way to track meaningful changes** - just file names like "Treatment_v3_final_FINAL2.docx". When collaborating or reviewing, understanding **what changed and why** requires manual comparison and memory.

---

## Solution

ID8Composer applies **semantic versioning principles to creative writing**:
- Each meaningful change is captured as a version
- Writers can see the evolution of their story
- Knowledge base system stores research and reference material
- Dual-panel interface for editing and version comparison

---

## Success Metrics

How will we know this worked?

- [ ] Eddie uses it for actual production work (90 Day)
- [ ] v1.1 stable enough for external demo
- [ ] At least one external user trying it

---

## Scope

### v1.0 - MVP ✅ (Complete)

**Done**:
- [x] Semantic versioning for creative documents
- [x] Dual-panel editing interface
- [x] Knowledge base management
- [x] Basic export functionality

### v1.1 - Stability & Polish (Current)

**Focus: Stability testing, marketing prep - NOT new features**

**Must Have**:
- [ ] Bug fixes from stability testing
- [ ] Performance optimization
- [ ] Clean demo flow

**Should Have**:
- [ ] Improved onboarding
- [ ] Better error handling
- [ ] Usage analytics

**Explicitly NOT in v1.1**:
- New features
- Major UI changes
- Additional integrations

### v1.2+ (Future)
- Collaboration features
- Export integrations
- AI-assisted features

---

## Technical Decisions

### Architecture

```
┌─────────────────────────────────────────────────┐
│               Frontend (React)                  │
│  ┌───────────┐  ┌───────────┐  ┌───────────┐   │
│  │  Editor   │  │  Version  │  │ Knowledge │   │
│  │  Panel    │  │  Panel    │  │  Base     │   │
│  └───────────┘  └───────────┘  └───────────┘   │
└───────────────────────┬─────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────┐
│               State Management                  │
│         (Event Sourcing for Versions)           │
└───────────────────────┬─────────────────────────┘
                        │
                        ▼
                  ┌───────────┐
                  │ Storage   │
                  └───────────┘
```

### Stack
- **Frontend**: React
- **State**: Event sourcing pattern for version history
- **Storage**: [To document - local? Supabase?]

### Key Decisions

#### Decision 1: Event Sourcing for Versions
**Context**: Need to track every meaningful change to documents over time.
**Options**: 
- Traditional CRUD with version table
- Event sourcing (immutable event log)
- Git-like branching model
**Decision**: Event sourcing - immutable log of changes, current state derived from replay.
**Consequences**: Full history always available, can reconstruct any point in time, but more complex than CRUD.

---

## Current Phase

### Phase: v1.1 Stability Testing
**Goal**: Find and fix bugs, ensure stable demo experience
**Duration**: 2-3 weeks

#### In Progress
- [ ] Systematic testing of core workflows
- [ ] Document known issues

#### Next Up
- [ ] Fix critical bugs
- [ ] Marketing prep (demo video, landing page)

---

## Files & Links

- **Repo**: [Add URL]
- **Deployed**: [Add URL]
- **Related**: ejb.ventures ID8Labs section

---

## Session Log

### 2026-01-01 - Pipeline Integration

**What we did**:
- Created development pipeline
- Added ID8Composer as first project in pipeline

**Decisions made**:
- v1.1 focus is stability, not features
- Will audit existing codebase for patterns to extract

**Next session**:
- Begin systematic stability testing
- Document current architecture in more detail

---

## Learnings

> Capture insights that should go into the main LEARNINGS.md

- Event sourcing works well for creative version control
- [Add learnings as they emerge]

---

## Patterns to Extract

After v1.1 ships, review for patterns to add to pipeline:
- Event sourcing implementation
- Dual-panel UI pattern
- Knowledge base architecture
