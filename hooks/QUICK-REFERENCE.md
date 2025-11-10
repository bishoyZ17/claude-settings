# Hook Quick Reference Card

## 🎯 What Each Symbol Means

| Symbol | Meaning | Action Required |
|--------|---------|-----------------|
| ✅ | Passed | None - keep going |
| ⚠️  | Warning/Suggestion | Optional improvement |
| ❌ | Failed | Claude will auto-fix |
| 💡 | Helpful tip | FYI only |
| 🌿 | Branch created | Check git status |
| 📦 | Auto-commit | Progress saved |
| 📝 | Docs created | Review when ready |
| ♿ | Accessibility | Inclusive design |
| ⚡ | Performance | Speed optimization |
| 🚀 | Deploy ready | Can ship it |

---

## 📋 Active Hooks Checklist

### Every File Write
- [x] Code verification (types, lints, tests)
- [x] Auto-commit (at milestones)
- [x] Documentation generation
- [x] Progress tracking
- [x] Accessibility check
- [x] Performance analysis

### Every File Edit
- [x] Code verification
- [x] Progress tracking
- [x] Accessibility check
- [x] Performance analysis

### New Feature Start
- [x] Git state check
- [x] Auto-branch creation

### Before PR
- [x] Deployment verification
- [x] Build success check

---

## 🎬 Your Typical Workflow

```
1. You: "Build [feature]"
   Hook: 🌿 Creates feature branch

2. Claude: Starts coding
   Hook: 📊 Shows progress

3. Claude: Saves file
   Hook: ✅ Verifies code works
   Hook: ♿ Checks accessibility
   Hook: ⚡ Optimizes performance

4. Claude: After 5 files
   Hook: 📦 Auto-commits

5. Claude: Finishes feature
   Hook: 📝 Writes docs
   Hook: 🚀 Checks deployment

6. You: Review PR (all checks passed!)
```

---

## 🔧 Emergency Commands

```bash
# Disable all hooks temporarily
mv ~/.claude/hooks.json ~/.claude/hooks.json.off

# Re-enable hooks
mv ~/.claude/hooks.json.off ~/.claude/hooks.json

# Test specific hook manually
~/.claude/hooks/[hook-name].sh path/to/file

# See which hooks are active
cat ~/.claude/hooks.json
```

---

## 💡 When You See These Messages

### "Type errors detected. Claude will continue fixing..."
→ Don't worry, I'm handling it. Give me a minute.

### "Creating feature branch: feature/..."
→ Great! Your work is isolated from main. We'll PR when ready.

### "Auto-staging changes for commit..."
→ Progress checkpoint! Your work is saved.

### "Accessibility: Buttons should have aria-labels"
→ Making it usable for everyone. Fixing now.

### "Production build successful"
→ Safe to deploy! Everything works in production mode.

---

## 🎓 Pro PM Moves

### Before Starting Big Features
Check: Are you on `main`? (Hook will catch this)

### During Development
Watch: Progress reports tell you scope

### Before Merging
Review: Auto-docs explain what was built

### After Deploy
Celebrate: All checks passed automatically!

---

## 📞 Getting Help

**Hook isn't working?**
```bash
# Check hook exists and is executable
ls -la ~/.claude/hooks/
```

**Too many alerts?**
Edit the hook file, change `exit 1` → `exit 0`

**Want more checks?**
Ask Claude: "Add a hook that checks [X]"

**Need examples?**
See: `~/.claude/hooks/PM-FRIENDLY-HOOKS.md`
