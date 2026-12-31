# Field planning: a worked Studio exercise

[Read the frozen brief and handoff](brief.md). Open [before](before.html) and [after](after.html) side by side in a local browser. The before treatment is a deliberately ordinary dashboard; the after treatment makes the outstanding operating decision, planning status and territory distribution the information hierarchy. Both preserve the same fictional figures and the same native disclosure. No real business, company data or external assets are used.

Both treatments were authored directly for this repository, not generated under a controlled model run. Model, token cost, sampled generation count and human preference are not measured. One authored example does not establish a causal effect of the skills.

## Actual browser captures

Fictional exercise; desktop and mobile full-page renders (not physical-device screenshots).

| Before | After |
| --- | --- |
| ![Desktop baseline](captures/before-1280.webp) | ![Desktop revised treatment](captures/after-1280.webp) |
| ![390px baseline, full page](captures/before-390.webp) | ![390px revised treatment, full page](captures/after-390.webp) |

**Verification status:** actual local Chromium 158.0.8127.0 rendering at four viewport widths (1280×900, 768×1024, 390×844 and 320×700), each with normal and reduced motion, for both treatments. All 16 cases and 320/320 checks passed: exact label/value associations, factual scope, keyboard/pointer disclosure and focus, reflow in closed/open states, bounded text contrast, and no remote requests or page errors. All 32 PNG captures were reproduced byte-for-byte across two passes; normal/reduced-motion pairs also matched. These four WebP images were encoded losslessly from the indicated PNGs, with pixel equality checked. [Exact capture manifest](capture-manifest.json) and [render receipt](render-receipt.json).

A separate AI visual reviewer inspected the contact sheet and eight full-size captures, including desktop and narrow mobile, and found no publication-blocking clipping, overlap, unreadable labels, or loss of factual meaning. At narrow sizes the territory labels wrap onto multiple lines; all remain readable. The revised hierarchy prioritizes the decision and the pending visit. This is not a human preference or usability study, screen-reader audit, physical-device check, or production deployment.

### Reproduce

Use an existing local Playwright Python installation and Chromium executable, with the browser offline. No packages, browser downloads or external services are implied:

```bash
python3 examples/studio-operator/check_render.py --browser /absolute/path/to/chromium --source examples/studio-operator --output /absolute/new/receipt-directory
```

The reviewer used a checksum-verified, isolated [Sparticuz Chromium](https://github.com/Sparticuz/chromium) 158.0.1 binary because the environment's usual browser was unavailable; no repository dependency or installation was added. Screenshot bytes may differ on a different browser/font environment. Compare facts, behavior, layout and accessibility rather than treating a different raster hash as a defect. The stored receipt is the dated observed result, not a substitute for fresh verification after any source change.

[Controlled design benchmark](../../benchmarks/design/README.md) provides the separate blinded three-arm study.
