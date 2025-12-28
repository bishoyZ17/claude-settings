# AI Conversation Fundamentals - Implementation Plan

## Quick Summary

| Aspect | Detail |
|--------|--------|
| **URL** | `/courses/ai-conversation-fundamentals` |
| **Type** | Free lead magnet (written content only) |
| **Structure** | Landing page + 6 module pages |
| **Email Capture** | Landing page + Module 6 (no gating) |
| **Progress** | Visual progress bar on all modules |
| **Visibility** | Services page + Header + Footer |
| **Files to Create** | 8 total (1 component + 7 pages) |

### Agent Assignments

| Phase | Primary Agent | Support |
|-------|---------------|---------|
| **Build** | `nextjs-senior-dev` | `frontend-developer` |
| **Integration** | `frontend-developer` | - |
| **QA** | `pr-review-toolkit:code-reviewer` | Playwright MCP |
| **Orchestration** | **Claude Primary** | Watch → Verify → Fix → Clear |

### Key MCPs & Skills
- **Playwright MCP** - Visual verification, link testing, responsive checks
- `/nextjs-project-manager` - Routing guidance
- `/test` - E2E test execution
- `/commit` - Final commit when passing

---

## Overview
Free lead magnet course teaching mental models for effective AI collaboration. Creates natural funnel to paid offerings.

**URL:** `/courses/ai-conversation-fundamentals`
**Runtime:** ~45-60 minutes
**Status:** Written content course (no video/audio assets needed)

---

## Project Context

**Project Location:** `/Users/eddiebelaval/Development/id8labs`
**Framework:** Next.js 14+ App Router, TypeScript, Tailwind CSS
**Reference Course:** `/app/courses/claude-for-knowledge-workers/`

---

## Implementation Structure

### Files to Create

```
/app/courses/ai-conversation-fundamentals/
├── page.tsx                    # Landing page
├── module-1/page.tsx           # The Mental Model Shift
├── module-2/page.tsx           # The Core Toolkit
├── module-3/page.tsx           # The Iteration Loop
├── module-4/page.tsx           # The Attention Budget
├── module-5/page.tsx           # Putting It Together
└── module-6/page.tsx           # What's Next (CTAs)
```

### No PurchaseGate Needed
This is a **free course** - no gating required on any module.

---

## Page Specifications

### 1. Landing Page (`page.tsx`)

**Sections:**
1. Hero - Headline, subhead, "What you'll learn" bullets, Start CTA
2. The Problem - Why AI interactions are inconsistent
3. Course Preview - 6 modules with time estimates
4. Instructor credibility (brief)
5. Final CTA - Start the course

**Key Components:**
- EmailCapture component (optional - for notification signups)
- Navigation to Module 1

**CTAs:**
- Primary: "Start the Course" → `/courses/ai-conversation-fundamentals/module-1`

---

### 2. Module Pages (Modules 1-6)

**Shared Structure:**
1. Back link → Landing page
2. Module badge (number + time estimate)
3. Title + intro paragraph
4. Content sections (markdown-style with styling)
5. "Try This" exercise callout box
6. Module navigation (prev/next)

**Content Display Needs:**
- Tables (comparison tables in modules 1, 2, 3, 4)
- Before/After code blocks (prompt comparisons)
- Bulleted lists with icons
- Callout boxes for exercises
- Inline examples with styling

**No media players needed** - this is written content only.

---

### 3. Module 6 Specifics (What's Next)

**Special CTAs:**
1. "Try Module 0 Free" → `/courses/claude-for-knowledge-workers/module-0`
2. "Get Full Course — $197" → `/courses/claude-for-knowledge-workers`
3. "View Services" → `/services`

---

## Component Patterns

### Prompt Comparison Component
```tsx
// Before/After prompt display
<div className="grid md:grid-cols-2 gap-4">
  <div className="card bg-red-500/10 border-red-500/20">
    <span className="badge badge-red">Before</span>
    <p>"Write me a bio"</p>
  </div>
  <div className="card bg-green-500/10 border-green-500/20">
    <span className="badge badge-green">After</span>
    <p>"Write a casual, first-person bio..."</p>
  </div>
</div>
```

### Table Styling
Use existing card styling with proper headers:
```tsx
<table className="w-full border-collapse">
  <thead>
    <tr className="border-b border-[var(--border)]">
      <th className="text-left p-4">Column</th>
    </tr>
  </thead>
  <tbody>
    <tr className="border-b border-[var(--border)]">
      <td className="p-4">Content</td>
    </tr>
  </tbody>
</table>
```

### Exercise Callout
```tsx
<div className="card bg-[var(--id8-orange)]/10 border-[var(--id8-orange)]/20">
  <h4 className="font-semibold text-[var(--id8-orange)]">Try This</h4>
  <p>Exercise content...</p>
</div>
```

---

## Navigation Pattern

### Module Navigation Component
```tsx
<nav className="flex justify-between gap-4 pt-12 border-t border-[var(--border)]">
  {prevModule && (
    <Link href={prevModule.href} className="btn btn-secondary">
      <ArrowLeftIcon /> Previous: {prevModule.title}
    </Link>
  )}
  {nextModule && (
    <Link href={nextModule.href} className="btn btn-primary ml-auto">
      Next: {nextModule.title} <ArrowRightIcon />
    </Link>
  )}
</nav>
```

### Progress Bar Component (New)
```tsx
// /components/CourseProgress.tsx
interface CourseProgressProps {
  currentModule: number;
  totalModules: number;
  courseTitle?: string;
}

// Visual: Orange fill bar with "Module X of Y" label
// Placed below back link, above module title
```

**Design:**
- Thin horizontal bar (4-6px height)
- Background: `var(--border)` or subtle gray
- Fill: `var(--id8-orange)`
- Width: `(currentModule / totalModules) * 100%`
- Text below: "Module X of 6" in muted color
- Rounded corners (matches design system)

---

## Integration Points

### 1. Services Page (`/app/services/page.tsx`)
Add prominent free course banner:
- Position near top (after hero, before paid services)
- Style: Highlighted card with "FREE" badge
- CTA: "Start Free Course →"
- Copy: Brief value prop from landing page

### 2. Header Navigation (`/components/Header.tsx`)
Add courses dropdown or link:
- If dropdown exists: Add "AI Conversation Fundamentals (Free)" alongside paid course
- If no dropdown: Consider adding one or linking directly

### 3. Footer (`/components/Footer.tsx`)
Add to footer links:
- Under "Courses" or "Resources" section
- Label: "Free: AI Fundamentals" or similar

### 4. Course Landing Page Cross-Links
In `/app/courses/claude-for-knowledge-workers/page.tsx`:
- Add subtle link: "New to AI? Start with our free fundamentals course"
- Position: Below hero or in FAQ section

---

## Metadata

**Each page needs:**
```tsx
export const metadata: Metadata = {
  title: 'Module X: Title | AI Conversation Fundamentals | ID8Labs',
  description: 'Meta description here',
}
```

**Landing page OG image:** Course title card with ID8Labs branding

---

## Implementation Order with Agent/Tool Assignments

### Phase 1: Core Course Build
**Agent:** `nextjs-senior-dev` (primary), `frontend-developer` (UI support)
**Skill:** `/nextjs-project-manager` for routing setup
**MCP:** Playwright for visual verification

| Task | Assigned | Tools |
|------|----------|-------|
| 1. CourseProgress component | `frontend-developer` | Write, Edit |
| 2. Landing page | `nextjs-senior-dev` | Write, Edit, Read |
| 3. Module 1 template | `nextjs-senior-dev` | Write, Edit |
| 4. Modules 2-5 content | `frontend-developer` (parallel) | Write, Edit |
| 5. Module 6 CTAs | `nextjs-senior-dev` | Write, Edit |

### Phase 2: Site Integration
**Agent:** `frontend-developer`
**MCP:** Playwright for navigation testing

| Task | Assigned | Tools |
|------|----------|-------|
| 6. Services page banner | `frontend-developer` | Edit |
| 7. Header navigation | `frontend-developer` | Edit |
| 8. Footer links | `frontend-developer` | Edit |
| 9. Paid course cross-link | `frontend-developer` | Edit |

### Phase 3: Verification & QA
**Agent:** `code-reviewer` (quality), `testing-suite:test-engineer` (E2E)
**MCP:** Playwright browser automation
**Skill:** `/test` for E2E execution

| Task | Assigned | Tools |
|------|----------|-------|
| 10. Mobile responsiveness | Playwright MCP | browser_snapshot, browser_resize |
| 11. Link verification | Playwright MCP | browser_navigate, browser_click |
| 12. Metadata/SEO check | `code-reviewer` | Read, WebFetch |
| 13. Code review | `pr-review-toolkit:code-reviewer` | All read tools |

### Phase 4: Orchestration (Claude Primary)
**Role:** Watch, verify, fix, clear

| Responsibility | Action |
|----------------|--------|
| **Watch** | Monitor agent outputs, check for errors |
| **Verify** | Run Playwright tests, check all routes respond |
| **Fix** | Address any issues flagged by reviewers |
| **Clear** | Mark tasks complete, create commit |

### Verification Checklist
- [ ] All 7 pages render without errors
- [ ] Progress bar shows correct state on each module
- [ ] Email capture submits successfully
- [ ] All navigation links work (header, footer, services)
- [ ] Module prev/next navigation functional
- [ ] Mobile responsive at 375px, 768px, 1024px
- [ ] All CTAs link to correct destinations
- [ ] `npm run build` passes
- [ ] `npm run typecheck` passes

---

## Design Decisions (Confirmed)

### Email Capture Strategy
**Decision:** Email capture on landing page + Module 6 finale
- EmailCapture component on landing page (before course preview)
- EmailCapture component in Module 6 (What's Next)
- No gating - users can proceed without subscribing
- Source tracking: `ai-conversation-fundamentals-landing` and `ai-conversation-fundamentals-module-6`

### Progress Indicator
**Decision:** Visual progress bar
- Horizontal progress bar component showing current module
- Display: "Module X of 6" with visual fill
- Reusable across all module pages

### Navigation Visibility
**Decision:** Full visibility (Services + Courses + Footer)
- Add to Services page as free resource banner
- Add to courses section/dropdown
- Add to footer links

### Page Structure
**Decision:** Separate pages per module (matches existing pattern)
- Better for analytics tracking
- Easier deep linking/sharing
- Consistent with existing course structure

---

## Estimated Effort

| Task | Complexity |
|------|------------|
| Landing page | Medium |
| Module template | Medium |
| Modules 1-6 content | Low (content provided) |
| Navigation component | Low |
| Services integration | Low |
| Testing | Low |

---

## Files to Reference During Implementation

1. `/Users/eddiebelaval/Development/id8labs/app/courses/claude-for-knowledge-workers/page.tsx` - Landing page template
2. `/Users/eddiebelaval/Development/id8labs/app/courses/claude-for-knowledge-workers/module-0/page.tsx` - Module template
3. `/Users/eddiebelaval/Development/id8labs/components/EmailCapture.tsx` - Email capture
4. `/Users/eddiebelaval/Development/id8labs/app/globals.css` - CSS utilities
