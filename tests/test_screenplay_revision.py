if __package__:
    from .test_screenplay_publication import Project, B
else:
    from test_screenplay_publication import Project, B


class Revision(Project):
    def test_one_grant_one_candidate_and_unchanged_context(self):
        old = "SC01 日\n甲：请你将钥匙还给我。\n乙锁门。"
        new = old.replace("请你将钥匙还给我。", "钥匙。还我。")
        before = {B: dict(self.put("草稿/分集/EP0002/正文/v001/剧本.md", old), version="v001")}
        review = self.put("评审/批次/B0001/R001/审稿意见.md", "说话过于客气，甲急于进门")
        grant = self.proof("精修", before, "精修", "返修", ranges={B: [2, 2]}, review=review)
        args = dict(before=before, decision=grant, apply=True)
        path = "草稿/分集/EP0002/正文/v002/剧本.md"
        bad = {B: dict(self.put(path, new.replace("锁门", "开门")), version="v002")}
        self.call("revise", 2, items=bad, **args)
        good = {B: dict(self.put(path, new), version="v002")}
        clean = self.call("revise", items=good, **args)
        self.assertEqual(self.call("revise", items=good, **args), clean)
        third = {B: dict(self.put(path.replace("v002", "v003"), old), version="v003")}
        self.call("revise", 2, items=third, **args)
        self.assertEqual((self.root / before[B]["file"]).read_text(encoding="utf-8"), old)
        self.assertFalse((self.root / "定稿").exists())
        self.assertFalse((self.root / "评审/批次/B0001/R002").exists())
        self.put(review["file"], "擅改意见")
        self.call("revise", 2, items=good, **args)

    def test_rewrite_requires_fresh_decision_after_new_loss(self):
        before = {B: dict(self.put("旧.md", "乙先见到账簿才知欠款。"), version="v001")}
        review = self.put("审稿意见.md", "缩短查账经过，保留知情时点")
        new = {B: dict(self.put("新.md", "乙到场便报出欠款。"), version="v002")}
        grant = self.proof("重写", before, "重写", "返修", review=review)
        out = self.call("revise", decision=grant, before=before, items=new, apply=True)
        self.assertEqual(out["professional"], "NOT_EVALUATED")
        self.call("revise", 2, decision=grant, before=new, items=before, apply=True)
        self.assertFalse((self.root / "定稿").exists())
