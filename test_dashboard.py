import unittest

from editor import edition, tag_cost


class CalendarTests(unittest.TestCase):
    def test_no_title_only_or_recycled_source(self):
        from unittest.mock import patch
        from editor import evidence
        self.assertFalse(evidence("What if gravity disappeared?", "Subscribe now!"))
        self.assertTrue(all(r.get("pending") for r in edition("2030-01-02",[],[])["items"]))
        video=dict(video="bJ_F765NMD0",original="What if gravity disappeared?",
                   name="Channel",lines=["a","b","c","d"])
        feed=[dict(name="Channel",channel="id",seen=1,videos=[video])]
        with patch("editor.from_video") as writer:
            self.assertTrue(all(r.get("pending") for r in edition("2030-01-02",feed,[],object(),{"bJ_F765NMD0"})["items"]))
            writer.assert_not_called()

    def test_calendar(self):
        import json
        from pathlib import Path
        rows=json.loads(Path("editions/2026-12-15.json").read_text(encoding="utf8"))["items"]
        self.assertEqual(len({r["source"]["video"] for r in rows[:3]}),3)
        for row in rows:
            self.assertTrue(row["source"]["analysis"])
            self.assertEqual(tag_cost(row["tags"]),row["tagCost"])
            self.assertTrue(row.get("script") or not row.get("reviewed"))

    def test_channel(self):
        from dashboard import CHANNEL, parse_feed

        xml = f"""<feed xmlns="http://www.w3.org/2005/Atom" xmlns:yt="http://www.youtube.com/xml/schemas/2015">
        <yt:channelId>{CHANNEL[2:]}</yt:channelId>
        <entry><yt:channelId>{CHANNEL}</yt:channelId><yt:videoId>0123456789A</yt:videoId>
        <title>Тест</title><published>2026-12-12T22:00:00+00:00</published></entry></feed>"""
        self.assertEqual(parse_feed(xml)[0]["date"], "2026-12-13T01:00:00+03:00")
        self.assertEqual(parse_feed(xml.replace("0123456789A", "bad")), [])
        with self.assertRaises(ValueError):
            parse_feed(xml.replace(CHANNEL[2:], "wrong"))

    def test_existing_day_is_stable(self):
        from datetime import date
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from unittest.mock import patch

        from editor import issue_history

        with (
            TemporaryDirectory() as tmp,
            patch(
                "editor.scan",
                return_value={"name": "test", "channel": "id", "seen": 0, "hits": []},
            ) as scan,
            patch.dict("os.environ", {"EDITOR_READY": "0"}),
        ):
            today = date(2031, 1, 1)
            first = issue_history(today, [], Path(tmp))
            scan.reset_mock()
            self.assertEqual(issue_history(today, [], Path(tmp)), first)
            self.assertFalse(scan.called)
            self.assertEqual(first[0]["day"], "2031-01-02")

    def test_model_failure(self):
        from unittest.mock import Mock

        from editor import from_video

        model = Mock()
        model.create_chat_completion.side_effect = TimeoutError()
        with self.assertRaises(TimeoutError):
            from_video(model,dict(original="What if?",lines=[]),[],12)

    def test_reject_contradiction(self):
        from unittest.mock import Mock
        from editor import review
        m=Mock()
        m.create_chat_completion.return_value={"choices":[{"message":{"content":'{"reason":"Звонок пропал без объяснения после включения громкости","verdict":"БРАК"}'}}]}
        self.assertFalse(review(m,"Часы",["Макс включил звук."],123))

    def test_archived_jump_shorts_cover(self):
        import json
        import struct
        from pathlib import Path
        from tempfile import TemporaryDirectory

        from identity import cover

        archive = Path(__file__).parent / "editions" / "2026-12-15.json"
        items = json.loads(archive.read_text(encoding="utf-8"))["items"]
        row = next(item for item in items if item["id"] == "2026-12-15-1")
        self.assertEqual((row["format"], row["scene"]), ("Shorts", "jump"))
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            cover(row, root)
            with (root / row["cover"]).open("rb") as png:
                header = png.read(24)
            self.assertEqual(header[:8], b"\x89PNG\r\n\x1a\n")
            self.assertEqual(header[12:16], b"IHDR")
            self.assertEqual(struct.unpack(">II", header[16:24]), (1080, 1920))

    def test_story_frames(self):
        import art
        for scene in ("basket","jump"):
            surf=art.sk.Surface(540,960)
            art.c=surf.getCanvas()
            for i in range(9):
                art.experiment(scene,i,.5,3+i,.4)

    def test_partial_day_resumes_only_drafts(self):
        from editor import complete
        from unittest.mock import patch
        day="2032-03-04"
        old={"items":[dict(id=f"{day}-{i}",title=str(i),source={"video":"abc"},script=["done"],reviewed=True) for i in range(7)]}
        old["items"][2].pop("script")
        old["items"][2].pop("reviewed")
        self.assertFalse(complete(old))
        with patch("editor.dialogue",side_effect=lambda llm,r,seed:r.update(script=["fixed"],reviewed=True)) as write:
            new=edition(day,[],[],object(),previous=old)
            self.assertEqual(write.call_count,1)
            self.assertEqual(new["items"][0]["script"],["done"])
            self.assertEqual(new["items"][2]["script"],["fixed"])
            self.assertTrue(complete(new))

    def test_all_slots(self):
        import json,art
        from pathlib import Path
        from cloud import script
        from editor import TIMES,LONG,complete
        day=json.loads(Path("editions/2026-12-15.json").read_text(encoding="utf8"))
        self.assertTrue(complete(day))
        self.assertEqual(len(set(TIMES)),7)
        for i,row in enumerate(day["items"]):
            self.assertEqual(TIMES[i],row["time"])
            self.assertEqual(i in LONG,row["format"]=="7–10 мин")
            lines=script(row,i)
            if i>=3:
                wide=i in LONG
                w,h=(960,540) if wide else (540,960)
                surface=art.sk.Surface(w,h)
                art.c=surface.getCanvas()
                for j,(who,line) in enumerate(lines):
                    art.stage(row,j,1,.5,line,who,.5,wide)
                    art.subtitles(line,.6,who,w,h,wide,.1)
        with self.assertRaises(ValueError):script(day["items"][5],6)
        with self.assertRaises(ValueError):script(dict(day["items"][6],reviewed=False),6)

    def test_next_edition(self):
        import json
        from pathlib import Path
        from cloud import script
        from editor import complete,tag_cost
        d=json.loads(Path("editions/2026-12-17.json").read_text(encoding="utf8"))
        self.assertTrue(complete(d))
        for i,r in enumerate(d["items"]):
            self.assertEqual(len(script(r,i)),len(r["shots"]))
            self.assertEqual(r["tagCost"],tag_cost(r["tags"]))

    def test_public_measurements(self):
        from datetime import UTC,datetime,timedelta
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from dashboard import observations
        start=datetime(2026,12,15,tzinfo=UTC)
        record=dict(video="some-video",date=start.isoformat(),views=10,title="Example")
        with TemporaryDirectory() as tmp:
            path=Path(tmp)/"a.json"
            self.assertEqual(observations([record],start,path),[])
            got=observations([record],start+timedelta(hours=25),path)
            self.assertEqual(got[0]["hours"],25)
            self.assertEqual(observations([dict(record,views=200)],start+timedelta(hours=29),path),got)
            self.assertEqual(observations([],start+timedelta(days=29),path),[])

    def test_vetted_reserve(self):
        from editor import reserve_cards
        seen=set()
        used=[]
        a=reserve_cards("2032-04-04",None,seen,used,{})
        self.assertEqual(len(seen),2)
        b=reserve_cards("2032-04-05",None,seen,used,{})
        self.assertEqual(len(seen),4)
        self.assertEqual(a,reserve_cards("2032-04-04",a,seen,used,{}))
        self.assertFalse(any(row.get("reviewed") for row in b["items"]))

    def test_science_panels(self):
        import art
        surface=art.sk.Surface(540,960)
        art.c=surface.getCanvas()
        for word,shot in [("небоскрёб","tower"),("прилив","tide"),("Луна","moon"),("шар","ball")]:
            self.assertEqual(art.shot_for(word,"Земля"),shot)
            art.demonstration(shot,230,200,.5,2,3)

    def test_companions(self):
        from editor import reserve_cards,companion,PARENT,similar
        from cloud import script
        used=[]
        day="2032-04-04"
        issue=reserve_cards(day,None,set(),used,{})
        for i,j in PARENT.items():
            parent=issue["items"][j]
            r=companion(day,i,parent,used)
            self.assertTrue(script(r,i))
            self.assertEqual(r["source"],parent["source"])
            self.assertFalse(similar(r["title"],used))
            used.append(r["title"])
            self.assertEqual(r["related"],parent["id"])

    def test_calendar_recovery(self):
        from datetime import date
        from editor import next_target
        today=date(2032,4,4)
        self.assertEqual(next_target(today,[],4),"2032-04-04")
        self.assertEqual(next_target(today,[],11),"2032-04-05")
        rows=[dict(reviewed=True,script=["ok"],source={"video":"abc"})]*7
        records=[dict(day="2032-04-0"+str(n),items=rows) for n in (4,5,6)]
        self.assertIsNone(next_target(today,records,4))
        self.assertEqual(next_target(today,records[:2],4),"2032-04-06")


class PublishingTests(unittest.TestCase):
    def test_delivery_metadata(self):
        import json
        from pathlib import Path
        for day in (16,17):
            for row in json.loads(Path(f"editions/2026-12-{day}.json").read_text(encoding="utf8"))["items"]:
                public=row["description"]
                for own in ("GJQASLc32ic","v9jvTcLpw3I","cWDXjZ2ok5Q","ob9TVV2qvY0"):
                    public=public.replace("https://youtu.be/"+own+"\n","")
                self.assertNotRegex(public.lower(),r"вдохнов|по мотивам|https?://")
                self.assertNotIn("\\n",public)
                self.assertGreater(len(row["description"]),320)
                self.assertTrue(490<=tag_cost(row["tags"])<=500)
                self.assertEqual(len(row["tags"]),len(set(row["tags"])))
                self.assertTrue(row["source"]["analysis"])

    def test_spoken_ru(self):
        from sound import spoken_ru
        self.assertEqual(spoken_ru("От Земли до Луны."),"От Земли́ до Луны́.")
        self.assertEqual(spoken_ru("Две луны. Уровень воды."),"Две луны. Уровень воды́.")

    def test_full_hd_budget(self):
        from cloud import video_budget, AUDIO_KBPS, UPLOAD_LIMIT
        for seconds in (*range(20,61), *range(420,601)):
            rate=video_budget(seconds)
            self.assertGreaterEqual(rate,500)
            self.assertLessEqual(((seconds+2)*rate+seconds*AUDIO_KBPS)*125,UPLOAD_LIMIT-2_000_000)

    def test_distinct_short_stories(self):
        import json
        from pathlib import Path
        from editor import LONG
        rows=json.loads(Path("editions/2026-12-17.json").read_text(encoding="utf8"))["items"]
        shorts=[r for i,r in enumerate(rows) if i not in LONG]
        self.assertEqual(len({r["source"]["video"] for r in shorts}),5)
        self.assertEqual(len({r["shots"][0] for r in shorts}),5)
        for r in rows:
            self.assertNotIn("\\n",r["description"])
            self.assertIn("\n\n",r["description"])

    def test_ranked_short_evidence(self):
        from editor import scan
        from unittest.mock import patch
        from io import BytesIO
        entries="".join(f'<entry><videoId>{i:011}</videoId><title>{t}</title><link href="https://www.youtube.com/shorts/{i:011}"/><statistics views="{v}"/></entry>' for i,(t,v) in enumerate([("Random",10),("Unknown",20),("Other",100000),("Hollow Mask Illusion",900000)]))
        with patch("editor.urllib.request.urlopen",return_value=BytesIO(f'<feed><channelId>abc</channelId>{entries}</feed>'.encode())):
            data=scan(("abc","Example"))
        self.assertEqual(len(data["trends"]),2)
        self.assertEqual(len(data["videos"]),1)
        self.assertEqual(data["videos"][0]["visual"],"mask")

