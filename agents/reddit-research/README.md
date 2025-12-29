# 🔍 Reddit Research Agent

**Extract market research gold from Reddit using the hidden JSON API.**

An autonomous agent that discovers pain points, product opportunities, competitor mentions, and buying signals from Reddit discussions.

## The Hidden Trick

Add `/.json` to any Reddit URL:

```
https://www.reddit.com/r/SaaS/comments/xyz/title/
                        ↓
https://www.reddit.com/r/SaaS/comments/xyz/title/.json
```

You get the **entire thread** including all nested comments as structured JSON. No API key required.

## Quick Start

```bash
# Install dependencies
npm install

# Set Claude API key (for analysis)
export ANTHROPIC_API_KEY=sk-ant-...

# Run a scan
npx tsx src/agent/index.ts run
```

## What You Get

### Pain Points
- Problems people are experiencing
- Frustrations with current solutions
- What's missing from the market

### Product Opportunities
- Features people wish existed
- Gaps competitors aren't filling
- Ideas with validation built-in

### Competitor Intelligence
- Products mentioned (positive/negative)
- Why people switch
- Pricing sensitivity

### Buying Signals
- "Looking for recommendations..."
- "Just switched from X to Y..."
- "Would pay for something that..."

## Usage

### Python Scripts (Quick Research)

```bash
# Find goldmine threads in a subreddit
python3 find_goldmine_threads.py SaaS
python3 find_goldmine_threads.py entrepreneur --query "frustrating"

# Extract a specific thread
python3 reddit_extractor.py "https://reddit.com/r/SaaS/comments/xyz/"
```

### TypeScript Agent (Automated Research)

```bash
# Single scan cycle
npx tsx src/agent/index.ts run

# Scheduled agent (daily at 9 AM)
npx tsx src/agent/index.ts schedule

# Add subreddits to track
npx tsx src/agent/index.ts add SaaS "wish existed"
npx tsx src/agent/index.ts add smallbusiness

# View statistics
npx tsx src/agent/index.ts stats

# Web dashboard to explore insights
npx tsx src/agent/index.ts dashboard 3456

# Parallel scan multiple subreddits
npx tsx src/agent/index.ts parallel "SaaS,entrepreneur,smallbusiness"
```

## Example Output

```
🏆 TOP GOLDMINE THREADS
======================================================================

1. [Score: 39.7] I Took Over a Commercial Gym and it's Been a Nightmare
   📊 1336 pts | 💬 292 comments | 👍 97%
   🔗 https://reddit.com/r/smallbusiness/comments/...

2. [Score: 36.76] We're getting crushed by the big bakery chains
   📊 358 pts | 💬 254 comments | 👍 96%
   🔗 https://reddit.com/r/smallbusiness/comments/...
```

### Analyzed Insights

```
## Pain Points
- Manual order processing eating admin time (frequency: 5)
- Can't afford custom software development
- Competing on price is a losing battle

## Opportunities
- [high] Shopify-style ordering for wholesale bakeries
- [medium] Baker-specific software suite
- [high] Community engagement tools for local businesses

## Key Quote
> "If not, I will 100% create a plug-n-play baker software suite
> for free and sell it to other bakers for profit."
```

## High-Value Subreddits

| Category | Subreddits |
|----------|------------|
| **B2B/SaaS** | r/SaaS, r/startups, r/entrepreneur |
| **Small Business** | r/smallbusiness, r/Entrepreneur |
| **Dev Tools** | r/webdev, r/programming, r/devops |
| **Consumer** | r/productivity, r/ADHD, r/homelab |
| **Niche Hobbies** | Any passionate community |

## Goldmine Queries

The agent automatically searches for high-value phrases:

- `"wish existed"` - Product ideas with built-in demand
- `"hate about"` - Pain points and frustrations
- `"frustrating"` - Problems to solve
- `"looking for"` - Active buying intent
- `"alternative to"` - Competitor weakness
- `"switched from"` - Migration patterns
- `"paying for"` - Willingness to spend

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Reddit Research Agent                     │
├─────────────────────────────────────────────────────────────┤
│  Scanner ──▶ Analyzer (Claude) ──▶ Storage (SQLite)         │
│     │              │                     │                   │
│     ▼              ▼                     ▼                   │
│  Reddit JSON   Insights           Reports & Alerts          │
│                                          │                   │
│                                    ┌─────┴─────┐             │
│                                    │           │             │
│                              Dashboard    Integrations       │
│                              (Web UI)    (Slack/Email/       │
│                                           Notion)            │
└─────────────────────────────────────────────────────────────┘
```

## Project Structure

```
reddit-research/
├── src/
│   ├── reddit/         # Reddit API fetching
│   ├── agent/          # Analysis, runner, multi-agent
│   ├── db/             # SQLite storage
│   ├── alerts/         # Slack & Email notifications
│   ├── sync/           # Notion integration
│   ├── dashboard/      # Web UI server
│   └── utils/          # Rate limiting, helpers
├── docs/               # Documentation
│   ├── ARCHITECTURE.md
│   ├── QUICKSTART.md
│   └── API.md
├── *.py                # Python quick scripts
└── package.json
```

## Documentation

- [Quick Start Guide](docs/QUICKSTART.md)
- [Architecture Overview](docs/ARCHITECTURE.md)
- [API Reference](docs/API.md)

## Production Features

### Web Dashboard
Browse insights visually at `http://localhost:3456`:
- Pain points, opportunities, competitors, buying signals
- Top subreddits and recent scan stats
- JSON API at `/api` for custom integrations

### Alerts (Slack & Email)
Get notified on high-value thread discoveries:
```bash
export SLACK_WEBHOOK_URL=https://hooks.slack.com/services/...
export EMAIL_API_KEY=re_xxx  # Resend or SendGrid
export EMAIL_PROVIDER=resend
export EMAIL_FROM=alerts@yourdomain.com
export EMAIL_TO=you@email.com
```

### Notion Sync
Auto-push insights to your Notion workspace:
```bash
export NOTION_API_KEY=secret_xxx
export NOTION_PARENT_PAGE_ID=xxx-xxx-xxx  # or NOTION_DATABASE_ID
```

### Rate Limiting
Built-in token bucket rate limiter with exponential backoff prevents Reddit blocking (60 req/min limit handled automatically).

### Multi-Agent Parallel Scanning
Scan multiple subreddits concurrently:
```bash
npx tsx src/agent/index.ts parallel "SaaS,entrepreneur,webdev" --queries "wish existed,frustrated"
```

## Cost

| Operation | Cost |
|-----------|------|
| Reddit fetching | Free |
| Quick analysis | Free |
| Claude analysis | ~$0.01/thread |
| 100 threads/day | ~$1/day |

## License

MIT

---

💰 *"There is a lot of MONEY in niche subreddits"*
