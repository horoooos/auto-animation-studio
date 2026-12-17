"""Public readiness must follow the immutable archive render policy."""
from copy import deepcopy
from io import BytesIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock, patch

from cloud import Handler, ready_archive, render_receipt, script, verify_artifact
from dashboard import render_slots
from editor import ARCHIVE_RENDER_DIGESTS, TIMES, archive_render_digest, archived_render_input


class RenderSlotsTests(unittest.TestCase):
    def setUp(self):
        self.day = "2026-12-17"
        self.row = self.edition(self.day)["items"][0]

    @staticmethod
    def edition(day):
        return json.loads(Path(f"editions/{day}.json").read_text(encoding="utf-8"))

    def states(self, rows, day=None):
        return [s["state"] for s in render_slots(dict(day=day or self.day,items=rows))]

    def test_all_exact_archive_inputs_are_still_accepted(self):
        all_ids=set()
        for day in ("2026-12-15","2026-12-16","2026-12-17"):
            issue=self.edition(day)
            self.assertEqual(self.states(issue["items"],day),["ready"]*7)
            for slot,row in enumerate(issue["items"]):
                all_ids.add(row["id"])
                self.assertEqual(row["time"],TIMES[slot])
                self.assertTrue(archived_render_input(row,slot))
                self.assertEqual(archive_render_digest(row,slot),ARCHIVE_RENDER_DIGESTS[row["id"]])
                self.assertTrue(script(row,slot))
        self.assertEqual(all_ids,set(ARCHIVE_RENDER_DIGESTS))

    def test_canonical_reordering_preserves_hash_but_mutation_fails(self):
        row=self.row
        self.assertEqual(script(dict(reversed(list(row.items()))),0),script(row,0))
        for change in (
            dict(time="13:02"),
            dict(title=row["title"]+"!"),
            dict(script=[row["script"][0]+"!",*row["script"][1:]]),
            dict(id="2037-01-02-0"),
            dict(id="2026-12-16-0"),
            dict(source=dict(row["source"],mode="unrecognized")),
            dict(approval={"approved":True}),
        ):
            with self.subTest(change=change):
                mutated=dict(row,**change)
                self.assertFalse(archived_render_input(mutated,0))
                with self.assertRaisesRegex(ValueError,"Archive input required"):
                    script(mutated,0)
        self.assertEqual(self.states([dict(row,time="13:02")])[0],"archive_only")
        self.assertEqual(self.states([dict(row,id=self.day+"-1")])[0],"invalid")
        with self.assertRaisesRegex(ValueError,"Archive input required"):
            script(row,1)

    def test_projected_schedule_preserves_pending_and_input(self):
        rows=[self.row,dict(id=self.day+"-1",title="",pending=True),
              dict(id=self.day+"-2",title="Идея",format="7–10 мин")]
        original=deepcopy(rows)
        got=render_slots(dict(day=self.day,items=rows))
        self.assertEqual([s["state"] for s in got],["ready","empty","no_script"]+["empty"]*4)
        self.assertEqual(min(got,key=lambda s:s["time"])["id"],self.day+"-3")
        self.assertEqual(rows,original)

    def test_future_post_cannot_enqueue_a_movie(self):
        handler=object.__new__(Handler)
        handler.path="/build/3"
        handler.send=Mock()
        with patch("cloud.today",return_value="2037-01-02"),patch("cloud.threading.Thread") as build:
            handler.do_POST()
        build.assert_not_called()
        handler.send.assert_called_once_with({"state":"blocked","reason":"archive_only"},409)

    def test_machine_receipt_binds_files_but_does_not_authorize_release(self):
        with TemporaryDirectory() as tmp:
            folder=Path(tmp)
            for name in ("episode.mp4","cues.json","captions.srt","cover.png","info.json","duration"):
                (folder/name).write_bytes(("fixture "+name).encode())
            (folder/"info.json").write_text(json.dumps(self.row),encoding="utf-8")
            cues=[[i,i+.5,who,line] for i,(who,line) in enumerate(script(self.row,0))]
            (folder/"cues.json").write_text(json.dumps(cues),encoding="utf-8")
            receipt=render_receipt(folder,self.row,0)
            self.assertIs(receipt["independentReleaseReview"],False)
            self.assertIn("cues.json",receipt["artifacts"])
            mp4=receipt["artifacts"]["episode.mp4"]
            matching=BytesIO((folder/"episode.mp4").read_bytes())
            self.assertTrue(verify_artifact(matching,mp4))
            self.assertEqual(matching.tell(),0)
            self.assertFalse(verify_artifact(BytesIO(b"a different fixture version"),mp4))
            key=self.row["id"]
            with patch.dict("cloud.jobs",{key:"ready"},clear=True),patch.dict("cloud.receipts",{},clear=True):
                self.assertIsNone(ready_archive(key))
                with patch.dict("cloud.receipts",{key:dict(receipt,archiveInputSha256="0"*64)}):
                    self.assertIsNone(ready_archive(key))
                with patch.dict("cloud.receipts",{key:receipt}):
                    self.assertEqual(ready_archive(key),receipt)
            cues[0][-1] += " changed"
            (folder/"cues.json").write_text(json.dumps(cues),encoding="utf-8")
            with self.assertRaisesRegex(ValueError,"Render artifacts do not match"):
                render_receipt(folder,self.row,0)

    def test_no_production_status_for_pilots(self):
        self.assertEqual(render_slots(dict(day="2026-12-14",items=[])),[])
