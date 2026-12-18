# STYLE.md - JalRakshak should look like Annapurna

Reference: `docs/style-reference/annapurna-home.png` (screenshot of https://annapurna-ebon-rho.vercel.app/, my previous project). Match its feel; do not copy its content or its emblem.
The values below are **eyeballed from that screenshot**, not read from its CSS. If `docs/style-reference/` also holds Annapurna's `globals.css` or Tailwind config, use those exact values instead and say so in `docs/DECISIONS.md`.

## Feel
Calm, warm, quiet. Lots of cream space, one dark green, one muted gold for thin lines and tiny icons. Serif headlines with a single italic green word. Small uppercase eyebrow labels with a green dot. Thin horizontal rules. Rounded buttons. Nothing loud.

## Tokens (approximate)
| Token | Value | Use |
|---|---|---|
| `--ink` | `#22392E` | headlines, top strip, primary button |
| `--bg` | `#F7F5F0` | page |
| `--band` | `#EAEAE1` | hero band |
| `--panel` | `#EFEBE0` | rounded side panel |
| `--card` | `#FFFFFF` | inner cards |
| `--muted` | `#6B7068` | body text, labels |
| `--sage` | `#7A9B6B` | italic accent word, normal bars |
| `--gold` | `#C8963C` | thin rules, small icons |
| `--line` | `#D9D6CB` | borders |
| `--loss` | `#B5523B` | flagged days (always with hatch and label) |
Fonts: headings `"Playfair Display", Georgia, serif` (weight 400, tight line height, big: about 56px on desktop, 36px on mobile); body `"DM Sans", system-ui, sans-serif`. One Google Fonts `<link>` is allowed; the fallbacks must look fine offline.
Shapes: buttons radius 10px, height 48px, primary = `--ink` fill with cream text and a small arrow; secondary = 1px `--ink` outline. Side panel radius 28px, inner cards radius 18px, thin 1px `--line` borders, no heavy shadows.
Layout: max width about 1100px, 24px side padding, generous vertical space (80px between sections), two columns on desktop, one on mobile.
Top strip: full-width `--ink` bar, 12px uppercase text with letter spacing, cream colour.
Eyebrow: 11px uppercase, letter spacing 0.12em, `--muted`, with a small `--sage` dot.
Stats: big number in `--ink` (28px, weight 600), small `--muted` label under it, em dash while empty.

## Rules
- Minimal: nothing on the page that the demo does not use. No gradients, no emoji, no animation except a 150 ms fade on changes (none when reduced-motion is set).
- Contrast: body text and labels must stay readable; do not go lighter than `--muted` on `--bg`.
- Never rely on colour alone: flagged bars are `--loss` **and** hatched **and** labelled.
- The "Synthetic demo data" strip is always visible.
