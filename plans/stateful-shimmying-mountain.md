# Eddie Belaval Resume Website - Implementation Plan

## Project Overview
A standalone Next.js 14 resume webpage showcasing Eddie's career evolution from **Cinematographer → Story Producer → Tech Builder**, with a "Miami Sunrise" visual theme featuring rich animations and light reflection effects.

## Visual Theme: Miami Sunrise
- Inspired by early morning Miami light (6-7 AM at the beach)
- Colors: Soft golds, coral, pink, ethereal whites, aqua accents
- Effects: Dappled light rays, floating bokeh orbs, animated gradients
- Feeling: Warm, hopeful, ethereal, organic

## Career Narrative (from 2019 Resume + Current Work)
| Phase | Focus | Highlights |
|-------|-------|------------|
| **The Eye** | Cinematography | FAA Drone Pilot, Local 600 Union, MTV/A&E/TLC |
| **The Story** | Story Production | 90 Day Fiance (2019-2021), narrative construction |
| **The Build** | Tech Building | ID8Labs, tools for creators |

---

## Implementation Sequence

### Phase 0: Generate Hero Image (Playwright MCP)
0. Use Playwright to navigate to Leonardo.ai (or similar)
1. Generate image: "Abstract dappled light through palm fronds at Miami sunrise, soft coral/peach/gold bokeh on water, ethereal dreamy, horizontal landscape, web background optimized"
2. Download and save to project `/public/images/hero-bg.jpg`

### Phase 1: Project Foundation
1. Create Next.js 14 project: `npx create-next-app@latest eddie-resume --typescript --tailwind --app`
2. Configure Tailwind with Miami Sunrise color palette
3. Set up fonts: Montserrat (headings), Inter (body), Crimson Text (accents)
4. Install dependencies: `framer-motion`, `clsx`, `tailwind-merge`, `lucide-react`
5. Create base components: Container, motion exports

### Phase 2: Background Effects (The Light)
6. `SunriseGradient.tsx` - Animated gradient background (30s breathing animation)
7. `LightRays.tsx` - Diagonal dappled light overlay with subtle movement
8. `ReflectionOrbs.tsx` - Floating bokeh lights (coral, gold, pink)
9. `ScrollReveal.tsx` - Reusable scroll-triggered animation wrapper

### Phase 3: Content Sections (The Story)
10. **Hero** (100vh) - Name reveal, title rotation (3 phases), scroll indicator
11. **Evolution** - Parallax timeline with 3 career chapters
12. **Credits** - Staggered card reveals for TV/Film/Commercial work
13. **Skills** - Badge animations for certifications and technical skills
14. **Brands** - Subtle logo fade-ins (GE, Honda, Revlon, etc.)
15. **Current Work** - ID8Labs showcase
16. **Contact** - Miami location, social links with glow hovers

### Phase 4: Polish & Ship
17. Fine-tune animation timings and easing curves
18. Add hover micro-interactions
19. Responsive design (mobile-first)
20. Accessibility: reduced motion support
21. SEO metadata
22. Deploy to Vercel

---

## Project Structure
```
eddie-resume/
├── app/
│   ├── layout.tsx
│   ├── page.tsx
│   └── globals.css
├── components/
│   ├── backgrounds/
│   │   ├── SunriseGradient.tsx
│   │   ├── LightRays.tsx
│   │   └── ReflectionOrbs.tsx
│   ├── sections/
│   │   ├── Hero.tsx
│   │   ├── Evolution.tsx
│   │   ├── Credits.tsx
│   │   ├── Skills.tsx
│   │   ├── CurrentWork.tsx
│   │   └── Contact.tsx
│   ├── ui/
│   │   ├── ScrollReveal.tsx
│   │   ├── GlowCard.tsx
│   │   └── TimelineItem.tsx
│   └── motion/
│       └── index.tsx
├── lib/
│   ├── constants.ts (resume data)
│   └── utils.ts
└── tailwind.config.ts
```

---

## Color Palette
```
Sunrise Core:
- coral: #FF6B6B
- peach: #FFA07A
- gold: #FFD93D
- pink: #FFB5C2

Ethereal:
- white: #FFF8F0
- cream: #FFFAF5
- blush: #FFE4E1

Miami Accents:
- aqua: #7FDBDA
- sky: #B8E4F0

Text:
- primary: #3D3231 (warm charcoal)
- secondary: #6B5B5A
```

---

## Key Animation Patterns

### Scroll Reveals
```tsx
whileInView={{ opacity: 1, y: 0 }}
initial={{ opacity: 0, y: 40 }}
transition={{ duration: 0.6, ease: [0.22, 1, 0.36, 1] }}
```

### Parallax (useScroll + useTransform)
```tsx
const { scrollYProgress } = useScroll({ target: ref });
const y = useTransform(scrollYProgress, [0, 1], [-50, 50]);
```

### Title Rotation (AnimatePresence)
Cycle: "Cinematographer" → "Story Producer" → "Tech Builder"

### Glow Effects
```css
box-shadow: 0 0 30px rgba(255, 160, 122, 0.4);
```

---

## Resume Data Source
- **Old resume**: `/Users/eddiebelaval/Documents/BUSINESS/EJB-CameraWorks/EJB CameraWorks/EJB-RES-2019.pdf`
- **Current info**: ejb.ventures about page + ID8Labs context

## Tech Stack
- Next.js 14 (App Router)
- TypeScript
- Tailwind CSS 4
- Framer Motion 12
- Lucide Icons

## Agent Assignments
| Task | Agent/Tool |
|------|------------|
| Project setup | Bash |
| UI components | ui-builder skill |
| Animations | Framer Motion |
| Verification | Playwright MCP |
| Final review | code-reviewer agent |
