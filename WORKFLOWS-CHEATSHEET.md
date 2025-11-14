# Quick Workflow Cheatsheet 🚀

**Your go-to reference for common workflows**

---

## 1️⃣ New Feature (Full Cycle)
```
/idea
  ↓
/start feature-name
  ↓
[Build with Claude]
  ↓
/test
  ↓
/preview
  ↓
/docs
  ↓
/ship
```
**Use when:** Starting any new feature from scratch
**Time:** Full development cycle

---

## 2️⃣ Quick Bug Fix
```
/fix
  ↓
/test
  ↓
/ship
```
**Use when:** Emergency patches or simple fixes
**Time:** Fast turnaround

---

## 3️⃣ Understanding Codebase
```
/status
  ↓
/compare
  ↓
/explain [file]
```
**Use when:** Learning the code or reviewing changes
**Time:** Quick exploration

---

## 4️⃣ Exploration & Planning
```
/idea
  ↓
[Pick approach]
  ↓
/start feature
```
**Use when:** Brainstorming or evaluating options
**Time:** Planning phase

---

## 🔥 Power Combos

### The "Fast Ship" 🚀
```
/preview → /ship
```
When feature is already done, just need to ship it

### The "Safe Builder" 🛡️
```
/start → [build] → /test → /fix → /preview → /ship
```
Full quality workflow with testing loop

### The "Explorer" 🔍
```
/status → /explain → /compare
```
Deep dive into understanding mode

### The "Quick Fix" ⚡
```
/fix → /test → /ship
```
Emergency patches

### The "Thinker" 💭
```
/idea → /explain → /start
```
Careful planning before building

---

## 📊 Command Quick Reference

| Command | What It Does | When to Use |
|---------|-------------|-------------|
| `/idea` | Brainstorm approaches | Planning new features |
| `/start` | Create branch & plan | Begin new work |
| `/test` | Visual browser testing | Verify anything works |
| `/fix` | Debug & repair | Something broken |
| `/explain` | Plain English explanations | Learning/understanding |
| `/status` | Project state report | Check progress |
| `/compare` | See what changed | Review recent work |
| `/preview` | Review before commit | Pre-ship quality check |
| `/docs` | Generate documentation | Document features |
| `/ship` | Create PR | Ready to deploy |
| `/cleanup` | Remove dead code | Maintenance |
| `/rollback` | Undo changes | Made a mistake |

---

## 💡 Daily Usage Guide

### Every Day:
- `/test` - Verify everything works
- `/status` - Check your progress

### Per Feature:
- `/start` - Once at beginning
- `/ship` - Once at end
- `/preview` - Before shipping

### As Needed:
- `/idea` - When planning
- `/explain` - When learning
- `/fix` - When bugs appear
- `/docs` - When documenting
- `/cleanup` - Monthly maintenance
- `/rollback` - When undoing

---

## 🎯 Decision Tree (Quick)

**Need to start something?** → `/idea` or `/start`

**Something broken?** → `/fix` → `/test`

**Don't understand it?** → `/explain` or `/status`

**Ready to ship?** → `/preview` → `/ship`

**Need to check?** → `/compare` or `/status`

**Want to undo?** → `/rollback`

---

## 📍 Where This Lives

**This file:** `~/.claude/WORKFLOWS-CHEATSHEET.md`

**Full command map:** `/COMMAND-MAP`

**All commands:** `~/.claude/commands/`

---

**Pro Tip:** Bookmark this file or keep it open in a second terminal window for quick reference!

To view anytime: `cat ~/.claude/WORKFLOWS-CHEATSHEET.md`
