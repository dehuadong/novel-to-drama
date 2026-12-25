import re, sys, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".agents/skills/storyboard-director/scripts"))
from production_resources import resource


class ArtifactProvenanceHeaderContractTests(unittest.TestCase):
    def test_mixed_template_witnesses(self):
        from production_provenance import artifact_contexts, artifact_provenance_issues
        from production_state import Error
        from production_contract import request_targets
        scope = {"project": "p", "workline": "w"}
        path = "P10-assets/w/characters/protagonists.md"
        def ref(ident):
            return dict(scope=scope, artifact_id="people", record_id=ident, revision="v1")
        def row(ident, kind, **data):
            loc = dict(artifact_id="people", path=path, record_id=ident, locator=dict(heading=ident))
            return dict(id=ident, kind=kind, scope=scope, source_locator=loc, payload=data,
                        record_sha256="pair", version=dict(revision="v1", sha256="current"))
        def image(ident, asset, template, *refs):
            return row(ident, "image_target", category="protagonists", template_id=template,
                       asset_id=asset, asset_ref=ref(asset), source_refs=list(refs))
        four = image("M", "A", "CHAR-4")
        other = image("N", "B", "CHAR-4")
        eight = image("D", "A", "CHAR-8", ref("M"))
        inv = row("list", "inventory", unit_ids=["EP0001", "EP0002"], image_figures=[dict(figure_number=n, state="active",
                  image_target_ref=ref(i)) for n, i in enumerate(("M", "N", "D"), 1)])
        inv["source_locator"] = dict(inv["source_locator"], path="inventory.md")
        rows = [row("A", "asset", asset_id="A"), row("B", "asset", asset_id="B"), four, other, eight, inv]
        state = dict(production_project_id="p", decisions=[])
        tid = "N2D-P10-T03"
        prefix = ("visual-asset-prompt-design / N2D-P10-T03 → visual-asset-prompt-design/"
                  "references/asset-image-layout-and-purity.md#N2D-P10-TPL-CHAR-")
        def check(board, ident, templates="48"):
            context = dict(character_board=board, group_board=False, appearance_variant=False)
            if board == "char-8":
                context["identity_master_state"] = "existing"
            job = dict(context=context, objects=[dict(id=ident, kind="image_target")])
            current = dict(task=tid, context=context, request=job)
            contexts = artifact_contexts(ROOT, {}, state, "w", rows, path, unit="EP0001", current=current)
            body = "权威源：" + "；".join(prefix + n for n in templates) + "\n输入来源：剧本 v1\n类型信息：模板 剧本 设计 母版 参考 状态"
            proof = []
            issues = artifact_provenance_issues(body, "asset_supplement", path, contexts=contexts,
                                                rows=rows, evidence=proof)
            return issues, proof
        for board, ident in (("char-4", "M"), ("char-8", "D")):
            issues, proof = check(board, ident)
            self.assertEqual(issues, [])
            self.assertEqual([w["figure"] for w in proof[0]["witnesses"]], [1, 2])
            self.assertEqual(proof[1]["witnesses"][0]["master_figure"], 1)
            self.assertEqual([w["source"]["record_id"] for claim in proof for w in claim["witnesses"]
                              if w["origin"] == "request"], [ident])
        self.assertIn("missing N2D-P10-TPL-CHAR-8", str(check("char-4", "M", "4")[0]))
        fake = dict(context=dict(character_board="char-8"), objects=[dict(id="M", kind="image_target")])
        self.assertEqual(list(request_targets(tid, ["image_target"], rows, fake)), [])
        # A shared document supports its header but does not expand a unit's task.
        eight["payload"]["unit_ids"] = ["EP0002"]
        issues, claims = check("char-8", "D")
        self.assertFalse(issues)
        self.assertEqual(claims[1]["witnesses"][0]["origin"], "target")
        four["payload"]["unit_ids"] = ["EP0001"]
        with self.assertRaises(Error) as error:
            check("char-4", "M")
        self.assertEqual(error.exception.code, "P10-FIGURE-UNIT")
        four["payload"]["unit_ids"] = ["EP0002"]
        four["source_locator"]["path"] = "P10-assets/w/characters/private.md"
        with self.assertRaises(Error) as error:
            check("char-4", "N")
        self.assertEqual(error.exception.code, "CONTEXT_REQUIRED")
        four["source_locator"]["path"] = path
        del four["payload"]["unit_ids"], eight["payload"]["unit_ids"]
        # A local attribution cannot borrow another heading's valid witness.
        contexts = artifact_contexts(ROOT, {}, state, "w", rows, path, unit="EP0001")
        body = ("权威源：" + prefix + "4\n输入来源：剧本 v1\n类型信息：模板 剧本 设计 母版 参考 状态"
                + "\n### M\n本对象权威源：" + prefix + "8")
        self.assertIn("CONDITION_NOT_MET", str(artifact_provenance_issues(
            body, "asset_supplement", path, contexts=contexts, rows=rows)))
        eight["payload"]["source_refs"] = [ref("N")]
        with self.assertRaises(Error) as error:
            check("char-4", "M")
        self.assertEqual(error.exception.code, "IDENTITY_MASTER_MISMATCH")
        for change in (dict(revision="old"), dict(sha256="old"), dict(artifact_id="wrong"),
                       dict(scope=dict(scope, workline="other"))):
            eight["payload"]["source_refs"] = [dict(ref("M"), **change)]
            with self.assertRaises(Error):
                check("char-8", "D")
        rows.remove(eight)
        self.assertIn("CONDITION_NOT_MET", str(check("char-4", "M")[0]))
        self.assertEqual(check("char-4", "M", "4")[0], [])

    def test_shared_contract_is_assembled_and_names_typed_fields(self):
        content = resource("production-delivery-contract")["content"]
        self.assertIn("制作产物文档头（人读）", content)
        for phrase in ("权威源", "输入来源", "资产引用", "不写空栏", "可复制纯文本提示词块外",
                       "`visual-asset-prompt-design` style.md", "`storyboard-development` 场分镜", "`shot-prompt-design` UNIT-wiring.md",
                       "`audio-editing-design` voice-profiles.md", "`ai-production-prompt-development` delivery.md"):
            self.assertIn(phrase, content)

    def test_each_production_stage_skill_points_to_the_shared_header_contract(self):
        for skill in ("visual-asset-prompt-design", "storyboard-development", "shot-prompt-design",
                      "audio-editing-design", "ai-production-prompt-development"):
            text = (ROOT / ".agents/skills" / skill / "SKILL.md").read_text(encoding="utf-8")
            with self.subTest(skill=skill):
                self.assertIn("正式产物文档头", text)
                self.assertIn("p0-production-contract.md", text)

    def test_runtime_skill_package_has_no_development_batch_metadata(self):
        patterns = [
            re.compile(r"(?<![A-Za-z0-9])I0\d(?![0-9A-Za-z])"),
            re.compile(r"docs/implementation|tests/"),
            re.compile(r"#(?:690|712|723|738|740)(?![0-9])"),
            re.compile(r"§(?:3\.2\.1|4\.3|5\.1|5\.3|6\.1|12)(?![0-9])"),
        ]
        for path in sorted((ROOT / ".agents/skills").rglob("*")):
            if not path.is_file() or path.suffix not in (".md", ".py", ".json"):
                continue
            for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
                if "指南 §" in line:  # external model guide citations are not development labels
                    continue
                for pattern in patterns:
                    found = pattern.search(line)
                    self.assertIsNone(found, "%s:%d has development metadata %r" %
                                      (path.relative_to(ROOT), line_number, found.group(0) if found else None))


if __name__ == "__main__":
    unittest.main()
