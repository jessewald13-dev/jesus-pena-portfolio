# Jesus Pena Jr., Portfolio

A single-page portfolio site. Plain HTML, CSS and vanilla JavaScript, no build step,
no framework, no `node_modules`. Open `index.html` and it runs.

## Run it

Any static server works. From the repo root:

```bash
python3 -m http.server 8000
# then visit http://localhost:8000
```

Opening `index.html` straight off the filesystem also works, though a server is
closer to how it will behave when deployed.

## Deploy

The whole site is static files, so it drops onto GitHub Pages, Netlify, Vercel,
Cloudflare Pages or any bucket with no configuration. There is nothing to compile.
This copy deploys to GitHub Pages from the `claude/personal-portfolio-site-t1ntnj`
branch.

One step before each deploy:

```bash
python3 tools/hash-assets.py
```

The stylesheet and the script carry a content hash in their filenames, for example
`assets/css/site.78f3eee0.css`. With no build step there is otherwise no way to tell
a browser the stylesheet changed, and a returning visitor can get new HTML with a
cached old stylesheet, which looks worse than either version alone. Hashing the name
means the name changes whenever the bytes change, so there is no cached copy to
reuse. The script rehashes both files and rewrites the references in `index.html`.
It is idempotent, so running it when nothing changed does nothing.

Because the filenames move, edit the file the glob finds (`assets/css/site.*.css`)
rather than typing a path from memory, and run the script afterwards.

### The pre-push hook

Forgetting that step is the one way this breaks, so a hook catches it. Git does not
version `.git/hooks`, so enable it once per clone:

```bash
git config core.hooksPath .githooks
```

`.githooks/pre-push` runs `python3 tools/hash-assets.py --check`, which exits
non-zero when a filename no longer matches its contents, and the push stops with the
command to fix it. For a change you know does not touch those two files, `git push
--no-verify` goes around it. The same `--check` works in CI.

## Structure

```
index.html                       the whole page
assets/css/site.<hash>.css       design tokens, layout, components
assets/js/site.<hash>.js         theme, nav, reel playback, carousels, lightbox
assets/fonts/                    Phosphor icon font, subset to the 20 glyphs used
assets/img/                      photography and design work, 13 MB
assets/video/                    8 reels at 720x1280, each with a poster frame, 34 MB
assets/jesus-pena-jr-resume.pdf  the source of truth for every number on the page
tools/hash-assets.py             content-hashes the css and js filenames
.githooks/pre-push               blocks a push when a hash is stale
```

Images ship in two sizes: `-sm` for tiles and thumbnails, full size for the lightbox.
The hero portrait, the two Featured Build screenshots and the photo in the FBLA
leadership entry use `srcset` to pick between them; everywhere else the tile loads the `-sm` file and
the lightbox loads the full one from `data-full`, since a tile and a full-screen view
are different images rather than two sizes of one. Everything below the hero is lazy
loaded, and the videos carry `preload="none"`, which keeps 34 MB of reels off the
initial load until someone scrolls to them.

The hero portrait is the one exception to the two-size rule. It is a WebP with an
alpha channel, cut out of the studio white so it floats on the navy hero instead of
sitting in a white box. WebP because the same cutout as PNG is 2.2 MB against 172 KB.
Its bottom is masked into a soft fade, since the studio frame crops him off flat and
a hard horizontal edge under a floating figure reads as an amputation.

## Page structure

Hero, then Marketing, Build, Experience, Leadership, About, Gallery, Contact. Nav
labels match section titles, and every section has an anchor and a nav link.

Marketing is the centerpiece, roughly half the page, and it is organized by client
rather than by format: TxDOT Pharr District, JDG Jewelers, FBLA Collegiate National,
UTRGV FBLA, UTRGV Student Government, with a jump nav across the five. Each block
carries a header, a one-line summary, the work, and then only the parts it has real
content for, so a client with design work but no numbers does not grow an empty
Results heading. JDG holds two sub-projects under one header, since the Golden Summer
Event was a Mission Ready internship and the Meta ad audit was a separate pro bono
engagement.

Every figure on the page traces to the resume PDF or to the brief. Nothing is
rounded up, estimated or inferred.

## Design notes

**Direction.** Navy and gold pulled from his own material, in a cool neutral
corporate-modern shell. The two brand constants are sampled rather than guessed:
`#07182a` is the navy behind the utrgvfbla.com hero, `#e1ac30` is the gold of its
Apply Now button. The SGA flyers land in the same family (`#103677` navy,
`#eeb157` gold).

**Where gold can live.** Gold is a dark-surface color in this brand, and not by
accident: measured against the source art, it sits on a dark surround 71% of the
time in the SGA flyer and 56% on the site. The maths agrees. `#e1ac30` on the page
neutral is under 2:1, too weak even for a hairline, let alone type. So gold appears
three ways, never as bright gold type on a light ground:

- on navy grounds, as `#e1ac30`, where it runs 8.6:1
- as a fill, in the one primary button treatment, brand gold with navy type on it
- on light grounds as type, in a deepened cut `#915c0c`, the most chromatic value
  at that hue that still clears AA against the page, the tinted band and the white
  cards

`--accent` resolves to whichever of those the current surface calls for, so
components do not need to know which ground they are sitting on.

**Navy grounds.** The masthead, the hero, the Featured Build block and the lightbox
run navy in both themes. They redeclare the surface tokens locally, so every
component inside them re-themes with no per-component overrides. The lightbox earns
it: the artwork is where all the color on this site lives, and a pale scrim made it
read as another page rather than as a viewer.

**Type.** Geist carries every section header and all body copy. Newsreader is held
back to three jobs: the hero name, the masthead monogram, which is a mark rather
than text, and the pull quote in a testimonial. Geist Mono handles figures and
dates. Loaded from Google Fonts with `preconnect` and `display=swap`.

**Shell.** Cool neutral page (`#f4f6f9`), a deeper band (`#eaeef3`) and white cards.
One radius (`--r: 8px`) everywhere, buttons and media included. One spacing scale,
`--sp-section` / `--sp-block` / `--sp-card` / `--sp-row`, drives every vertical
rhythm decision rather than each section carrying its own clamp. Client blocks, work
timeline entries and leadership entries are all cards: thin border, shared radius,
low shadow. The timeline keeps a rail with a node per entry so the sequence still
reads as chronological; the node is a 9px box at the shared 8px radius, which
resolves to a circle rather than introducing a second radius. The rail comes off
below 700px, where it costs real width and stacked cards already read as a sequence.
The masthead is navy at every scroll position in both themes; only its shadow changes
on scroll, so it reads as fixed chrome rather than something that transforms under
you.

**Tokens.** Everything is CSS custom properties in `:root`. Light and dark are two
value sets of the same tokens, so there is no per-rule dark-mode branching. Dark
mode follows `prefers-color-scheme` until the visitor uses the toggle, which then
persists in `localStorage`. An inline script in `<head>` applies the stored choice
before first paint so there is no flash of the wrong palette.

**The work grid.** One client's reels and graphics sit in the same grid. The pieces
run from 1:1 to 9:16, so a single frame ratio would letterbox most of them; a square
spotlight in a 9:16 frame is more empty card than artwork. Every tile keeps its
native ratio at a shared column width.

The layout is masonry, CSS multicol rather than grid rows. With rows, every tile in
a row sat on the same baseline, so a short flyer beside a 9:16 reel left a column of
dead space under it until the next row began. Columns let the next piece move up into
the gap. The trade is that multicol reads top to bottom per column, so visual order is
not DOM order; that is fine for a contact sheet, and the lightbox still steps in DOM
order. Two columns on a phone, pinned rather than derived from column width, since
the card's inner width would otherwise fall under one column and stack into a single
very long strip.

**Motion.** Deliberately restrained, and every piece has a job: one reel plays at a
time and only while it is on screen, a multi-slide carousel stays one tile that
swipes, the nav reflects position, the lightbox is a state transition. There are no
scroll-triggered entrance animations, so content is present from first paint. There
is no `window` scroll listener anywhere; everything uses `IntersectionObserver` or
element-level scroll coalesced through `requestAnimationFrame`. All of it collapses
under `prefers-reduced-motion`, where no reel autoplays and tapping one still plays
it.

**Video.** Native `<video>` with a poster, muted, looping, `playsinline` and
`preload="none"`. An `IntersectionObserver` picks the most visible reel and plays
only that one, pausing and muting the rest, so scrolling never stacks audio or burns
battery on offscreen video. Tapping a reel, or its sound button, unmutes that one and
mutes the others.

**Accessibility.** Skip link, visible focus rings, a real focus trap plus `Escape`
and arrow-key handling in the lightbox, `aria-expanded` on the mobile menu,
descriptive alt text on every image and an `aria-label` on every reel, and text that
clears WCAG AA in both themes. The contrast is verified against the rendered DOM,
compositing each text node against its real effective background rather than against
the token it was given.
