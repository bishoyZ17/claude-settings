# Academy Learning Path & Progress System

## Goal
Transform the open-world academy into a guided learning journey with progress tracking.

## User Decisions
- **Entry Point:** AI Conversation Fundamentals (foundation course)
- **Progression:** Skill tree - foundation unlocks 6 parallel courses
- **Auth:** Required for full progress tracking

---

## The Learning Journey

```
┌─────────────────────────────────────────────────┐
│      AI Conversation Fundamentals (6 modules)   │
│              "Start Here" - Foundation          │
└─────────────────────┬───────────────────────────┘
                      │ Complete to unlock
                      ▼
┌────────┬────────┬────────┬────────┬────────┬────────┐
│AI for  │AI at   │AI      │Private │Claude  │Prompt  │
│Leaders │Scale   │Partner │AI      │for KW  │Eng     │
│(8)     │(8)     │(8)     │(8)     │(10)    │(9)     │
└────────┴────────┴────────┴────────┴────────┴────────┘
              6 courses available in parallel
              Total: 57 modules across 7 courses
```

### Recommended Path (Individual-First)

For users who want guidance, suggest this order:

| Step | Course | Focus |
|------|--------|-------|
| 1 | AI Conversation Fundamentals | Foundation (required) |
| 2 | AI Partner Mastery | Day-to-day AI collaboration |
| 3 | Prompt Engineering for Creators | Better prompts & outputs |
| 4 | Claude for Knowledge Workers | Deep workflow mastery |
| 5 | AI for Leaders | Organizational strategy |
| 6 | AI at Scale | Team adoption |
| 7 | Private AI | Security & compliance |

**UI Treatment:** Show "Recommended Next" badge on the next course in sequence. Users can still take any unlocked course.

---

## Implementation Phases

### Phase 1: Database Schema
**Create Supabase migration for `course_progress` table:**

```sql
CREATE TABLE course_progress (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,
  course_slug TEXT NOT NULL,
  module_slug TEXT NOT NULL,
  completed_at TIMESTAMPTZ DEFAULT now(),
  UNIQUE(user_id, course_slug, module_slug)
);

-- RLS: Users can only access their own progress
ALTER TABLE course_progress ENABLE ROW LEVEL SECURITY;
CREATE POLICY "Users can read own progress" ON course_progress FOR SELECT USING (auth.uid() = user_id);
CREATE POLICY "Users can insert own progress" ON course_progress FOR INSERT WITH CHECK (auth.uid() = user_id);
```

**Files to create:**
- `lib/courses/config.ts` - Course definitions with slugs, titles, module counts
- `lib/courses/types.ts` - TypeScript types

---

### Phase 2: API Routes

| Route | Method | Purpose |
|-------|--------|---------|
| `/api/progress` | GET | Fetch user's progress + stats |
| `/api/progress/complete` | POST | Mark module complete |
| `/api/progress/resume` | GET | Find next uncompleted module |

**Files to create:**
- `app/api/progress/route.ts`
- `app/api/progress/complete/route.ts`
- `app/api/progress/resume/route.ts`

---

### Phase 3: React Hooks

| Hook | Purpose |
|------|---------|
| `useProgress()` | Fetch progress, provide markComplete function, calculate stats |
| `useFoundationGate()` | Check if foundation complete, return lock state |

**Files to create:**
- `hooks/useProgress.ts`
- `hooks/useFoundationGate.ts`

---

### Phase 4: UI Components

| Component | Purpose |
|-----------|---------|
| `LearningRoadmap` | Visual tree showing foundation → 6 branches |
| `AcademyProgressBar` | Global "X/57 modules" progress indicator |
| `ModuleComplete` | Bottom-of-module completion trigger |
| `ResumeButton` | "Continue where you left off" CTA |
| `CourseProgressCard` | Course card with progress bar + lock state |
| `FoundationGate` | Wrapper that blocks access until foundation done |

**Files to create in `components/progress/`:**
- `LearningRoadmap.tsx`
- `AcademyProgressBar.tsx`
- `ModuleComplete.tsx`
- `ResumeButton.tsx`
- `CourseProgressCard.tsx`
- `FoundationGate.tsx`

---

### Phase 5: Page Integration

**Update academy landing page (`app/academy/page.tsx`):**
- Add LearningRoadmap hero section
- Add AcademyProgressBar
- Add ResumeButton for logged-in users
- Replace static course cards with CourseProgressCard

**Update course landing pages (6 parallel courses):**
- Wrap each with FoundationGate
- Show module completion checkmarks

**Update all 57 module pages:**
- Add ModuleComplete component at bottom
- Auto-mark complete when reaching end or clicking "Next"

---

## Files to Modify

### Academy Pages
- `/app/academy/page.tsx` - Main landing with roadmap

### Course Landing Pages (add FoundationGate)
- `/app/academy/ai-for-leaders/page.tsx`
- `/app/academy/ai-at-scale/page.tsx`
- `/app/academy/ai-partner-mastery/page.tsx`
- `/app/academy/private-ai/page.tsx`
- `/app/courses/claude-for-knowledge-workers/page.tsx`
- `/app/academy/prompt-engineering-creators/page.tsx`

### Module Pages (add ModuleComplete - 57 total)
- Foundation: `/app/courses/ai-conversation-fundamentals/module-{1-6}/page.tsx`
- And all other module pages...

---

## Execution Strategy

**Recommended: Build incrementally, verify each phase**

1. **Database first** - Create migration, generate types
2. **API routes** - Build and test with curl
3. **Hooks** - Connect frontend to API
4. **Components** - Build visual elements
5. **Academy page** - Integrate roadmap + progress
6. **Foundation course** - Add ModuleComplete to 6 modules
7. **Gate parallel courses** - Wrap with FoundationGate
8. **Remaining modules** - Add ModuleComplete to 51 modules

---

## Agent Assignments for Execution

| Phase | Agent | Parallelizable |
|-------|-------|----------------|
| 1. Database | Supabase MCP | No |
| 2. API Routes | fullstack-developer | Yes (3 routes) |
| 3. Hooks | frontend-developer | Yes |
| 4. Components | frontend-developer (x2) | Yes |
| 5. Academy Page | frontend-developer | No |
| 6-8. Module Updates | frontend-developer (x4) | Yes |

---

## Success Criteria

- [ ] Users can sign in and see "Start Here" on foundation course
- [ ] Completing foundation unlocks 6 parallel courses
- [ ] Progress persists across sessions
- [ ] "Continue where you left off" shows correct next module
- [ ] Academy page shows overall X/57 progress
- [ ] Visual roadmap displays correct completion state
