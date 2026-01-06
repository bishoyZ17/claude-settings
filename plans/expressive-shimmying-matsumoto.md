# DeepStack Security Fixes Implementation Plan

## Summary
Fix 11 security vulnerabilities across 4 PRs, using Upstash Redis for rate limiting.

---

## PR 1: CRITICAL - XSS Vulnerability Fix
**Branch:** `security/fix-xss-vulnerability`
**Effort:** 2-3 hours

### Tasks
1. Install DOMPurify: `npm install dompurify @types/dompurify`
2. Create `web/src/lib/utils/sanitize.ts` - sanitization utility
3. Create `web/src/lib/utils/url-validator.ts` - URL validation
4. Fix `web/src/components/journal/JournalList.tsx:239` - sanitize HTML
5. Fix `web/src/components/journal/JournalList.tsx:253` - validate URLs
6. Add tests for XSS payloads

### Files
- `web/package.json` - add dompurify
- `web/src/lib/utils/sanitize.ts` - CREATE
- `web/src/lib/utils/url-validator.ts` - CREATE  
- `web/src/components/journal/JournalList.tsx` - MODIFY
- `web/src/__tests__/unit/utils/sanitize.test.ts` - CREATE

---

## PR 2: HIGH - CORS & Next.js Update
**Branch:** `security/cors-and-deps`
**Effort:** 3-4 hours

### Tasks
1. Update `core/config.py:167` - change `["*"]` to env-based
2. Update `config/config.yaml:57` - explicit origins
3. Fix `core/api_server.py:245-253` - validate CORS config
4. Update Next.js: `npm install next@latest`
5. Run build and tests

### Files
- `core/config.py` - MODIFY line 167
- `config/config.yaml` - MODIFY line 57
- `core/api_server.py` - MODIFY lines 245-253
- `web/package.json` - update next
- `tests/unit/test_api_server.py` - add CORS tests

---

## PR 3: MEDIUM - Backend Hardening
**Branch:** `security/backend-hardening`
**Effort:** 4-5 hours

### Tasks
1. Fix MD5: `core/data/alphavantage_client.py:153`
   - Add `usedforsecurity=False`

2. Install Upstash: `npm install @upstash/ratelimit @upstash/redis`

3. Create `web/src/lib/rate-limit-upstash.ts`
   - Sliding window algorithm
   - Fallback to memory when not configured

4. Rename `rate-limit-server.ts` → `rate-limit-memory.ts`

5. Update `web/.env.example` with Upstash vars

### Files
- `core/data/alphavantage_client.py` - MODIFY line 153
- `web/src/lib/rate-limit-upstash.ts` - CREATE
- `web/src/lib/rate-limit-memory.ts` - RENAME
- `web/.env.example` - MODIFY

---

## PR 4: MEDIUM - Database Security
**Branch:** `security/database-hardening`
**Effort:** 3-4 hours

### Tasks
1. Create migration for function search paths (19 functions)
2. Create migration to move extensions to `extensions` schema
3. Test on Supabase branch before merging

### Files
- `supabase/migrations/YYYYMMDD_fix_function_search_paths.sql` - CREATE
- `supabase/migrations/YYYYMMDD_move_extensions.sql` - CREATE

---

## Implementation Order
1. PR 1 (XSS) → Critical, blocks nothing
2. PR 2 (CORS/Next.js) → High priority
3. PR 3 (Backend) → Requires Upstash account
4. PR 4 (Database) → Requires migration testing

---

## Verification Checklist
- [ ] All tests pass after each PR
- [ ] Manual XSS test with `<img src=x onerror=alert(1)>`
- [ ] CORS headers verified in browser DevTools
- [ ] Rate limiting works across instances
- [ ] Supabase advisor shows no warnings
