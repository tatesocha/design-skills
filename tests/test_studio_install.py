"""Exercise the installer through its actual shell entry point in disposable homes."""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
ROLES = ("website-art-director", "creative-production-studio", "website-motion-developer")


class StudioInstall(unittest.TestCase):
    def link(self, home, *shelves):
        return subprocess.run(
            ["bash", str(ROOT / "scripts/link-skills.sh"), *shelves],
            env={**os.environ, "HOME": str(home)},
            capture_output=True, text=True, check=True,
        )

    def homes(self, home):
        return [home / ".claude/skills", home / ".agents/skills"]

    def assert_roles(self, home):
        for dest in self.homes(home):
            for role in ROLES:
                link = dest / role
                self.assertTrue(link.is_symlink())
                self.assertEqual(link.resolve(), ROOT / "skills/studio" / role)
                self.assertTrue((link / "SKILL.md").is_file())
                self.assertTrue((link / "references/studio-contract.md").is_file())
                self.assertTrue((link / "LICENSE").is_file())

    def test_explicit_studio_idempotent_in_varied_homes(self):
        for name in ("plain", "space in home", "café"):
            with self.subTest(home=name), tempfile.TemporaryDirectory() as directory:
                home = Path(directory) / name
                self.link(home, "studio")
                self.assert_roles(home)
                rerun = self.link(home, "studio")
                self.assertNotIn("linked ", rerun.stdout)
                for dest in self.homes(home):
                    self.assertEqual({p.name for p in dest.iterdir()}, set(ROLES))

    def test_default_unchanged_and_all_links_studio(self):
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            self.link(home)
            for dest in self.homes(home):
                self.assertTrue((dest / "unslop").is_symlink())
                self.assertTrue((dest / "eli14").is_symlink())
                for role in ROLES:
                    self.assertFalse((dest / role).exists())
            self.link(home, "all")
            self.assert_roles(home)
            for dest in self.homes(home):
                self.assertTrue((dest / "reel-plans").is_symlink())
                self.assertTrue((dest / "hero-mockups").is_symlink())

    def test_preserves_existing_real_install_and_prunes_own_stale_studio_only(self):
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            for dest in self.homes(home):
                dest.mkdir(parents=True)
                local = dest / ROLES[0]
                local.mkdir()
                (local / "SKILL.md").write_text("local install")
                (dest / "gone-studio-skill").symlink_to(ROOT / "skills/studio/gone-studio-skill")
                (dest / "other-studio").symlink_to(home / "different/skills/studio/unknown")
            result = self.link(home, "studio")
            self.assertIn("is a real folder", result.stderr)
            for dest in self.homes(home):
                self.assertEqual((dest / ROLES[0] / "SKILL.md").read_text(), "local install")
                self.assertFalse((dest / "gone-studio-skill").is_symlink())
                self.assertTrue((dest / "other-studio").is_symlink())
                for role in ROLES[1:]:
                    self.assertTrue((dest / role).is_symlink())

    def test_each_standalone_role_has_identical_contract(self):
        source = ROOT / "skills/studio" / ROLES[0] / "references/studio-contract.md"
        for role in ROLES:
            folder = ROOT / "skills/studio" / role
            self.assertEqual((folder / "references/studio-contract.md").read_bytes(), source.read_bytes())
            for path in ("SKILL.md", "README.md", "LICENSE"):
                self.assertTrue((folder / path).is_file())


if __name__ == "__main__":
    unittest.main()
