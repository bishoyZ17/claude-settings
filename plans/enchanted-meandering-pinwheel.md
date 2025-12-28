# Plan: Course Pricing Update + PWA Manifest + Social Launch Kit

## Summary
1. Update pricing from $197 → $99 with strikethrough (Founder's Launch Special)
2. Add PWA manifest for home screen installation
3. Create social media launch kit

---

## Task 1: Update Stripe Price (Backend)

**File:** `lib/stripe.ts` (line 34)

```typescript
// Change from:
price: 19700, // $197.00 in cents

// Change to:
price: 9900, // $99.00 in cents (Founder's Launch Special - was $197)
```

---

## Task 2: Update Landing Page Pricing Display

**File:** `app/courses/claude-for-knowledge-workers/page.tsx`

### 2a. Hero CTA Button (line 245)
```tsx
// Change from:
Get Full Course — $197

// Change to:
Get Full Course — $99
```

### 2b. Pricing Section Card (lines 508-522)
Add "Founder's Launch Special" badge and strikethrough pricing:

```tsx
{/* Add after "Full Access" badge */}
<div className="absolute top-0 left-0 bg-green-500 text-white text-xs font-mono uppercase tracking-wider px-3 py-1 rounded-br-lg">
  Save $98
</div>

{/* Update price display */}
<div className="mb-6">
  <span className="text-2xl text-[var(--text-tertiary)] line-through mr-2">$197</span>
  <span className="text-5xl font-bold text-id8-orange">$99</span>
  <span className="text-[var(--text-tertiary)] ml-2">one-time</span>
</div>
<p className="text-sm text-green-400 font-mono uppercase tracking-wider mb-4">
  Founder's Launch Special
</p>
```

---

## Task 3: Add PWA Manifest

### 3a. Create manifest file
**File:** `public/manifest.json` (NEW)

```json
{
  "name": "ID8Labs - Professional Tools for the AI Era",
  "short_name": "ID8Labs",
  "description": "Claude Code training and AI tools for knowledge workers",
  "start_url": "/",
  "display": "standalone",
  "background_color": "#0A0A0B",
  "theme_color": "#FF6B35",
  "icons": [
    { "src": "/icon-192.png", "sizes": "192x192", "type": "image/png" },
    { "src": "/icon-512.png", "sizes": "512x512", "type": "image/png" }
  ]
}
```

### 3b. Add manifest link to layout
**File:** `app/layout.tsx`

Add to `<head>`:
```tsx
<link rel="manifest" href="/manifest.json" />
<meta name="theme-color" content="#FF6B35" />
<link rel="apple-touch-icon" href="/icon-192.png" />
```

---

## Task 4: Social Media Launch Kit

**File:** `SOCIAL_LAUNCH_KIT.md` (NEW in repo root)

Contains ready-to-copy content:
- LinkedIn post (Authority Hook)
- X/Twitter thread starter
- Instagram/TikTok video hooks

---

## Files Summary

| File | Action | Lines |
|------|--------|-------|
| `lib/stripe.ts` | Edit | 34 |
| `app/courses/claude-for-knowledge-workers/page.tsx` | Edit | 245, 508-522 |
| `app/layout.tsx` | Edit | head section |
| `public/manifest.json` | Create | - |
| `SOCIAL_LAUNCH_KIT.md` | Create | - |

---

## Verification
- [ ] `lib/stripe.ts` shows `price: 9900`
- [ ] Landing page shows ~~$197~~ **$99** with "Founder's Launch Special"
- [ ] Hero button shows "$99"
- [ ] PWA manifest loads at `/manifest.json`
- [ ] Social kit ready in repo root
