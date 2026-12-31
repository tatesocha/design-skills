# B01: a first rendered three-arm diagnostic

**One fictional brief, one creation per arm, one AI visual assessor.** This is a bounded feasibility run, not the registered 90-slot controlled study. Using the same brief and standalone local HTML limit, three fresh AI sessions produced three separate treatments:

| Arm | Original source | Desktop / mobile captures |
| --- | --- | --- |
| No supplied design-skill guidance | [Base](base/index.html) | [1440px](captures/base-1440.webp) · [390px](captures/base-390.webp) |
| Website art director entry point and Studio contract | [Individual](individual/index.html) | [1440px](captures/individual-1440.webp) · [390px](captures/individual-390.webp) |
| Relevant Studio, Unslop and artifact preflight entry points | [Studio](studio/index.html) | [1440px](captures/studio-1440.webp) · [390px](captures/studio-390.webp) |

All use [the identical frozen Harborline brief](brief.json) (SHA-256 `37f5bccec01ea7e2218811125572095ef4b2a49af0f731cd09bb54c66b8194c2`). No external assets, actual clients, integrations, customer outcomes or live form submissions. The individual and Studio guidance came from exact design-skills revision `542e19b3e5b6115bc06d2fde70d4bed140ceac9a`; relevant references are listed below. Model version, token/turn budgets, costs, and actual elapsed time are not independently captured. All three received one attempt and approximately the same four-minute request; actual equal compute is not verified. The base arm still had general model capabilities, not a raw model.

## Independent observations

An actual offline Chromium 158.0.8127.0 browser ran each original site at 1440×900 and 390×844, normal and reduced motion. **12 cases, 192/192 bounded mechanical checks passed**: viewport CTA, local-only request, required and invalid-email checks, simulated success, focus return, no horizontal scroll, errors, remote requests or storage. See [mechanical receipt](mechanical-receipt.json).

A fresh AI visual assessor saw only the shared brief and 24 anonymous raster images (desktop/mobile viewport, full page, empty form validation, success for all three). Arm identities were not supplied; scores were unblinded afterwards. Rubric: 1 clear failure, 3 adequate, 5 clear purposeful treatment; 2/4 intermediate.

| Arm | Hierarchy/readability | Cohesion/craft | Task empathy | Responsive/state quality | Evidence/factual care | Total |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Base | 4 | 4 | 4 | 3 | 4 | 19/25 |
| Individual | 4 | 5 | 4 | 4 | 5 | 22/25 |
| Studio | 5 | 4 | 5 | 4 | 5 | 23/25 |

The AI assessor narrowly preferred Studio over Individual for operator comprehension and clearer expectation-setting, and both over Base. Individual had the strongest assessed craft. Studio's mobile navigation CTA hides, but the main hero CTA remains visible; Individual's mobile headline leaves a one-word orphan. Native validation messages overlapped adjacent labels on all treatments. All supplied core content was legible at the inspected widths. The original base artifact was visually **HOLD** for broken arrow glyphs on request/submit controls and a success headline that might imply a real request arrived despite surrounding simulation text. Mechanics alone did not catch these.

### Fail-first correction, not a rescored arm

Two lab defects were retained: (1) font-dependent decorative arrow glyph rendered as an empty square; (2) ambiguous success heading. A separate [post-run correction](corrected/index.html) replaces all four CTA arrows and the adjacent down arrow with decorative inline vectors, uses unambiguous simulated-success copy, and retains no-send/no-storage qualification. It does not change the benchmark inputs, original output or scores. [Correction receipt](correction-receipt.json): original failed the three targeted assertions at both widths; corrected passed all five checks at both widths. Adjacent CTA, submit, and success paths were audited. No new claim of native or production impact.

See the [corrected mobile entry](captures/corrected-390-entry.webp) and [corrected success](captures/corrected-390-success.webp). All published captures are lossless encodings of observed browser PNGs; [capture manifest](capture-manifest.json) records hashes. Full raw screenshot set is retained in the run's proof archive (ZIP SHA-256 `63812431c896ae20d2d0a52753b3761682e076b146c34f19dd8b241807cacea9`). On the exact portable-script rerun, all 192 mechanical checks and the correction receipt matched; 36/48 original screenshots matched byte-for-byte. The remaining screenshots are not asserted identical.

### Guidance references read

- Individual: website-art-director/SKILL.md, references/studio-contract.md.
- Studio: website-art-director/SKILL.md and studio-contract.md; unslop/SKILL.md and references/signs.md, tokens.md; artifact-preflight/SKILL.md and references/landing-narrative.md, marketing-distinctiveness.md, spiced-marketing.md, rendered-heading-review.md, visual-preference-library.md, preflight-checks.md, receipt.md, routing.md.
- Base: brief only.

The three creators returned source without verified browser proof; browser checks were performed separately. No human preferences, generalized workflow lift, cost savings, conversion effect or accessibility conformance claims. The full registered study requires 90 matched outputs, equal enforceable budgets, two independent human reviewers, all receipts and frozen acceptance criteria. These three pilot outputs are not registered study slots; the 90-slot controlled run remains unexecuted. Repeat on distinct briefs, retain failures and measure by surface; no retrospective tuning of these three original arms.

### Rerun locally

Use an existing Playwright Python setup and installed Chromium. No dependencies or accounts are implicitly installed by these commands.

```bash
python3 benchmarks/design/pilot-b01/check.py --browser /absolute/path/to/chromium --source benchmarks/design/pilot-b01 --output /absolute/new/render-directory
python3 benchmarks/design/pilot-b01/check_correction.py --browser /absolute/path/to/chromium --source benchmarks/design/pilot-b01 --output /absolute/new/correction-directory
```

The recorded browser engine uses an isolated portable Chromium binary; no repository dependency added. An independent human review remains open.
