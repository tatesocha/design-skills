"""Checks that keep design-skills honest: licences and notices, provenance, left-out files and the plugin manifest.

Run: python3 -m unittest discover -s tests -t . -v
Standard library only, offline.
"""

import hashlib
import json
import os
import re
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
UPSTREAM = "LemonFace0309/charles-skills"
REPO = "tatesocha/design-skills"
SHELVES = ["design", "editing", "qol", "drops", "studio"]
# Vendored collections: folder -> (plugin name or None, upstream repo, licence file first line).
VENDOR = {
    "apple-design": ("apple-design", "dickwu/apple-design-skill", "MIT License"),
    "taste-skill": ("taste-skill", "Leonxlnx/taste-skill", "MIT License"),
    "impeccable": ("impeccable", "pbakaus/impeccable", "Apache License"),
    "marketingskills": ("marketing", "coreyhaines31/marketingskills", "MIT License"),
    "social-media-skills": ("social-media", "pavelhov/social-media-skills", "MIT License"),
    "awesome-design-md": (None, "VoltAgent/awesome-design-md", "MIT License"),
}
# sha256 of Charles' LICENSE at the pinned commit. It must never change.
LICENSE_SHA256 = "e7f6e8ffc218aea2e0a3492ef00eb5b4ba0ed774e3eaf64aa3c53c43684571db"
SKIP_DIRS = {".git", "node_modules", ".venv", "__pycache__", "_site"}
FONT_EXT = (".woff2", ".woff", ".ttf", ".otf")
TEXT_EXT = (".md", ".json", ".js", ".mjs", ".py", ".sh", ".yml", ".yaml", ".html", ".css", ".txt")


def read(*parts):
    with open(os.path.join(ROOT, *parts), encoding="utf-8") as fh:
        return fh.read()


def walk(root=ROOT):
    for dirpath, dirs, names in os.walk(root):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
        for n in sorted(names):
            yield os.path.join(dirpath, n)


def frontmatter(text):
    m = re.match(r"^---\r?\n(.*?)\r?\n---", text, re.S)
    if not m:
        return None
    out = {}
    for line in m.group(1).splitlines():
        kv = re.match(r"^([A-Za-z][\w-]*):\s*(.*)$", line)
        if kv:
            out[kv.group(1)] = kv.group(2).strip().strip('"')
    return out


def skills():
    found = []
    for shelf in SHELVES:
        base = os.path.join(ROOT, "skills", shelf)
        for name in sorted(os.listdir(base)):
            if os.path.isfile(os.path.join(base, name, "SKILL.md")):
                found.append((shelf, name))
    return found


class CreditAndLicence(unittest.TestCase):
    def test_license_is_charles_unchanged(self):
        with open(os.path.join(ROOT, "LICENSE"), "rb") as fh:
            data = fh.read()
        self.assertEqual(hashlib.sha256(data).hexdigest(), LICENSE_SHA256, "LICENSE must stay exactly as Charles published it")
        self.assertIn(b"Copyright (c) 2026 Charles Liu", data)

    def test_root_readme_credits_every_source(self):
        readme = read("README.md")
        credits = readme[readme.index("## Credits and licences"):]
        self.assertIn(f"https://github.com/{UPSTREAM}", credits)
        self.assertIn("Charles Liu", credits)
        for needle in ("(NOTICE.md)", "(UPSTREAM.md)", "Peilin Wu", "Leonxlnx", "Paul Bakaus", "Corey Haines",
                       "Frank Heijdenrijk", "VoltAgent", "Damir Sokolovsky"):
            self.assertIn(needle, credits)

    def test_notice_lists_every_part(self):
        notice = read("NOTICE.md")
        self.assertIn(f"https://github.com/{UPSTREAM}", notice)
        self.assertIn("https://github.com/heydamir/unslop", notice)
        for folder, (_, repo, _) in VENDOR.items():
            self.assertIn(f"vendor/{folder}/", notice)
            self.assertIn(f"https://github.com/{repo}", notice)
        self.assertIn("## Changes from the sources", notice)

    def test_readme_skill_badge_matches_marketplace(self):
        market = json.loads(read(".claude-plugin", "marketplace.json"))
        total = sum(len(p["skills"]) for p in market["plugins"])
        self.assertIn(f"skills-{total}-", read("README.md"))

    def test_readme_plugin_table_matches_marketplace(self):
        market = json.loads(read(".claude-plugin", "marketplace.json"))
        readme = read("README.md")
        for p in market["plugins"]:
            row = re.search(r"^\| `%s` \| (\d+) \|" % re.escape(p["name"]), readme, re.M)
            self.assertIsNotNone(row, f"README has no row for the {p['name']} plugin")
            self.assertEqual(int(row.group(1)), len(p["skills"]), f"README count for {p['name']}")
        self.assertIn("/plugin marketplace add tatesocha/design-skills", readme)

    def test_unslop_keeps_cc_by_credit(self):
        text = read("skills", "design", "unslop", "SKILL.md")
        self.assertEqual(frontmatter(text).get("license"), "CC-BY-4.0")
        self.assertIn("https://github.com/heydamir/unslop", text)
        self.assertIn("Keep this credit in copies", text)

    def test_every_font_has_its_licence_beside_it(self):
        # Each font family needs its own OFL-<Family>.txt or LICENSE-<Family>.txt in the same folder.
        fonts = [p for p in walk() if p.lower().endswith(FONT_EXT)]
        self.assertTrue(fonts, "expected the kits' fonts")
        for p in fonts:
            family = re.split(r"[-.\[]", os.path.basename(p), maxsplit=1)[0]
            family = re.sub(r"Variable$", "", family)
            d = os.path.dirname(p)
            names = os.listdir(d)
            self.assertTrue(f"OFL-{family}.txt" in names or f"LICENSE-{family}.txt" in names,
                            f"{os.path.relpath(p, ROOT)}: no licence for {family} beside it")

    def test_third_party_notices_present(self):
        for rel in ("skills/editing/3d-explainers/kit/models",
                    "skills/editing/3d-explainers/kit/textures/earth"):
            self.assertTrue(os.path.isfile(os.path.join(ROOT, rel, "NOTICE.md")), f"{rel}/NOTICE.md missing")


class Provenance(unittest.TestCase):
    def test_pinned_commit(self):
        text = read("UPSTREAM.md")
        m = re.search(r"Pinned commit \| `([0-9a-f]{40})`", text)
        self.assertIsNotNone(m, "UPSTREAM.md needs a full 40-character pinned commit")
        self.assertIn(m.group(1)[:7], read("CHANGELOG.md"), "CHANGELOG should name the commit the copy is at")
        self.assertRegex(text, r"Date reflected: \d{1,2} \w{3} \d{4}")

    def test_upstream_table_lists_exactly_the_skills(self):
        text = read("UPSTREAM.md")
        listed = set(re.findall(r"^\| \[([a-z0-9-]+)\]\(skills/(\w+)/\1/\) \| (\w+) \|", text, re.M))
        listed = {(shelf, name) for name, shelf, shelf_col in listed if shelf == shelf_col}
        self.assertEqual(listed, set(skills()), "UPSTREAM.md's table must match skills/ (name and shelf)")


class Installs(unittest.TestCase):
    def test_no_install_line_points_at_upstream(self):
        bad = re.compile(r"npx skills add LemonFace0309|--marketplace LemonFace0309|@charles-skills\b|"
                         r"marketplace add LemonFace0309")
        for path in walk():
            if path.endswith(".md"):
                with open(path, encoding="utf-8") as fh:
                    for n, line in enumerate(fh, 1):
                        self.assertIsNone(bad.search(line), f"{os.path.relpath(path, ROOT)}:{n} installs from upstream")

    def test_scripts_name_this_repo(self):
        text = read("scripts", "skills.mjs")
        self.assertIn(f"export const REPO = '{REPO}';", text)
        self.assertIn(f"export const UPSTREAM = '{UPSTREAM}';", text)


class PluginManifest(unittest.TestCase):
    def setUp(self):
        self.market = json.loads(read(".claude-plugin", "marketplace.json"))

    def test_marketplace_identity(self):
        self.assertEqual(self.market["name"], "design-skills")
        self.assertEqual(self.market["owner"]["name"], "Tate Socha")
        self.assertRegex(self.market["name"], r"^[A-Za-z0-9][A-Za-z0-9._-]*$")
        self.assertNotIn("..", self.market["name"])

    def test_plugins_are_the_shelves_and_vendored_collections(self):
        names = sorted(p["name"] for p in self.market["plugins"])
        expected = sorted(SHELVES + [v[0] for v in VENDOR.values() if v[0]])
        self.assertEqual(names, expected)

    def test_vendored_plugins_point_at_their_folder(self):
        plugins = {p["name"]: p for p in self.market["plugins"]}
        for folder, (name, _, _) in VENDOR.items():
            if not name:
                continue
            p = plugins[name]
            self.assertEqual(p["source"], f"./vendor/{folder}")
            self.assertIs(p["strict"], False)
            base = os.path.join(ROOT, "vendor", folder)
            on_disk = {f"./skills/{n}" for n in os.listdir(os.path.join(base, "skills"))
                       if os.path.isfile(os.path.join(base, "skills", n, "SKILL.md"))}
            self.assertEqual(set(p["skills"]), on_disk, f"{name}: skills list differs from vendor/{folder}/skills")
            for rel in p["skills"]:
                self.assertNotIn("..", rel)

    def test_one_plugin_per_shelf_listing_real_skills(self):
        plugins = {p["name"]: p for p in self.market["plugins"] if p["name"] in SHELVES}
        self.assertEqual(sorted(plugins), sorted(SHELVES))
        listed = set()
        for shelf, p in plugins.items():
            # ./skills, not ./: an install then copies skills/ (every cross-skill path stays inside it), not vendor/.
            self.assertEqual(p["source"], "./skills")
            # strict false with an explicit skills list is only valid with no plugin.json.
            self.assertIs(p["strict"], False)
            for short in p["skills"]:
                self.assertTrue(short.startswith("./" + shelf + "/"), short)
                self.assertNotIn("..", short)
                rel = "skills/" + short[2:]
                skill_md = os.path.join(ROOT, rel, "SKILL.md")
                self.assertTrue(os.path.isfile(skill_md), f"{rel} has no SKILL.md")
                fm = frontmatter(read(rel, "SKILL.md"))
                self.assertEqual(fm.get("name"), os.path.basename(rel), f"{rel}: frontmatter name differs from folder")
                listed.add((shelf, os.path.basename(rel)))
        self.assertEqual(listed, set(skills()))

    def test_no_plugin_json_conflicts(self):
        hits = [os.path.relpath(p, ROOT) for p in walk() if os.path.basename(p) == "plugin.json"]
        self.assertEqual(hits, [], "a plugin.json conflicts with strict:false skills lists")

    def test_version_matches_changelog(self):
        top = re.search(r"^## (\d+\.\d+\.\d+)", read("CHANGELOG.md"), re.M)
        self.assertIsNotNone(top)
        self.assertEqual(top.group(1), self.market["metadata"]["version"])

    def test_descriptions_fit_the_limit(self):
        for shelf, name in skills():
            d = frontmatter(read("skills", shelf, name, "SKILL.md")).get("description", "")
            self.assertTrue(0 < len(d) <= 1024, f"{name}: description is {len(d)} characters")


class LeftOutModels(unittest.TestCase):
    MODELS = os.path.join(ROOT, "skills", "editing", "3d-explainers", "kit", "models")

    def test_no_generated_models_in_the_tree(self):
        hits = [os.path.relpath(p, ROOT) for p in walk() if p.lower().endswith((".glb", ".gltf", ".fbx", ".usdz"))]
        self.assertEqual(hits, [], "AI-generated models stay out of this public copy (UPSTREAM.md)")

    def test_models_folder_explains_and_guards(self):
        readme = read("skills", "editing", "3d-explainers", "kit", "models", "README.md")
        for needle in ("head.glb", "hand.glb", "Territory", "LemonFace0309/charles-skills"):
            self.assertIn(needle, readme)
        with open(os.path.join(self.MODELS, ".gitignore"), encoding="utf-8") as fh:
            self.assertIn("*.glb", fh.read())
        self.assertIn("models/README.md", read("skills", "editing", "3d-explainers", "references", "kit.md"))
        self.assertIn("removed from the files and from every commit", read("UPSTREAM.md"))


class Vendored(unittest.TestCase):
    def test_each_collection_keeps_licence_and_provenance(self):
        for folder, (_, repo, licence_start) in VENDOR.items():
            base = os.path.join(ROOT, "vendor", folder)
            with open(os.path.join(base, "LICENSE"), encoding="utf-8") as fh:
                self.assertIn(licence_start, fh.read(400), f"vendor/{folder}/LICENSE")
            prov = read("vendor", folder, "PROVENANCE.md")
            self.assertIn(f"https://github.com/{repo}", prov)
            self.assertRegex(prov, r"Pinned commit \| `[0-9a-f]{40}`")
            self.assertIn(f"vendor/{folder}/PROVENANCE.md", read("UPSTREAM.md"))

    def test_impeccable_keeps_apache_notice(self):
        self.assertIn("Third-Party Notices", read("vendor", "impeccable", "NOTICE.md"))

    def test_no_hooks_or_plugin_manifests_vendored(self):
        hits = [os.path.relpath(p, ROOT) for p in walk(os.path.join(ROOT, "vendor"))
                if os.path.basename(p) in ("hooks.json", "plugin.json", "marketplace.json", "settings.json")]
        self.assertEqual(hits, [], "vendored folders carry skills only, never hooks or manifests")

    def test_apple_hig_text_left_out(self):
        hig = os.path.join(ROOT, "vendor", "apple-design", "skills", "apple-design", "references", "hig")
        self.assertEqual(sorted(os.listdir(hig)), [".gitignore", "README.md", "liquid-glass.md"])
        self.assertFalse(os.path.exists(os.path.join(os.path.dirname(hig), "hig-lookup.md")))
        self.assertIn("pull-hig.mjs", read("vendor", "apple-design", "skills", "apple-design", "references", "hig", "README.md"))

    def test_cross_skill_paths_stay_inside_skills(self):
        # Shelf plugins install from ./skills, so a skill may reach a sibling (../../design/polish/) but nothing above.
        for shelf, name in skills():
            base = os.path.join(ROOT, "skills", shelf, name)
            for path in walk(base):
                if not path.endswith((".md", ".mjs", ".js", ".py", ".sh")) or "/node_modules/" in path:
                    continue
                with open(path, encoding="utf-8", errors="ignore") as fh:
                    text = fh.read()
                for m in re.finditer(r"\(((?:\.\./)+)([^)\s#]+)", text):
                    target = os.path.normpath(os.path.join(os.path.dirname(path), m.group(1) + m.group(2)))
                    if path.endswith("README.md"):
                        continue  # READMEs are for people on GitHub, not loaded by the agent
                    self.assertTrue(target.startswith(os.path.join(ROOT, "skills")),
                                    f"{os.path.relpath(path, ROOT)} reaches outside skills/: {m.group(0)}")

    def test_no_charles_prefix_left_in_core_skills(self):
        for shelf, name in skills():
            self.assertFalse(name.startswith("charles-"), name)

    def test_video_skills_speak_for_tate(self):
        # The editing shelf is rewritten around Tate's voice: no upstream author's name, paths or handles in it.
        # The one allowed mention is the upstream download link for the left-out 3D models.
        allowed = "github.com/LemonFace0309/charles-skills"
        for dirpath, _, files in os.walk(os.path.join(ROOT, "skills", "editing")):
            for f in files:
                path = os.path.join(dirpath, f)
                try:
                    text = open(path, encoding="utf-8").read()
                except (UnicodeDecodeError, OSError):
                    continue
                for line in text.splitlines():
                    if re.search(r"charles", line, re.I) and allowed not in line:
                        self.fail(f"{os.path.relpath(path, ROOT)}: {line.strip()[:80]}")


class Hygiene(unittest.TestCase):
    SECRET = re.compile(r"(sk-(?:proj-|ant-)?[A-Za-z0-9_]{24,}|AKIA[0-9A-Z]{16}|gh[pousr]_[A-Za-z0-9]{30,}|"
                        r"-----BEGIN [A-Z ]*PRIVATE KEY-----|xox[baprs]-[A-Za-z0-9-]{10,})")

    def test_no_secrets_in_text_files(self):
        for path in walk():
            if not path.endswith(TEXT_EXT) or os.path.getsize(path) > 2_000_000:
                continue
            with open(path, encoding="utf-8", errors="ignore") as fh:
                m = self.SECRET.search(fh.read())
            self.assertIsNone(m, f"possible secret in {os.path.relpath(path, ROOT)}")

    def test_no_instruction_files_below_root(self):
        # A CLAUDE.md in a subfolder is loaded as instructions for that folder.
        hits = [os.path.relpath(p, ROOT) for p in walk() if os.path.basename(p) == "CLAUDE.md"]
        self.assertEqual(hits, ["CLAUDE.md"])

    def test_ci_matches_playbook_style(self):
        wf = read(".github", "workflows", "checks.yml")
        self.assertIn("permissions:\n  contents: read", wf)
        self.assertIn("persist-credentials: false", wf)
        self.assertRegex(wf, r"actions/checkout@[0-9a-f]{40}")
        for step in ("node scripts/check.mjs", "python3 -I scripts/check_links.py", "unittest discover"):
            self.assertIn(step, wf)
        self.assertFalse(os.path.exists(os.path.join(ROOT, ".github", "workflows", "pages.yml")))


if __name__ == "__main__":
    unittest.main()
