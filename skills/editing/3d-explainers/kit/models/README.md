# kit/models in this copy

The three model files the upstream skill ships here (`head.glb`, `hand-sculpt.glb`, `hand.glb`) are left out of
tatesocha/design-skills, and out of its history, because this repository is public. They were generated with
Tencent's Hunyuan 3D through fal.ai. fal's terms grant use "for your own personal or internal business use", and
Tencent's Hunyuan 3D community license only grants distribution "exclusively in the Territory", which excludes the
European Union, the United Kingdom and South Korea. A public repository reaches all three, so the files stay out
until someone confirms the terms allow it. [NOTICE.md](NOTICE.md) is the upstream author's account of how each was made.

Until they are back, `head()`, `ear()` and `hand()` in `engine/props/people.js` have nothing to load. Everything
else in the kit works. To use the people props:

- Copy the three files from [the upstream repository](https://github.com/LemonFace0309/charles-skills/tree/main/skills/editing/charles-3d-explainers/kit/models)
  into this folder on your own machine, for your own videos, as his notice allows. Don't commit them here.
- Or make your own with `kit/model.mjs` and your own fal key, using the prompts and cleaning flags in NOTICE.md
  (about $0.53 each at fal's Nov 2026 list price), then `bun kit/models/bake-hand.mjs` to bake `hand.glb`.

`.gitignore` in this folder keeps `*.glb` from being committed by accident.
