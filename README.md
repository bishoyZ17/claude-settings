# Claude Code Settings

This repository contains my personal Claude Code configuration, including:

- Custom agents
- Slash commands
- Hooks (automation)
- MCP server configurations
- Global project instructions (CLAUDE.md)
- Skills

## Syncing Across Machines

### Initial Setup (New Machine)
```bash
cd ~
git clone https://github.com/eddiebelaval/claude-code-settings .claude
```

### Daily Workflow

**When starting work:**
```bash
cd ~/.claude
git pull
```

**When switching machines:**
```bash
cd ~/.claude
git add .
git commit -m "update settings"
git push
```

## What's Included

- `/agents/` - Custom AI agents
- `/commands/` - Slash commands for quick actions
- `/hooks/` - Automation scripts (pre/post actions)
- `/skills/` - Reusable skill modules
- `CLAUDE.md` - Global instructions for all projects
- `settings.json` - Claude Code preferences
- `.mcp.json` - MCP server configurations

## Backup

A backup script is available at `~/Development/id8/backup-claude-settings.sh`

To create a backup:
```bash
bash ~/Development/id8/backup-claude-settings.sh
```
