# Tension candidates

Pairs of lines from different sources on the same concept where one prescribes and the other prohibits, with shared vocabulary. These are candidates found by pattern, not verdicts: read both, decide whether they truly disagree, and if so decide which rule holds.

## 1. forms

- **impeccable:** - **Material type scale.** Display, Headline, Title, Body, Label roles (large/medium/small each). Map text to roles; never hand-pick sizes per screen.
- **uiux:** - `text-styles-system` - Use platform type system: iOS 11 Dynamic Type styles / Material 5 type roles (display, headline, title, body, label) (HIG, MD)
- shared terms: body, display, headline, label, material, roles

## 2. layout-composition

- **interface-design:** - **Only animate `transform` and `opacity`** (GPU-composited). Animating width/height/margin/padding triggers layout + paint and drops frames. Never `transition: all` — name exact properties.
- **emil:** - **Prefer `transform` and `opacity`; `clip-path` and measured height (accordions) are the documented exceptions.** `width`/`height`/`margin`/`padding`/`top`/`left` trigger layout + paint + composite.
- shared terms: height, layout, margin, opacity, padding, paint

## 3. layout-composition

- **interface-design:** - **Only animate `transform` and `opacity`** (GPU-composited). Animating width/height/margin/padding triggers layout + paint and drops frames. Never `transition: all` — name exact properties.
- **emil:** - **Prefer `transform` and `opacity`** — they skip layout/paint and run on the GPU; `clip-path` and measured height (accordions) are the documented exceptions. `padding`/`margin`/`height`/`width`/`top`/`left` trigger all three rendering steps.
- shared terms: height, layout, margin, opacity, padding, paint

## 4. spacing-density

- **interface-design:** - **Only animate `transform` and `opacity`** (GPU-composited). Animating width/height/margin/padding triggers layout + paint and drops frames. Never `transition: all` — name exact properties.
- **emil:** 7. **GPU-only properties.** Prefer `transform` and `opacity`; `clip-path` and measured height (accordions) are the documented exceptions. Animating `width`/`height`/`margin`/`padding`/`top`/`left` (or Motion `x`/`y`/`scale` shorthands under load on versions before 14.2) is a performance finding.
- shared terms: animating, height, margin, opacity, padding, properties.

## 5. depth-shadow-border

- **interface-design:** - **Custom ease-out, never ease-in.** Built-in curves are too weak. Use `cubic-bezier(0.23, 1, 0.32, 1)` for entering/interactive; ease-in-out (`cubic-bezier(0.77, 0, 0.175, 1)`) for on-screen movement. `ease-in` delays the first frame — the moment the user is watching — and feels sluggish.
- **emil:** 3. **Responsive easing.** Entering/exiting elements use `ease-out` or a strong custom curve. `ease-in` on UI is a block — it delays the moment the user watches most. Built-in CSS easings are too weak; expect custom cubic-beziers. Exception: Sonner-style toasts use 400ms `ease`.
- shared terms: built-in, custom, delays, ease-in, ease-out, entering

## 6. motion-decision

- **emil:** Keyboard-initiated actions (command palettes, shortcuts, focus jumps) are a disqualifier, not a judgment call — repeated hundreds of times a day, animation makes them feel slow, delayed, and disconnected. Raycast has no open/close animation; that is the optimal experience.
- **interface-design:** - **Should it animate at all?** Actions repeated 100+×/day (keyboard shortcuts, command palette) get **no** animation — it makes them feel slow. Occasional surfaces (modals, drawers, toasts) get standard animation. Rare/first-run moments can add delight.
- shared terms: actions, animation, command, day, feel, makes

## 7. spacing-density

- **emil:** - **Tracking (letter-spacing) is size-specific — never one value for all sizes.** Large display text wants *negative* tracking (letters read too far apart as they grow); small text wants slightly *positive* tracking for legibility. A fixed `letter-spacing` is wrong somewhere. Tighten headings, leave body near `0`.
- **unslop:** - Letter spacing on Arabic is always 0. Any tracking, positive or negative, pulls the joined letters apart and breaks the word. This includes large display text.
- shared terms: apart, display, large, letters, negative, positive

## 8. reduced-motion

- **emil:** 8. **Accessibility.** `prefers-reduced-motion` is honored (gentler, not zero — keep opacity/color, drop movement). Hover animations are gated behind `@media (hover: hover) and (pointer: fine)`.
- **interface-design:** - **Respect `prefers-reduced-motion`** — keep opacity/color transitions, drop movement.
- shared terms: color, drop, keep, opacity, prefers-reduced-motion

## 9. color-strategy

- **emil:** | 100+ times/day (keyboard shortcuts, command palette toggle) | **No animation. Ever.** Stop here. |
- **interface-design:** - **Should it animate at all?** Actions repeated 100+×/day (keyboard shortcuts, command palette) get **no** animation — it makes them feel slow. Occasional surfaces (modals, drawers, toasts) get standard animation. Rare/first-run moments can add delight.
- shared terms: animation., command, day, keyboard, palette, shortcuts

## 10. motion-decision

- **emil:** **Never animate keyboard-initiated actions.** These actions are repeated hundreds of times daily. Animation makes them feel slow, delayed, and disconnected from the user's actions.
- **interface-design:** - **Should it animate at all?** Actions repeated 100+×/day (keyboard shortcuts, command palette) get **no** animation — it makes them feel slow. Occasional surfaces (modals, drawers, toasts) get standard animation. Rare/first-run moments can add delight.
- shared terms: actions, animate, animation, feel, makes, repeated

## 11. spacing-density

- **taste:** only (a hover also changes colours) and never animates width, height, top, left, margin or padding.
- **emil:** - **Prefer `transform` and `opacity`; `clip-path` and measured height (accordions) are the documented exceptions.** `width`/`height`/`margin`/`padding`/`top`/`left` trigger layout + paint + composite.
- shared terms: height, left, margin, top, width

## 12. photographs-real

- **taste:** `assets/layout/hero-<id>.html` (never its nav, other sections, footer or credit line; every word
- **hallmark:** - **Credit every library photo:** one line in the footer marked `data-credits` (the word budget skips it), *Photographs:* then each printed credit, in the footer's small style. CC BY and CC BY-SA require it (76).
- shared terms: credit, every, footer, line, word

## 13. touch-mobile

- **emil:** - **44×44pt minimum touch target** (48dp Android). If the visual is smaller, add `hitSlop` — don't grow the visual.
- **uiux:** | **Touch target minimum** | Keep tap areas >=44x44pt (iOS) or >=48x48dp (Android), expand hit area when icon is smaller | Tiny tap targets or icon-only hit areas without padding |
- shared terms: android, minimum, smaller, target, touch

## 14. forms

- **impeccable:** - Labels on icons (not icon-only navigation)
- **uiux:** - `bottom-nav-limit` - Bottom navigation max 5 items; use labels with icons (Material Design)
- shared terms: icons, labels, navigation

## 15. dealt-moments

- **interface-design:** - **Custom ease-out, never ease-in.** Built-in curves are too weak. Use `cubic-bezier(0.23, 1, 0.32, 1)` for entering/interactive; ease-in-out (`cubic-bezier(0.77, 0, 0.175, 1)`) for on-screen movement. `ease-in` delays the first frame — the moment the user is watching — and feels sluggish.
- **emil:** **`ease-in` on UI is always a finding** — it starts slow, delaying the exact moment the user is watching. Built-in CSS easings are too weak for deliberate motion; plans should introduce strong custom curves (as tokens, matching repo conventions):
- shared terms: built-in, curves, custom, ease-in, moment, user

## 16. spacing-density

- **taste:** only (a hover also changes colours) and never animates width, height, top, left, margin or padding.
- **emil:** - **Prefer `transform` and `opacity`** — they skip layout/paint and run on the GPU; `clip-path` and measured height (accordions) are the documented exceptions. `padding`/`margin`/`height`/`width`/`top`/`left` trigger all three rendering steps.
- shared terms: height, left, margin, top, width

## 17. depth-shadow-border

- **impeccable:** - In dark mode, design surface elevation and contrast explicitly; do not invert the light theme mechanically.
- **uiux:** - `dark-mode-pairing` - Design light/dark variants together to keep brand, contrast, and style consistent
- shared terms: contrast, dark, design, light

## 18. states

- **hallmark:** | Disabled | Not interactive | Three channels together: `opacity: 0.55`, `cursor: not-allowed` and the native `disabled` attribute, or `aria-disabled="true"` where the control must stay focusable (39a) |
- **uiux:** - `disabled-states` - Disabled elements use reduced opacity (0.38–0.5) + cursor change + semantic attribute (MD)
- shared terms: attribute, cursor, disabled, opacity

## 19. touch-mobile

- **emil:** - **44×44pt minimum touch target** (48dp Android). If the visual is smaller, add `hitSlop` — don't grow the visual.
- **uiux:** | **Touch Target Minimum** | Use at least 44pt on iOS and 48dp on Android; expand the hit area when the visual icon is smaller. | Small icons without expanded tap area, or one unit reused across platforms. | Matches platform-specific target guidance. |
- shared terms: android, minimum, target, touch, visual

## 20. spacing-density

- **taste:** only (a hover also changes colours) and never animates width, height, top, left, margin or padding.
- **emil:** 7. **GPU-only properties.** Prefer `transform` and `opacity`; `clip-path` and measured height (accordions) are the documented exceptions. Animating `width`/`height`/`margin`/`padding`/`top`/`left` (or Motion `x`/`y`/`scale` shorthands under load on versions before 14.2) is a performance finding.
- shared terms: height, left, margin, top, width

## 21. depth-shadow-border

- **hallmark:** - **The frame is the theme's:** its radius, an inset outline of ink at 6 to 10% (`outline: 1px solid ...; outline-offset: -1px`), its texture if it has one. Never a border and a wide shadow together (F24).
- **taste:** - Place photographs are square-cornered, with no border, shadow, overlay or frame; product and service use one radius
- shared terms: border, frame, radius, shadow

## 22. accessibility

- **impeccable:** - In dark mode, design surface elevation and contrast explicitly; do not invert the light theme mechanically.
- **uiux:** | **State contrast parity** | Keep pressed/focused/disabled states equally distinguishable in light and dark themes | Defining interaction states for one theme only |
- shared terms: contrast, dark, light, theme

## 23. spacing-density

- **taste:** | `--bar` | 0, or `calc(64px + env(safe-area-inset-bottom))` with `nav.actionbar` under 640 | added to every bottom padding (the hero's only without script: the bar is never on the first screen); content is never cut to hide behind the bar |
- **uiux:** - `fixed-element-offset` - Fixed navbar/bottom bar must reserve safe padding for underlying content
- shared terms: bar, bottom, content, padding

## 24. layout-composition

- **impeccable:** - Avoid casual animation of layout-driving properties (`width`, `height`, `top`, `left`, margins)
- **emil:** - **Prefer `transform` and `opacity`; `clip-path` and measured height (accordions) are the documented exceptions.** `width`/`height`/`margin`/`padding`/`top`/`left` trigger layout + paint + composite.
- shared terms: height, left, top, width

## 25. easing-duration

- **taste:** 1.1 s, ease-out (`--m-ease-enter`), transform, scale and opacity only, once a visit, never again on
- **emil:** - **Press feedback**: `transform: scale(0.97)` on `:active` with `transition: transform 160ms var(--ease-out)`. Keep it subtle (0.95–0.98).
- shared terms: ease-out, scale, transform

