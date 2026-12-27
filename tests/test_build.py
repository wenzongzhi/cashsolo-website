"""Integration tests use disposable copies and Python's standard library only."""

import html
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin

ROOT = Path(__file__).resolve().parents[1]
BASE = "https://wenzongzhi.github.io/cashsolo-website/"
REQUIRED = {"en": "", "de": "de/", "fr": "fr/", "ja": "ja/", "zh-Hans": "zh-hans/"}


class Page(HTMLParser):
    def __init__(self, source):
        super().__init__()
        self.tags = []
        self.feed(source)
        self.close()

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))

    def all(self, tag, **filters):
        return [a for t, a in self.tags if t == tag and all(a.get(k) == v for k, v in filters.items())]

    def one(self, tag, **filters):
        result, = self.all(tag, **filters)
        return result


class SiteTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.site = self.root / "website"
        self.site.mkdir()
        for folder in ("templates", "locales", "assets"):
            shutil.copytree(ROOT / folder, self.site / folder)
        shutil.copyfile(ROOT / "build.py", self.site / "build.py")
        self.locales = self.site / "locales"
        self.out = self.site / "dist"
        self.registry = self.data("languages")
        self.items = self.registry["languages"]

    def data(self, code):
        return json.loads((self.locales / f"{code}.json").read_text(encoding="utf-8"))

    def update(self, code, value):
        (self.locales / f"{code}.json").write_text(
            json.dumps(value, ensure_ascii=False), encoding="utf-8"
        )

    def build(self, *args, error=None):
        result = subprocess.run(
            [sys.executable, "-B", "website/build.py", "--output", "website/dist", *args],
            cwd=self.root, capture_output=True, encoding="utf-8",
            env={**os.environ, "PYTHONUTF8": "1"}, timeout=25,
        )
        if error is None:
            self.assertEqual(result.returncode, 0, result.stderr)
        else:
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(error, result.stderr)
            self.assertNotIn("Traceback", result.stderr)

    def snapshot(self):
        return {p.relative_to(self.out).as_posix(): p.read_bytes()
                for p in self.out.rglob("*") if p.is_file()}

    def check_site(self):
        paths = {x["locale"]: x["path"] + "/" if x["path"] else "" for x in self.items}
        self.assertLessEqual(REQUIRED.items(), paths.items())
        assets = {"assets/site.css", "assets/pickaxe.svg"}
        files = self.snapshot()
        self.assertEqual(set(files), assets | {path + "index.html" for path in paths.values()})
        alternates = {code: BASE + path for code, path in paths.items()}
        alternates["x-default"] = BASE
        for lang, path in paths.items():
            with self.subTest(lang=lang):
                blob = files[path + "index.html"]
                self.assertLessEqual(len(blob) + sum(len(files[x]) for x in assets), 150 * 1024)
                text = blob.decode("utf-8")
                page = Page(text)
                strings = self.data(lang)
                self.assertEqual(page.one("html")["lang"], lang)
                self.assertEqual(page.one("html")["dir"], next(i["dir"] for i in self.items if i["locale"] == lang))
                for tag in ("header", "main", "h1", "footer"):
                    page.one(tag)
                self.assertEqual(len(page.all("article")), 6)
                self.assertIn("<title>" + html.escape(strings["meta.title"]) + "</title>", text)
                for key in ("title", "description"):
                    self.assertEqual(page.one("meta", property="og:" + key)["content"], strings["meta." + key])
                self.assertEqual(page.one("meta", name="description")["content"], strings["meta.description"])
                self.assertEqual(page.one("meta", property="og:url")["content"], BASE + path)
                self.assertEqual(page.one("link", rel="canonical")["href"], BASE + path)
                links = page.all("link", rel="alternate")
                self.assertEqual(len(links), len(alternates))
                self.assertEqual({a["hreflang"]: a["href"] for a in links}, alternates)
                prefix = "../" if path else "./"
                self.assertEqual(page.one("link", rel="stylesheet")["href"], prefix + "assets/site.css")
                self.assertEqual(page.one("link", rel="icon")["href"], prefix + "assets/pickaxe.svg")
                menu = [a for a in page.all("a") if "hreflang" in a]
                self.assertEqual([a["lang"] for a in menu], list(paths))
                self.assertEqual(page.one("a", **{"aria-current": "page"})["lang"], lang)
                for a in menu:
                    self.assertEqual(a["lang"], a["hreflang"])
                    self.assertEqual(a["href"], prefix + paths[a["lang"]])
                    self.assertEqual(urljoin(BASE + path, a["href"]), alternates[a["lang"]])
                ids = [attrs["id"] for _, attrs in page.tags if "id" in attrs]
                self.assertEqual(len(ids), len(set(ids)))
                self.assertLessEqual({"features", "how-it-works", "getting-started"}, set(ids))
                for a in page.all("a"):
                    target = a["href"]
                    if target.startswith("#"):
                        self.assertIn(target[1:], ids)
                    elif "hreflang" not in a:
                        self.assertTrue(target.startswith("https://"))
                for _, attrs in page.tags:
                    if "src" in attrs:
                        self.assertEqual(attrs["src"], prefix + "assets/pickaxe.svg")
                    self.assertFalse(any(k.startswith("on") for k in attrs))
                for value in strings.values():
                    self.assertIn(html.escape(value, quote=True), text)
                self.assertNotRegex(text, r"\{\{|\}\}|<script|<iframe|localhost|127\.0\.0\.1|/releases/download/")
                self.assertIn("v1.0.0", text)
        self.assertNotRegex(files["assets/site.css"].decode(), r"@import|url\(")

    def test_five_locales_metadata_links_and_budget(self):
        self.build()
        self.build("--check")
        self.check_site()

    def test_repeated_build_and_registry_extension_then_removal(self):
        self.build()
        initial = self.snapshot()
        self.build()
        self.assertEqual(initial, self.snapshot())
        self.items.append(dict(locale="es", label="Español", path="es", dir="ltr"))
        self.update("languages", self.registry)
        self.update("es", {k: "ES " + v for k, v in self.data("en").items()})
        self.build()
        self.check_site()
        self.assertIn("Español", (self.out / "index.html").read_text("utf-8"))
        self.items.pop()
        self.update("languages", self.registry)
        self.build()
        self.assertFalse((self.out / "es").exists())
        self.assertEqual(initial, self.snapshot())

    def test_missing_extra_empty_wrong_type_and_bad_bytes(self):
        self.build()
        original = self.snapshot()
        good = self.data("fr")
        missing = good.copy()
        del missing["nav.docs"]
        bad = [
            (missing, "nav.docs"), ({**good, "unused": "a"}, "unused"),
            ([], "JSON object"), (None, "JSON object"),
        ]
        for value in [None, False, [], 4, " \t", "{{unknown}}", "https://example.org", "\x00"]:
            bad.append(({**good, "nav.docs": value}, "fr.nav.docs"))
        for value, why in bad:
            with self.subTest(reason=why):
                self.update("fr", value)
                self.build(error=why)
        for content, why in [(b'{"x":"a","x":"b"}', "duplicate key"),
                             (b'\xff', "invalid UTF-8"), (b'{', "fr:"),
                             (b'\xef\xbb\xbf{}', "BOM")]:
            (self.locales / "fr.json").write_bytes(content)
            self.build(error=why)
        (self.locales / "fr.json").unlink()
        self.build(error="fr.json")
        self.assertEqual(original, self.snapshot())

    def test_registry_constraints(self):
        for field, value in [
            ("path", "/abs"), ("path", "foo/bar"), ("path", ".."),
            ("path", "D:\\evil"), ("path", "a\\b"), ("path", "DE"),
            ("path", "ja"), ("path", ""), ("dir", "bad"), ("label", " "),
            ("locale", "../de"), ("locale", "DE"), ("locale", "en"),
        ]:
            with self.subTest(field=field, value=value):
                registry = json.loads(json.dumps(self.registry))
                row = next(i for i in registry["languages"] if i["locale"] == "de")
                row[field] = value
                self.update("languages", registry)
                self.build(error=field)
        self.update("languages", {**self.registry, "default": "fr"})
        self.build(error="default en")
        self.update("languages", {**self.registry, "languages": self.items[1:]})
        self.build(error="missing required")
        self.update("languages", {**self.registry, "languages": [*self.items, self.items[0]]})
        self.build(error="duplicate locale")
        next(i for i in self.items if i["locale"] == "en")["path"] = "en"
        self.update("languages", self.registry)
        self.build(error="path")
        self.assertFalse(self.out.exists())

    def test_unresolved_unknown_and_missing_template_keys(self):
        template = self.site / "templates/index.html"
        good = template.read_text("utf-8")
        for extra, reason in [("{{no_such_token}}", "unknown placeholder"),
                              ("{{t.unknown}}", "unknown"),
                              ("{{ broken }}", "unresolved")]:
            template.write_text(good + extra, "utf-8")
            self.build(error=reason)

    def test_escape_visible_text_attributes_and_language_names(self):
        attack = '\'" onfocus="x"><script>& test</script>'
        self.update("ja", {**self.data("ja"), "meta.description": attack, "hero.tagline": attack})
        next(i for i in self.items if i["locale"] == "ja")["label"] = attack
        self.update("languages", self.registry)
        self.build()
        page = (self.out / "ja/index.html").read_text("utf-8")
        self.assertGreaterEqual(page.count(html.escape(attack, quote=True)), 5)
        self.assertNotIn("<script>", page)
        self.assertEqual(Page(page).one("meta", name="description")["content"], attack)
        self.assertNotIn("<script>", (self.out / "index.html").read_text("utf-8"))

    def test_no_unmanaged_deletion_and_verify_only(self):
        self.build()
        file = self.out / "index.html"
        file.write_text("user file", encoding="utf-8")
        self.build("--check", error="content mismatch")
        self.build(error="unmanaged")
        self.assertEqual(file.read_text(), "user file")
        for name in (".env", "mine.db", "x.js", "fr/notes.txt", "build.py"):
            extra = self.out / name
            extra.write_text("unrelated", encoding="utf-8")
            self.build("--check", error="unexpected file")
            self.build(error="unexpected file")
            self.assertEqual(extra.read_text(), "unrelated")
            extra.unlink()

    def test_hard_link_rejected(self):
        self.build()
        sibling = self.root / "original"
        sibling.hardlink_to(self.out / "index.html")
        before = sibling.read_bytes()
        self.build("--check", error="unsafe file")
        self.build(error="unsafe file")
        self.assertEqual(sibling.read_bytes(), before)

    def test_links_never_followed(self):
        outside = self.root / "outside"
        outside.mkdir()
        sentinel = outside / "index.html"
        sentinel.write_text("preserve", "utf-8")
        try:
            self.out.symlink_to(outside, target_is_directory=True)
        except OSError:
            if os.name != "nt":
                raise
            # NTFS junctions work without developer mode or symlink privileges.
            subprocess.run(
                ["cmd.exe", "/d", "/c", "mklink", "/J", r"website\dist", "outside"],
                cwd=self.root, check=True, capture_output=True,
            )
        self.build(error="reparse points")
        self.build("--check", error="reparse points")
        self.assertEqual(sentinel.read_text(), "preserve")


if __name__ == "__main__":
    unittest.main()
