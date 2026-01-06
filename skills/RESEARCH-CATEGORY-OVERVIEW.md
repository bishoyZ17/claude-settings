# Research & Analysis Skills - Category Overview

**Category:** Research
**Total Skills:** 10
**Created:** 2026-01-06

## Skill Inventory

### 1. Market Research Analyst
**File:** `/claude-settings/skills/market-research-analyst/SKILL.md`
**Complexity:** Complex
**Description:** Comprehensive market analysis using web research, data synthesis, and competitive positioning

**Core Capabilities:**
- Market sizing (TAM/SAM/SOM)
- Competitive landscape mapping
- Customer segment analysis
- Market trend analysis
- Market entry strategy

**Triggers:** "market research", "analyze market", "TAM SAM SOM"

---

### 2. Competitive Intelligence
**File:** `/claude-settings/skills/competitive-intelligence/SKILL.md`
**Complexity:** Complex
**Description:** Deep competitive research and monitoring using OSINT techniques and automated tracking

**Core Capabilities:**
- Deep competitor profiling
- Product feature comparison
- Pricing intelligence
- Marketing strategy analysis
- Competitive monitoring & alerts

**Triggers:** "competitive intelligence", "competitor research", "track competition"

---

### 3. Data Analyzer
**File:** `/claude-settings/skills/data-analyzer/SKILL.md`
**Complexity:** Complex
**Description:** Advanced data analysis, pattern detection, and insight generation from structured and unstructured datasets

**Core Capabilities:**
- Exploratory data analysis (EDA)
- Pattern detection & trend analysis
- Statistical hypothesis testing
- Comparative analysis
- Insight synthesis & storytelling

**Triggers:** "analyze data", "data analysis", "find insights", "statistical analysis"

---

### 4. Literature Review
**File:** `/claude-settings/skills/literature-review/SKILL.md`
**Complexity:** Complex
**Description:** Academic research synthesis, paper analysis, and comprehensive literature reviews across disciplines

**Core Capabilities:**
- Comprehensive literature reviews
- Individual paper analysis
- Research gap identification
- Citation & impact analysis
- Evidence synthesis for decision-making

**Triggers:** "literature review", "research papers", "academic research", "synthesize research"

---

### 5. Trend Spotter
**File:** `/claude-settings/skills/trend-spotter/SKILL.md`
**Complexity:** Complex
**Description:** Identify emerging trends, weak signals, and future directions using multi-source analysis

**Core Capabilities:**
- Comprehensive trend identification
- Weak signal detection
- Trend lifecycle analysis
- Impact & implication mapping
- Continuous trend monitoring

**Triggers:** "spot trends", "emerging trends", "what's trending", "future trends"

---

### 6. Survey Analyzer
**File:** `/claude-settings/skills/survey-analyzer/SKILL.md`
**Complexity:** Complex
**Description:** Process and analyze survey data to extract insights, identify patterns, and generate recommendations

**Core Capabilities:**
- Comprehensive survey analysis
- Net Promoter Score (NPS) analysis
- Customer Satisfaction (CSAT) analysis
- Employee engagement surveys
- Open-ended response analysis

**Triggers:** "analyze survey", "survey results", "NPS analysis", "CSAT analysis"

---

### 7. Financial Analyst
**File:** `/claude-settings/skills/financial-analyst/SKILL.md`
**Complexity:** Complex
**Description:** Analyze financial data, build models, evaluate investments, and provide data-driven recommendations

**Core Capabilities:**
- Financial statement analysis
- Valuation analysis (DCF, comps, precedent transactions)
- Budget analysis & variance reporting
- Financial modeling & forecasting
- Investment analysis & due diligence

**Triggers:** "financial analysis", "analyze financials", "financial model", "valuation"

---

### 8. User Research
**File:** `/claude-settings/skills/user-research/SKILL.md`
**Complexity:** Complex
**Description:** Conduct qualitative user research, synthesize insights, and inform product decisions

**Core Capabilities:**
- User interview planning & analysis
- Usability testing
- Persona development
- Journey mapping
- Research synthesis & insight communication

**Triggers:** "user research", "user interview", "usability testing", "user insights"

---

### 9. SEO Analyst
**File:** `/claude-settings/skills/seo-analyst/SKILL.md`
**Complexity:** Complex
**Description:** Analyze SEO performance, conduct keyword research, audit technical SEO, and develop optimization strategies

**Core Capabilities:**
- Comprehensive SEO audit
- Keyword research & strategy
- Content optimization
- Competitor SEO analysis
- Local SEO optimization

**Triggers:** "seo analysis", "keyword research", "seo audit", "search optimization"

---

### 10. Industry Expert
**File:** `/claude-settings/skills/industry-expert/SKILL.md`
**Complexity:** Multi-Agent
**Description:** Deep domain research and expertise synthesis across industries

**Core Capabilities:**
- Comprehensive industry deep-dives
- Strategic question resolution
- Expert consultation simulation
- Thought leadership development
- Industry monitoring & intelligence

**Triggers:** "industry expert", "deep domain research", "industry analysis"

---

## Usage Patterns

### Standalone Skills
Each skill can be invoked independently for specific research needs:
- Need market sizing? → `market-research-analyst`
- Need competitor intel? → `competitive-intelligence`
- Need to analyze survey data? → `survey-analyzer`

### Orchestrated Research
The `industry-expert` skill orchestrates multiple research skills for comprehensive analysis:
- Calls `literature-review` for academic foundations
- Calls `market-research-analyst` for market data
- Calls `competitive-intelligence` for player analysis
- Calls `trend-spotter` for future outlook
- Synthesizes into expert-level insights

### Complementary Combinations
Skills work together for deeper insights:
- `market-research-analyst` + `competitive-intelligence` = Complete market landscape
- `user-research` + `survey-analyzer` = Qualitative + quantitative validation
- `data-analyzer` + `trend-spotter` = Pattern detection + trajectory forecasting
- `financial-analyst` + `market-research-analyst` = Market opportunity + financial viability

---

## MCP & Tool Integration

All research skills leverage available MCPs and tools:

### Firecrawl MCP
- Web scraping for research data
- Competitor website analysis
- Market research extraction
- Academic database scraping

### WebSearch
- Real-time information gathering
- News and media monitoring
- Trend detection
- Source discovery

### Supabase MCP
- Research data storage
- Knowledge base building
- Historical tracking
- Citation management

### GitHub MCP
- Research documentation
- Version control for reports
- Collaboration on findings
- Open source research projects

### Memory MCP
- Knowledge graph building
- Entity and relationship tracking
- Cross-study insights
- Long-term learning

---

## Research Methodology Standards

All skills adhere to rigorous research standards:

### Evidence-Based
- Cite all sources with URLs and dates
- Triangulate data across multiple sources
- State confidence levels explicitly
- Document assumptions and limitations

### Structured Analysis
- Apply established frameworks (Porter's Five Forces, SWOT, etc.)
- Use statistical rigor where applicable
- Follow peer-reviewed methodologies
- Maintain reproducibility

### Actionable Insights
- Focus on decision-relevant findings
- Provide specific recommendations
- Prioritize by impact and feasibility
- Include implementation guidance

### Continuous Improvement
- Update analysis as new data emerges
- Track prediction accuracy
- Refine models based on outcomes
- Learn from analytical errors

---

## Output Formats

### Executive Summaries
- Key findings (3-5 bullets)
- Critical insights
- Prioritized recommendations
- Next steps

### Detailed Reports
- Methodology documentation
- Comprehensive analysis
- Supporting data and visualizations
- Appendices with raw data

### Strategic Briefs
- Decision-focused format
- Options with trade-offs
- Risk assessment
- Implementation roadmap

### Ongoing Monitoring
- Daily/weekly digests
- Alert-based notifications
- Trend dashboards
- Quarterly deep-dives

---

## Skill Complexity Levels

### Complex (9 skills)
Most research skills are marked as "complex" because they:
- Require multi-step workflows
- Integrate multiple data sources
- Apply sophisticated frameworks
- Demand analytical rigor
- Produce comprehensive deliverables

### Multi-Agent (1 skill)
The `industry-expert` skill is "multi-agent" because it:
- Orchestrates other research skills
- Synthesizes across domains
- Maintains state across invocations
- Builds cumulative expertise
- Provides expert-level consultation

---

## Best Practices Across All Skills

1. **Start with objectives:** Define what decisions the research will inform
2. **Multi-source validation:** Never rely on a single source
3. **Document everything:** Methods, sources, assumptions, limitations
4. **Stay objective:** Seek disconfirming evidence, avoid bias
5. **Communicate clearly:** Tailor insights to audience expertise level
6. **Prioritize ruthlessly:** Focus on highest-impact findings
7. **Update regularly:** Research goes stale; refresh periodically
8. **Show your work:** Transparency builds trust
9. **Know your limits:** Acknowledge uncertainties and gaps
10. **Make it actionable:** Every insight should inform a decision

---

## Common Pitfalls to Avoid

- **Confirmation bias:** Only seeing evidence that supports existing beliefs
- **Analysis paralysis:** Waiting for perfect data instead of acting on good-enough insights
- **Cherry-picking data:** Selecting favorable data points and ignoring contradictions
- **Ignoring context:** Numbers without business/market context are meaningless
- **Outdated sources:** Using old data when fresh data is available
- **Over-extrapolation:** Assuming trends continue linearly forever
- **Correlation-causation confusion:** Assuming correlation implies causation
- **Poor sampling:** Making generalizations from unrepresentative samples
- **Ignoring qualitative:** Focusing only on numbers and ignoring stories
- **Not sharing insights:** Research that stays in a report doesn't drive decisions

---

## Skill Integration Map

```
                    ┌─────────────────────┐
                    │  Industry Expert    │
                    │   (Orchestrator)    │
                    └──────────┬──────────┘
                              │
           ┌──────────────────┼──────────────────┐
           │                  │                  │
    ┌──────▼──────┐   ┌──────▼──────┐   ┌──────▼──────┐
    │  Literature │   │   Market    │   │ Competitive │
    │   Review    │   │  Research   │   │Intelligence │
    └─────────────┘   └─────────────┘   └─────────────┘
           │                  │                  │
           └──────────────────┼──────────────────┘
                              │
                    ┌─────────▼──────────┐
                    │   Data Analyzer    │
                    │  (Quantitative)    │
                    └────────────────────┘
                              │
           ┌──────────────────┼──────────────────┐
           │                  │                  │
    ┌──────▼──────┐   ┌──────▼──────┐   ┌──────▼──────┐
    │   Survey    │   │  Financial  │   │    User     │
    │  Analyzer   │   │   Analyst   │   │  Research   │
    └─────────────┘   └─────────────┘   └─────────────┘
           │                  │                  │
           └──────────────────┼──────────────────┘
                              │
                    ┌─────────▼──────────┐
                    │   Trend Spotter    │
                    │   (Foresight)      │
                    └────────────────────┘
                              │
                    ┌─────────▼──────────┐
                    │    SEO Analyst     │
                    │  (Digital Intel)   │
                    └────────────────────┘
```

---

## Quick Start Guide

### For Market Research
1. Start with `market-research-analyst` for market sizing
2. Use `competitive-intelligence` for player analysis
3. Add `trend-spotter` for future outlook
4. Validate with `survey-analyzer` if you have customer data

### For Investment Analysis
1. Start with `financial-analyst` for valuation
2. Use `market-research-analyst` for market opportunity
3. Add `competitive-intelligence` for competitive position
4. Use `trend-spotter` for market trajectory

### For Product Development
1. Start with `user-research` for user needs
2. Use `survey-analyzer` for quantitative validation
3. Add `competitive-intelligence` for feature gaps
4. Use `trend-spotter` for future needs

### For Content Strategy
1. Start with `seo-analyst` for keyword research
2. Use `competitive-intelligence` for content gaps
3. Add `trend-spotter` for emerging topics
4. Use `survey-analyzer` for audience preferences

### For Strategic Planning
1. Start with `industry-expert` to orchestrate comprehensive research
2. It will automatically invoke relevant specialized skills
3. Receive synthesized insights with strategic recommendations

---

## Future Enhancements

Potential additions to the Research category:

- **Patent Analyst:** Patent landscape analysis and IP strategy
- **Regulatory Analyst:** Deep regulatory and compliance research
- **Technology Analyst:** Technology stack analysis and architecture research
- **People Analyst:** HR analytics and organizational research
- **Risk Analyst:** Risk assessment and scenario planning
- **Pricing Analyst:** Pricing strategy and elasticity research
- **Supply Chain Analyst:** Supply chain and operations research

---

**Created by:** ID8Labs
**Version:** 1.0.0
**Last Updated:** 2026-01-06
