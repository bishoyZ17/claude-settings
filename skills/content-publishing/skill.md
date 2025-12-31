---
name: content-publishing
description: Automated content publishing pipeline for ID8Labs. Generates essays in Eddie's voice, publishes to id8labs.app, and distributes to social media (X, LinkedIn). Triggers on keywords like release, announce, publish, essay, research article, content pipeline.
---

# Content Publishing Pipeline Skill

## Overview

This skill automates the Stage 10.5 (ANNOUNCE) of the ID8Pipeline. It generates essays in Eddie's voice, publishes to id8labs.app, and distributes to social accounts.

## Commands

| Command | Purpose |
|---------|---------|
| `/announce-release` | Full pipeline: essay → website → X → LinkedIn |
| `/write-release` | Generate release essay in Eddie's voice |
| `/write-research` | Generate research article in Eddie's voice |
| `/publish-essay` | Create MDX file, commit, and deploy to website |
| `/post-linkedin` | Post to LinkedIn via Playwright |
| `/post-tweet` | Post to X/Twitter via Playwright |

## Pipeline Flow

```
[Release Trigger]
       ↓
[/write-release or /write-research]
   Apply Eddie's voice profile
       ↓
[/publish-essay]
   Create MDX in id8labs-hub/core/content/essays/
   Git commit → Vercel auto-deploy
       ↓
[/post-tweet]
   Generate X thread from essay
   Post to @id8labs
       ↓
[/post-linkedin]
   Adapt essay for LinkedIn
   Post to Eddie's profile
```

## Eddie's Voice Profile

When generating content, apply these characteristics:

**Core Moves:**
- Open unexpected (visceral, confessional)
- Hardship as credentials
- Pattern recognition (micro → macro)
- Movement from I to We
- Direct loving close

**Signature Phrases:**
- "I'll be honest..."
- "Here's the thing about..."
- "I don't know about you but..."
- "(Loud ape sounds)"

**Tone:**
- Vulnerable but not weak
- Intense but not aggressive
- Raw but intentional

## Content Categories

| Category | When to Use |
|----------|-------------|
| `release` | Major product releases, new features |
| `research` | Insights discovered while building |
| `essay` | Long-form personal/technical writing |

## Website Integration

Essays are published to `id8labs.app/essays/{slug}`:
- MDX files go to: `/id8labs-hub/core/content/essays/`
- Frontmatter: title, subtitle, date, author, category, tags
- Vercel auto-deploys on git push to main

## Usage Examples

**Announce a release:**
```
/announce-release v1.2.0 "New dashboard with real-time metrics"
```

**Write a research article:**
```
/write-research "The 70% problem in AI tooling"
```

**Publish an essay manually:**
```
/publish-essay "My Essay Title" --content "<mdx content>"
```

## Requirements

- Git access to id8labs-hub repo
- Comet browser with debugging for social posting
- Logged into X as @id8labs
- Logged into LinkedIn as Eddie Belaval
