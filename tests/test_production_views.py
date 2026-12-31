"""Read-only projections over independent temporary production projects."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch

from test_production_audit import episode_project, WL
from production_state import ConfigError
import production_views as views


def tree(path):
    return {p.relative_to(path): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in path.rglob("*") if p.is_file()}


class ProductionViews(unittest.TestCase):
    def setUp(self):
        self.config, _ = episode_project(self)
        self.root = self.config.parent
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.out = Path(tmp.name)
        self.base = self.out / "查阅" / WL
        self.state = self.root / "production-state.json"

    def generate(self, apply=True):
        return views.generate(self.config, WL, self.out, apply)

    def index(self):
        return json.loads((self.base / "index.json").read_text(encoding="utf8"))

    def test_dry_run_regeneration_and_source_keys(self):
        before = tree(self.root)
        self.assertTrue(self.generate(False)["changed"])
        self.assertFalse(self.base.exists())
        self.generate()
        first = tree(self.base)
        index = self.index()
        self.assertEqual([u["order"] for u in index["units"]], [1, 2])
        t = index["targets"][0]
        self.assertTrue((self.out / t["card"]).is_file())
        self.assertIn(t["source_refs"][0]["record_id"], [s["record_id"] for s in index["sources"]])
        self.assertFalse(any(x["relation"] == "mounted" for x in index["usages"]))
        self.assertFalse(self.generate()["changed"])
        (self.base / "index.json").unlink()
        self.assertEqual(self.generate()["changed"], ["index.json"])
        self.assertEqual(first, tree(self.base))
        shutil.rmtree(self.base)
        self.generate()
        self.assertEqual(first, tree(self.base))
        self.assertEqual(before, tree(self.root))

    def test_edits_foreign_files_and_missing_products(self):
        self.generate()
        manual = self.base / "手记.md"
        manual.write_bytes(b"keep")
        home = self.base / views.HOME
        home.unlink()
        self.assertEqual(self.generate(False)["changed"], [views.HOME])
        self.generate()
        self.assertEqual(manual.read_bytes(), b"keep")
        home.write_bytes(b"edited")
        with self.assertRaises(ConfigError) as err:
            self.generate()
        self.assertEqual(err.exception.code, "VIEW_EDITED")
        self.assertEqual(home.read_bytes(), b"edited")
        (self.base / "index.json").write_text("{}", encoding="utf8")
        with self.assertRaises(ConfigError):
            self.generate()

    def test_failed_switch_restores_previous_edition(self):
        self.generate()
        first = tree(self.base)
        self.state.write_bytes(self.state.read_bytes() + b"\n")
        self.assertIn("index.json", self.generate(False)["changed"])
        replace = os.replace

        def fail(src, dst):
            if Path(src).name == "candidate":
                raise OSError("interrupted")
            replace(src, dst)
        with patch.object(views.os, "replace", fail), self.assertRaises(OSError):
            self.generate()
        self.assertEqual(tree(self.base), first)

    def test_partial_and_missing_authority(self):
        self.generate()
        t = self.index()["targets"][0]
        loc = t["source_locator"]
        md = self.root / loc["path"]
        original = md.read_bytes()
        md.write_bytes(original + b"edited")
        self.assertIn("ARTIFACT_DIGEST_MISMATCH", str(self.generate()["diagnostics"]))
        self.assertFalse((self.out / t["card"]).exists())
        md.write_bytes(original)
        self.generate()
        (self.root / loc["record_path"]).unlink()
        self.assertIn("SOURCE_MISSING", str(self.generate()["diagnostics"]))
        (self.base / "old.html").write_bytes(b"accepted")
        for artifact in json.loads(self.state.read_text(encoding="utf8"))["artifacts"]:
            (self.root / artifact["record_path"]).unlink(missing_ok=True)
        with self.assertRaises(ConfigError):
            self.generate()

    def test_wrong_block_and_open_boundary(self):
        data, root, rows, issues = views.records(self.config, WL)
        state = json.loads(self.state.read_text(encoding="utf8"))
        target = next(r for r in rows if r["kind"] == "image_target")
        target["source_locator"]["locator"]["heading"] = "图2｜另一人｜母版"
        index, blocks = views.project(data, root, state, WL, rows, issues, "fixture")
        self.assertNotIn(1, blocks)
        self.assertIn("TARGET_BLOCK_MISMATCH", str(index["diagnostics"]))
        boards = [r for r in rows if r["kind"] == "storyboard"]
        plans = {}
        for unit, board in zip(index["units"], boards):
            p = board["payload"]
            p["director_revision"] = "r2"
            pairs = plans[unit["id"]] = []
            for i in range(2):
                shot = p["ordered_shots"][0]
                span = dict(shot_ref=shot["shot_id"], phase_refs=shot["phase_ids"], start_ms=0, end_ms=1)
                pairs.append((board, dict(id=str(i), order=i+1, ordered_spans=[span], unit_interval=[i,i+1],
                                          entry={"scene": 1}, exit={"scene": 1}, handoff=dict(from_segment="0", mode="切"))))
        self.assertEqual(len(views.adjacent(index["units"], plans, [])), 3)
        del pairs[0][1]["entry"]
        errors = []
        self.assertEqual(len(views.adjacent(index["units"], plans, errors)), 1)
        self.assertEqual(errors[0]["code"], "MISSING_SEGMENT_ENDPOINT")

    def snapshot_pages(self):
        data, root, rows, issues = views.records(self.config, WL)
        state = json.loads(self.state.read_text(encoding="utf8"))
        # A plan-free snapshot uses the original image prompt, without the fixture's rejected mounts.
        rows = [r for r in rows if r["kind"] != "reference_plan"]
        index, blocks = views.project(data, root, state, WL, rows, issues, "fixture")
        index["title"] = '</title><script>throw 1</script>'
        index["units"][0]["title"] = '"><img src=x onerror=alert(1)>'
        blocks[1] = '原文 </script> & "纸"\n下一行'
        index["targets"][0]["block_sha256"] = views.sha(blocks[1].encode())
        return index, blocks, rows

    def test_offline_pages_escape_links_and_copy_only_resolved_blocks(self):
        index, blocks, rows = self.snapshot_pages()
        files = views.render(index, blocks, rows, self.root, self.base)
        self.assertEqual(sorted(n for n in files if n.endswith(".html")),
                         ["index.html", "分集/EP0001/index.html", "分集/EP0002/index.html"])
        html = files["index.html"].decode()
        self.assertIn("离线未比对", html)
        self.assertIn("<noscript>", html)
        self.assertEqual(html.count("</script>"), 1)
        self.assertNotIn("<img", html)
        self.assertIn(views.escape(blocks[1]), html)
        self.assertIn('class="copy"', html)
        blocks[1] = "不匹配的原块"
        html = views.render(index, blocks, rows, self.root, self.base)["index.html"].decode()
        self.assertNotIn('class="copy"', html)
        self.assertNotIn(blocks[1], html)
        for bad in ("javascript:alert(1)", "//example.org/file", "../other.md", "file:///tmp/local"):
            index["targets"][0]["card"] = bad
            with self.assertRaises(ConfigError):
                views.render(index, blocks, rows, self.root, self.base)

    def test_one_snapshot_for_all_formats(self):
        result = self.generate()
        page = self.out / result["html_entry"]
        index = self.index()
        self.assertIn(index["input_sha256"], page.read_text(encoding="utf8"))
        self.assertNotIn('class="copy"', page.read_text(encoding="utf8"))
        for name, digest in index["generated"].items():
            self.assertEqual(views.sha((self.base/name).read_bytes()), digest)
        self.state.write_bytes(self.state.read_bytes() + b"\n")
        preview = self.generate(False)
        self.assertIsNone(preview["html_entry"])
        self.assertIn("index.html", preview["changed"])
        self.assertIn("index.json", preview["changed"])
        self.assertIn(views.HOME, preview["changed"])
        page.write_bytes(b"foreign")
        with self.assertRaises(ConfigError):
            self.generate()
        self.assertEqual(page.read_bytes(), b"foreign")

    @unittest.skipUnless(shutil.which("google-chrome"), "Chrome not installed")
    def test_browser_keyboard_search_and_clipboard(self):
        import subprocess
        index, blocks, rows = self.snapshot_pages()
        # In the temporary test page only, replace the OS clipboard with an in-memory sink.
        probe = """
        (async()=>{
          let copied;
          Object.defineProperty(navigator,'clipboard',{value:{writeText:t=>{copied=t}}});
          const key=k=>document.dispatchEvent(new KeyboardEvent('keydown',{key:k}));
          key('/');
          if(document.activeElement!==q)return;
          q.value='图1';q.dispatchEvent(new Event('input'));
          if(shown.length!==1)return;
          key('Escape');
          if(document.activeElement!==current)return;
          document.querySelector('.copy').click();await Promise.resolve();
          if(copied!==document.querySelector('#fig-1 pre').textContent)return;
          navigator.clipboard.writeText=()=>Promise.reject();
          document.querySelector('.copy').click();await Promise.resolve();
          if(getSelection().toString()!==copied)return;
          tabs[1].click();const first=current;key('ArrowRight');
          if(current===first || current.dataset.group!=='shot')return;
          key('ArrowLeft');if(current!==first)return;
          document.body.dataset.verified='yes';
        })();
        """
        with patch.object(views, "_READER_JS", views._READER_JS+probe):
            page = self.out/"probe.html"
            page.write_bytes(views.render(index, blocks, rows, self.root, self.base)["index.html"])
        result = subprocess.run(["google-chrome", "--headless", "--disable-background-networking",
                                 "--user-data-dir="+str(self.out/"profile"), "--dump-dom", page.as_uri()],
                                text=True, capture_output=True, timeout=45)
        self.assertTrue('data-verified="yes"' in result.stdout, result.stderr[-1000:])

    def test_no_source_or_symlink_writes(self):
        with self.assertRaises(ConfigError):
            views.generate(self.config, WL, self.root, True)
        self.base.parent.mkdir()
        self.base.symlink_to(self.root, target_is_directory=True)
        with self.assertRaises(ConfigError):
            self.generate()


if __name__ == "__main__":
    unittest.main()
