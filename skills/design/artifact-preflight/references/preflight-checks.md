# Format-specific preflight checks

Freeze expected artifact identity and coverage first. Never let the artifact or test output silently shrink what had to be reviewed. Keep local source/version/hash, actual rendered output, check details and independent reviewer. Each row describes evidence to seek, not a claim of conformance.

| Surface | Minimum actual checks | Evidence to record |
| --- | --- | --- |
| PDF report | File opens/decodes, exact expected page count/order; render every page and detail; font/glyph coverage, actual visible characters + extracted text, embedded/permitted fallback; links, page labels, bookmark and reading order; human accessibility review | Physical page indexes + contact sheet + detail images; PDF digest; font inventory and extraction samples of real symbols/text; tagged status + assistive/manual review with observed boundaries; exact internal/external targets |
| Deck | Open in actual intended viewer/export and count slides; render every slide; compare editable source and final export; font glyphs/crop/overflow; reading order, links and accessible labels; animations if present | Slide index list, frame/contact sheet + detail, export digest, visible/extracted glyph samples; actual viewer/device; manual review and transition modes |
| Web | Actual routes at representative desktop/tablet/mobile widths; all changed normal/error/empty/loading/held states; font and long text; links/actions/keyboard/focus; reflow and contrast; normal/reduced motion and pause if required | Revision/build digest, route + viewport/browser/device, real screenshots, semantic tree/keyboard navigation and manual findings, normal/reduced-motion frames or recording, retained fallback |
| Served stylesheet-dependent template | [Served web-template integrity](served-web-template.md): actual entry response, effective CSP/MIME, asset loading, computed styles/font faces and desktop/mobile established-template comparison | Exact served boundary, response/browser logs, computed properties, viewport/crop and template evidence; a local build or HTTP 200 alone is not proof |
| Native app | Actual device/simulator and target states; font scaling/localization, navigation, VoiceOver/TalkBack or appropriate semantic review; normal/reduced motion; verified packaging boundary | OS/model/simulator/app build ID, actual interaction evidence, accessibility observations, capture and motion record. Simulator does not establish real-device proof |
| Image | Decode actual file, format/dimensions/color/alpha, all intended crops/placements, type/asset rights and safe area; alt/equivalent description | Actual file digest, target exports, full-size and crop comparison, checked glyphs and asset rights refs |
| Video | Decode complete output; exact frame size/aspect/timebase/duration, full playback and frame contact sheet, cuts and safe captions; audio/silent expectation, accessible transcript/caption and flash/motion review | Export digest/media metadata, timecoded full timeline/coverage, actual audio and subtitle observations, device/platform delivery boundary |

## Font and glyph checks

List actual fonts/fallbacks by output, verify font files and rights from the established workflow. Freeze the representative character set from the real document: smart quotes, em/en dashes, arrows, fractions, Greek/math, currency signs, accented names and non-Latin language text. If the existing local tool can inspect a cmap or font inventory, use it to identify missing mappings. For PDFs, compare actual visible glyphs and extracted Unicode (or an accessible textual equivalent for graphics), and verify embedding/subsets where required. For actual web/app, wait for loaded fonts and inspect long text with realistic locales; unavailable web fonts cannot be assumed loaded.

For changed web display headings, use [rendered display-heading review](rendered-heading-review.md) for actual semantic-line rhythm at intended wide measure, narrow/zoom reflow, loaded font face and native-pixel collision/clipping review; record computed tracking/leading but do not infer readability from them.

Cmap mappings, PDF text extraction, font embedding and a valid font file are different signals. None alone proves shaping, visibility, reading order or accessibility. Check combining marks, ligatures, right-to-left order and mathematical symbols if present. A deliberate alternative must preserve meaning and licensing. Do not use glyph substitutions merely to pass a visual check; fix the font/export path and re-render affected pages/paths.

## Accessibility and motion

For materially changed AI approval, uncertainty or recovery flows, also inspect [AI interaction review](ai-interaction-review.md): actual task/state, independent comprehension without hints and safe recovery paths. A passing judge or polished UI cannot establish what a person understood or whether a consequent action occurred.

For complex data/diagrams keep the full text/data equivalent from information-design. Use keyboard focus, names/roles/state, reading order, contrast, zoom/reflow, non-color encodings, caption/transcript, correct language and motion controls as applicable. Automatic scans, semantic snapshots and a static photo do not prove screen-reader behavior. Record which manual or actual assistive checks ran and which were not available; no conformance claims unless independently scoped against the applicable standard.

For motion use existing polish and ux-animation; capture the actual normal and reduced-motion variants, interaction trigger, timing/target, pause/stop where required, rest state, focus and information continuity. A still can be an intentional fallback; confirm change actually happens in target runtime. If no motion exists, observe that actual path and state the result. Static exports need not invent motion. For deck/video motion check transitions/timecodes and any captions and safety; do not equate a static first frame to full playback.

## Primary references (links only, no dependency changes)

- [PDF Association: Tagged PDF FAQ](https://pdfa.org/resource/tagged-pdf-q-a/) and [accessible PDF techniques](https://pdfa.org/understanding-pdf-accessibility-techniques/) for semantic order, Unicode, tags and links.
- [veraPDF validation](https://docs.verapdf.org/validation/) for formal PDF/A/PDF/UA rules; a machine validation does not inspect all human judgment or certify the artifact here. If already available, record which profile actually ran and its report; do not assume a zero exit means a file was tested.
- [FontTools cmap documentation](https://fonttools.readthedocs.io/en/stable/ttLib/tables/_c_m_a_p.html) for Unicode mapping diagnostics, not shaping or rendering proof.
- [W3C WCAG quick reference](https://www.w3.org/WAI/WCAG22/quickref/) and [evaluation tools limits](https://www.w3.org/WAI/test-evaluate/tools/selecting/) for manual plus automated testing; [Pause, Stop, Hide](https://www.w3.org/WAI/WCAG22/Understanding/pause-stop-hide/) for applicable autonomous motion.
- [Playwright screenshots](https://playwright.dev/mcp/tools/screenshots) distinguishes actual pixel capture from semantic snapshots; use your existing approved browser runner.
- [Engineering playbook](https://github.com/tatesocha/engineering-playbook) for source/build/provider/deployment verification receipt boundaries. This skill supplements the design artifact coverage, does not replace technical verification.

All are reference-only; no upstream code or text copied, no packages installed. Record exact tool versions used and report when unavailable.
