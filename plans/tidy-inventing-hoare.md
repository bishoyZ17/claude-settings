# Pause V1 - Stage 5 Feature Blocks Plan

## Decisions Locked
- **Invite Method:** Shareable links (no email service for V1)
- **Confirmation Limit:** 3 attempts max, then request speaker's own words
- **Safety Threshold:** 0.7 (conservative)

---

## Feature Blocks

### Block 1: Authentication & Profile Setup
**Files:**
- `src/app/(auth)/login/page.tsx` - Magic link login UI
- `src/app/api/auth/callback/route.ts` - Auth callback handler
- `src/middleware.ts` - Route protection
- `src/hooks/use-auth.ts` - Auth state hook

**Acceptance:** User signs in with magic link, profile auto-created

---

### Block 2: Session Creation & Shareable Invites
**Files:**
- `src/app/(app)/dashboard/page.tsx` - Session list dashboard
- `src/app/(app)/session/new/page.tsx` - Create session
- `src/app/(app)/session/[id]/page.tsx` - Session view
- `src/app/(app)/session/join/[id]/page.tsx` - Join via shared link
- `src/lib/session/actions.ts` - Server actions

**Acceptance:** Create session → Get shareable link → Partner joins via link

---

### Block 3: Onboarding & Consent Flow
**Files:**
- `src/components/onboarding/onboarding-flow.tsx` - 5-step wizard
- `src/components/onboarding/step-role.tsx` - "I'm a translator"
- `src/components/onboarding/step-process.tsx` - How it works
- `src/components/onboarding/step-consent.tsx` - Consent check
- `src/components/onboarding/step-arrival.tsx` - Arrival moment
- `src/components/onboarding/step-tempo.tsx` - Tempo setting

**Acceptance:** Non-skippable, both consent, session activates

---

### Block 4: Text Translation Loop (CORE)
**Files:**
- `src/lib/ai/translate.ts` - NVC extraction + Four Horsemen filter
- `src/lib/ai/prompts.ts` - Claude prompts
- `src/app/api/message/process/route.ts` - Process message
- `src/app/api/message/confirm/route.ts` - Confirm/adjust
- `src/components/session/message-input.tsx` - Text input
- `src/components/session/message-thread.tsx` - Message display
- `src/components/session/reflection-display.tsx` - "I hear you saying..."
- `src/components/session/confirmation-dialog.tsx` - Yes/Mostly/No (3 max)

**Acceptance:** Input → NVC extraction → Reflection → Confirm (≤3 tries) → Deliver

---

### Block 5: Safety Detection System
**Files:**
- `src/lib/safety/detector.ts` - Complete detection logic
- `src/lib/safety/prompts.ts` - Safety scanning prompts
- `src/app/api/safety/scan/route.ts` - Parallel safety scan
- `src/components/safety/safety-dialog.tsx` - Intervention UI
- `src/components/safety/resource-card.tsx` - Referral resources

**Thresholds:**
- 0.0-0.3: Monitor
- 0.3-0.6: Elevate
- 0.6-0.7: Check-in
- 0.7+: Immediate intervention (CONSERVATIVE)

**Acceptance:** Every message scanned, 0.7+ pauses session, shows resources

---

### Block 6: Voice Input Integration
**Files:**
- `src/lib/voice/recorder.ts` - Audio recording
- `src/lib/voice/deepgram.ts` - Deepgram STT
- `src/app/api/voice/transcribe/route.ts` - Transcription endpoint
- `src/components/session/voice-input.tsx` - Recording UI
- `src/components/session/transcription-editor.tsx` - Edit before process

**Acceptance:** Record → Transcribe (<500ms) → Edit → Same pipeline as text

---

## Build Order
1. Block 1 (Auth) - ~1 session
2. Block 2 (Sessions) - ~1 session
3. Block 3 + 4 in parallel - ~2 sessions
4. Block 5 (Safety) - ~1 session
5. Block 6 (Voice) - ~1 session

---

## Moat Data (Collected Throughout)
- `outcomes.reflection_attempts` - Extraction quality signal
- `outcomes.confirmed_first_try` - NVC accuracy metric
- `outcomes.session_completed` - Completion rate
- `outcomes.safety_triggered` - Safety system accuracy
- `outcomes.resolution_indicator` - User feedback

---

## Critical Paths
- Block 4 (Translation) is the core value - prioritize quality here
- Block 5 (Safety) is non-negotiable - must work before launch
- Blocks 1-2 are infrastructure - keep simple, don't over-engineer
