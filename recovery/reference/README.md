# Visual reference for SkateStopper.ca

Open [the gallery](index.html) directly from disk. Choose English or Français and select any desktop or phone image. The viewer opens the full screenshot. Switch device without leaving the page, choose Actual size to inspect at 1×, or choose Image to open the WebP file. Search matches either language's page title and path.

The library contains **100 screenshots** from the December 16, 2026 archive. There are 19 content examples, an error page and five interaction states, each captured in English and French at two widths. The full-page examples span all ten core page types, a product, an industry, a specialty guide, an article, a province, a territory with no listed cities, a city and both city-topic layouts. The five interaction examples show the open navigation, homepage surface choice, preselected product, expanded FAQ and required-field feedback.

## Comparing a rebuild

1. Start with the [English desktop homepage](images/home-en-desktop.webp) and [French mobile homepage](images/home-fr-mobile.webp). Compare the header, photo crop, headline line breaks, red highlights, surface selector and contact block.
2. Check the longer [French product page](images/product-fr-mobile.webp), [city list](images/cities-en-desktop.webp), [local industry](images/local-industry-fr-mobile.webp) and [winter article](images/article-en-mobile.webp). Watch the footer, tabular data and long words on narrow screens.
3. Compare the [selected surface](images/picker-en-desktop.webp), [open mobile menu](images/menu-fr-mobile.webp), [quote selection](images/preset-fr-desktop.webp), [answer panel](images/expanded-en-mobile.webp) and [empty-form feedback](images/validation-fr-mobile.webp). These show client-side states only. No lead was sent.

Chrome 159 rendered the [archived preview](../../tools/preview.py) with external traffic blocked, a UTC browser clock, Canadian English or French and one image pixel per CSS pixel. The original page examples use 1,440 × 1,000 and 390 × 844 viewports, with eager image decoding and settled animations. The 80 page screenshots extend to the full document height. The 20 interaction screenshots capture a single viewport. Use the original graphics and fonts for production work. The screenshots use lossy WebP compression and serve as visual comparisons.

**Two details affect comparisons.** The offline preview allows the winter article table to scroll below 640 pixels wide. The archived stylesheet retains the original rule set. The [French 404 route](images/error-fr-desktop.webp) shows an English message in a minimal layout. The [English 404](images/error-en-desktop.webp) includes the site navigation. These screenshots preserve the observed difference.

## Layout and type

The [main stylesheet](../../site/_next/static/chunks/0qokw2g8qw2qt.css) and [quote picker stylesheet](../../site/_next/static/chunks/0w8d4_7yo653i.css) supply the styles. Keep the relative paths to [all 12 font files](../../site/_next/static/media/). Inter supplies body copy, labels and controls at weights 300 through 800 in steps of 100. Oswald supplies the display lettering in weights 500, 600 and 700. The preloaded Latin subsets are [Inter](../../site/_next/static/media/83afe278b6a6bb3c-s.p.0q-301v4kxxnr.woff2) and [Oswald](../../site/_next/static/media/6ad1cda2f16975ee-s.p.0t8o_f0a-dk8w.woff2).

| Element | Desktop at 1,440 px | Mobile at 390 px |
| --- | --- | --- |
| Fixed header | 72 px tall, 32 px side padding | 72 px tall, 20 px side padding |
| Homepage content | 1,320 px centred container with 48 px side padding | 24 px side padding, 342 px usable |
| Homepage headline | Oswald 700, 64 px with 67.2 px line height | Oswald 700, 30 px with 31.5 px line height |
| Homepage introduction | Inter 400, 15 px with 24.75 px line height, 440 px wide | Same size, 342 px wide |
| Surface picker | 380 px wide beside the headline | 342 px wide below the actions |
| Surface options and Continue | Minimum height 44 px, 4 px corners | Same controls with wrapping enabled |

At a 16 px root font size, responsive utilities switch at 640, 768, 1,024, 1,280 and 1,536 pixels. At 1,024 pixels, navigation expands and the hero changes to side-by-side columns. The picker starts at 340 pixels in that layout and grows to 380 pixels at 1,280. Allow the hero to grow with the text. On desktop the English hero ends at 692 pixels and the French hero at about 895 pixels.

- **Wordmark.** The [homepage header](../../site/index.html) contains a 36 × 36 inline SVG. Two square-ended, 6 px diagonals connect coordinates 6 and 30. The descending stroke is white and the ascending stroke is red. The 20 px Oswald wordmark uses red for STOPPER. The 8.5 px Inter caption below it has 0.22 em letter spacing. The [favicon](../../site/favicon.svg) is a separate asset.
- **Hero.** The [source photograph](../../site/images/hero/hero.webp) fills the frame with a centred crop. A desktop gradient uses RGB 5, 6, 8 at opacities 0.95, 0.92, 0.55, 0.15 and 0 at 0%, 28%, 48%, 65% and 80% of the width. The phone overlay uses uniform 0.78 opacity.
- **Labels and actions.** Display headlines are uppercase with −0.01 em tracking. Section labels use Inter 600 at 12 px, 0.14 em tracking and a 32 × 2 px red rule. Standard buttons use Inter 700 at 13 px, 0.08 em tracking, 48 px height and 4 px corners. The header quote action is a 44 px pill.

## Colour references

Use the CSS variables below to match the rendered site. The marketing configuration also contains a separate brand palette.

| CSS properties | Value |
| --- | --- |
| `--bg`, `--surface`, `--text-on-dark` | `#ffffff` |
| `--bg-dark`, `--primary`, `--text` | `#0a0b0d` |
| `--bg-deep`, `--primary-dark` | `#050608` |
| `--bg-light`, `--bg-section` | `#efefef` |
| `--surface-dark` | `#111214` |
| `--primary-light` | `#1a1b1d` |
| `--accent` | `#c8102e` |
| `--accent-hover` | `#a30d26` |
| `--accent-dark` | `#8e0b20` |
| `--accent-light` | `#e11c36` |
| `--text-light` | `#5a5a5c` |
| `--text-muted-on-dark` | `#9a9a9c` |
| `--border-faint` | `#1f2022` |
| `--border-light` | `#e2e2e4` |

## Machine-readable measurements

[measurements.json](measurements.json) contains all 20 CSS colour variables and an entry for every image, with its requested route, page title, locale, HTTP status, viewport, scroll position, file dimensions and SHA-256 hash. Each element record describes the first matching CSS selector. The `box` array gives x, y, width and height in CSS pixels relative to the viewport at capture time. Negative y positions occur above the scroll position. Zero-sized boxes may identify controls hidden at that breakpoint. Computed font, weight, line height, letter spacing and colours are included where the element exists.
