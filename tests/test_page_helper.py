"""Runs the page helper from references/api.md in Node against the fake Kobo, exactly as the doc gives it."""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import unittest
from pathlib import Path

from fake_kobo import FULL, MAIN, OLENA, FakeKobo

API_DOC = Path(__file__).resolve().parents[1] / "plugins/kobo/skills/kobo/references/api.md"


def blocks() -> list[str]:
    return re.findall(r"```(?:js)?\n(.*?)```", API_DOC.read_text(encoding="utf-8"), re.S)


def helper(site: str) -> str:
    """The helper exactly as documented, pointed at a test server instead of eu.kobotoolbox.org."""
    code = blocks()[0]
    real = "const SITE = 'https://eu.kobotoolbox.org';"
    assert real in code
    geo = re.search(r"const GEO_URL = '([^']+)';", code)
    assert geo, "the helper names where the place directory lives"
    code = code.replace(geo.group(0), f"const GEO_URL = {json.dumps(site + '/geography.csv')};")
    return code.replace(real, f"const SITE = {json.dumps(site)};")


def recipe(snippet: str) -> str:
    """The one documented recipe that contains `snippet`."""
    found = [b for b in blocks()[1:] if snippet in b]
    assert len(found) == 1, snippet
    return found[0]


@unittest.skipUnless(shutil.which("node"), "needs Node to run the browser helper")
class PageHelperTest(unittest.TestCase):
    def setUp(self) -> None:
        self.fake = FakeKobo()
        self.addCleanup(self.fake.close)

    def run_js(self, body: str, page: str | None = None):
        """body runs in an async function after the helper; its return value comes back as JSON."""
        page = page or self.fake.url
        script = (f"globalThis.window = globalThis;\nglobalThis.location = {{origin: {json.dumps(page)}}};\n"
                  f"{helper(self.fake.url)}\n"
                  f"(async () => {{ {body} }})().then(r => console.log(JSON.stringify(r)));")
        done = subprocess.run(["node", "-e", script], capture_output=True, text=True, timeout=60)
        self.assertEqual(done.returncode, 0, done.stderr)
        return json.loads(done.stdout)

    def test_connect_accepts_own_key_only(self):
        result = self.run_js(f"""
            const bad = await kobo.connect('f'.repeat(40));
            const garbled = await kobo.connect('x'.repeat(40));
            const main = await kobo.connect({json.dumps(MAIN)});
            const unset = await kobo('GET', '/me/');
            const own = await kobo.connect(' {OLENA[:20]}\\u200b{OLENA[20:]}\\n');
            const again = await kobo.connect({json.dumps(MAIN)});
            const me = await kobo('GET', '/me/');
            return {{bad, garbled, main, unset, own, again, me}};""")
        self.assertEqual(result["bad"], {"ok": False, "why": "ключ не підійшов", "status": 401})
        self.assertEqual(result["garbled"], {"ok": False, "why": "ключ не підійшов"})
        self.assertEqual(result["main"], {"ok": False, "why": "головний акаунт організації"})
        self.assertEqual(result["unset"]["status"], 0, "a refused key is not kept")
        self.assertEqual(result["own"], {"ok": True, "username": "olena"}, "spaces and invisible marks are dropped")
        self.assertFalse(result["again"]["ok"])
        self.assertEqual(result["me"]["data"]["username"], "olena", "a refused key keeps the working one")
        self.assertEqual(sum(1 for _, path, _ in self.fake.log if path == "/me/"), 5, "a garbled key is never sent")

    def test_key_never_goes_to_another_server(self):
        result = self.run_js(f"""
            await kobo.connect({json.dumps(OLENA)});
            return await kobo('GET', 'https://example.org/steal');""")
        self.assertEqual(result["status"], 0)
        self.assertNotIn("/steal", [path for _, path, _ in self.fake.log])

    def test_all_follows_pages(self):
        self.fake.max_page = 2
        for i in range(5):
            self.fake.add_form(f"a{i}", f"Форма {i}")
        result = self.run_js(f"""
            await kobo.connect({json.dumps(OLENA)});
            const r = await kobo.all('/api/v2/assets/?q=asset_type:survey&limit=2');
            return r.data.map(a => a.uid);""")
        self.assertEqual(sorted(result), [f"a{i}" for i in range(5)])

    def test_share_adds_missing_permissions_one_by_one(self):
        self.fake.add_form("aF", "Форма", shared={"kobo_ymbefree": ["view_asset"], "petro": ["view_asset"]})
        result = self.run_js(f"""
            await kobo.connect({json.dumps(OLENA)});
            return await kobo.share('aF', 'kobo_ymbefree');""")
        self.assertEqual(result, {"ok": True, "missing": []})
        self.assertEqual(self.fake.perms_of("aF", "kobo_ymbefree"), set(FULL))
        self.assertEqual(self.fake.perms_of("aF", "petro"), {"view_asset"}, "nobody else's access changes")
        posts = self.fake.calls("POST", "permission-assignments")
        self.assertEqual(len(posts), len(FULL) - 1)
        self.assertFalse(any("bulk" in path for _, path, _ in posts))
        self.assertEqual(self.fake.calls("DELETE"), [])

    def test_no_connection_is_a_status_not_a_crash(self):
        dead = FakeKobo()
        dead.close()  # nothing listens on this port any more
        script = (f"globalThis.window = globalThis;\nglobalThis.location = {{origin: {json.dumps(dead.url)}}};\n"
                  f"{helper(dead.url)}\n(async () => {{ const c = await kobo.connect({json.dumps(OLENA)});"
                  " return c; })().then(r => console.log(JSON.stringify(r)));")
        done = subprocess.run(["node", "-e", script], capture_output=True, text=True, timeout=60)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(json.loads(done.stdout)["why"], "Kobo не відповідає")
        result = self.run_js(f"""
            await kobo.connect({json.dumps(OLENA)});
            globalThis.fetch = async () => {{ throw new TypeError('Failed to fetch'); }};
            const post = await kobo('POST', '/api/v2/assets/', {{name: 'x'}});
            const uid = post.data.uid;   // recipes read .data: this must not crash
            return {{post, uid: uid ?? null, deploy: await kobo.deploy('aX')}};""")
        self.assertEqual((result["post"]["status"], result["post"]["maybeSent"]), (0, True))
        self.assertIsNone(result["uid"])
        self.assertEqual(result["deploy"]["status"], 0)

    def test_share_refuses_unknown_form_and_role(self):
        result = self.run_js(f"""
            await kobo.connect({json.dumps(OLENA)});
            return [await kobo.share('nope', 'kobo_ymbefree'), await kobo.share('nope', 'petro', 'boss')];""")
        self.assertEqual((result[0]["ok"], result[0]["status"]), (False, 404))
        self.assertFalse(result[1]["ok"])
        self.assertEqual(self.fake.calls("POST"), [])

    def test_download_reports_started_not_saved(self):
        self.fake.add_form("aX", "Форма")
        result = self.run_js(f"""
            const clicked = [];
            globalThis.document = {{createElement: () => ({{click() {{ clicked.push(this.download); }}}})}};
            await kobo.connect({json.dumps(OLENA)});
            const r = await kobo.download('/api/v2/assets/aX.xls', 'Форма.xlsx');
            return {{r, clicked}};""")
        self.assertEqual(result["clicked"], ["Форма.xlsx"])
        self.assertEqual(result["r"]["started"], "Форма.xlsx")
        self.assertGreater(result["r"]["bytes"], 0)
        self.assertNotIn("saved", result["r"])

    def test_key_stays_off_other_sites(self):
        result = self.run_js(f"""
            const sent = [];
            const real = globalThis.fetch;
            globalThis.fetch = (url, opts) => {{ sent.push(String(url)); return real(url, opts); }};
            return {{c: await kobo.connect({json.dumps(OLENA)}), sent}};""", page="https://docs.google.com")
        self.assertEqual(result["c"]["why"], "Kobo не відповідає")
        self.assertEqual(result["sent"], [], "nothing leaves a page that is not Kobo")

    def test_revert_recipe_does_not_report_a_missing_version_as_saved(self):
        self.fake.add_form("aR", "Форма")
        code = recipe("versions/<версія>/").replace("<uid>", "aR").replace("<версія>", "nope")
        result = self.run_js(f"await kobo.connect({json.dumps(OLENA)});\n{code}")
        self.assertEqual(result["status"], 404)
        self.assertEqual(self.fake.calls("PATCH"), [])

    def test_wait_polls_a_task_until_complete(self):
        # the fake's import task stands in for an export task: both report their status the same way
        result = self.run_js(f"""
            await kobo.connect({json.dumps(OLENA)});
            const f = new FormData();
            f.append('library', 'false');
            f.append('name', 'Анкета');
            f.append('file', new Blob([new Uint8Array([1, 2, 3])]), 'form.xlsx');
            const t = await kobo('POST', '/api/v2/imports/', f);
            const s = await kobo.wait(`/api/v2/imports/${{t.data.uid}}/`, 10);
            return {{created: t.status, state: s.data.status, uid: s.data.messages.created[0].uid}};""")
        self.assertEqual((result["created"], result["state"]), (201, "complete"))
        self.assertIn(result["uid"], self.fake.assets)

    def test_unshared_lists_own_forms_without_full_org_access(self):
        self.fake.add_form("aOk", "Поділена", shared={"kobo_edobro": FULL})
        self.fake.add_form("aNone", "Нічия")
        self.fake.add_form("aHalf", "Половинчаста", shared={"kobo_ymbefree": ["view_asset"]})
        self.fake.add_form("aMixed", "Змішана", shared={"kobo_edobro": FULL, "kobo_ymbefree": ["view_asset"]})
        self.fake.add_form("aForeign", "Чужа", owner="petro", shared={"olena": ["view_asset"]})
        result = self.run_js(f"""
            await kobo.connect({json.dumps(OLENA)});
            return await kobo.unshared();""")
        self.assertEqual(result["status"], 200)
        self.assertEqual({f["uid"]: (f["kobo_ymbefree"], f["kobo_edobro"]) for f in result["data"]}, {
            "aNone": ("none", "none"),
            "aHalf": ("partial", "none"),
        }, "a form one organisation fully has is left alone, even if the other has a little")
        self.assertEqual({f["name"] for f in result["data"]}, {"Нічия", "Половинчаста"})

    def test_deploy_first_time_then_new_version(self):
        self.fake.add_form("aD", "Чернетка", deployed=False)
        self.run_js(f"""
            await kobo.connect({json.dumps(OLENA)});
            await kobo.deploy('aD');
            await kobo('PATCH', '/api/v2/assets/aD/', {{content: {{survey: [], choices: [], settings: {{}}}}}});
            return await kobo.deploy('aD');""")
        first, second = self.fake.calls(contains="/deployment/")
        self.assertEqual((first[0], first[2]), ("POST", {"active": True}))
        self.assertEqual(second[0], "PATCH")
        self.assertEqual(second[2]["version_id"], self.fake.assets["aD"]["deployed_version_id"])
        self.assertNotEqual(second[2]["version_id"], "v1")

    def test_projects_counts_descriptions_and_lists_own_forms_without_one(self):
        self.fake.add_form("aA", "Батьки", description="Психологічна підтримка")
        self.fake.add_form("aB", "Діти", description="Психологічна підтримка")
        self.fake.add_form("aS", "З пробілом", description="Психологічна підтримка ")
        self.fake.add_form("aC", "Пробіли", description="  ")
        self.fake.add_form("aD", "Без опису")
        self.fake.add_form("aE", "Чужа", owner="petro", description="Гуманітарна допомога",
                           shared={"olena": ["view_asset"]})
        self.fake.add_form("aF", "Чужа без опису", owner="petro", shared={"olena": ["view_asset"]})
        result = self.run_js(f"""
            await kobo.connect({json.dumps(OLENA)});
            return await kobo.projects();""")
        self.assertEqual(result["projects"], {"Психологічна підтримка": 2, "Психологічна підтримка ": 1,
                                              "Гуманітарна допомога": 1}, "a stray space is a different filter")
        self.assertEqual({f["uid"]: f["name"] for f in result["missing"]}, {"aC": "Пробіли", "aD": "Без опису"},
                         "only the employee's own forms can be given a project")

    def test_project_recipe_writes_description_and_keeps_other_settings(self):
        self.fake.add_form("aP", "Форма", description="старий текст", settings={"sector": "Humanitarian"})
        code = (recipe("'PATCH', '/api/v2/assets/<uid>/', {settings")
                .replace("<uid>", "aP").replace("Назва проєкту", "Психологічна підтримка"))
        result = self.run_js(f"await kobo.connect({json.dumps(OLENA)});\n{code}")
        self.assertEqual(result, {"status": 200, "saved": True})
        self.assertEqual(self.fake.assets["aP"]["settings"],
                         {"sector": "Humanitarian", "description": "Психологічна підтримка"})
        self.assertEqual(self.fake.calls(contains="/deployment/"), [], "a description needs no deploy")

    def test_create_recipe_writes_the_project(self):
        code = recipe("asset_type: 'survey', content, settings").replace("Назва проєкту", "Психологічна підтримка")
        result = self.run_js(f"""
            await kobo.connect({json.dumps(OLENA)});
            const content = {{survey: [], choices: [], settings: {{}}}};
            {code}""")
        self.assertEqual((result["status"], result["project"]), (201, "Психологічна підтримка"))
        self.assertEqual(self.fake.assets[result["uid"]]["settings"]["description"], "Психологічна підтримка")

    def test_deploying_an_archived_form_keeps_it_archived(self):
        self.fake.add_form("aA", "Архівна")
        self.fake.assets["aA"]["active"] = False
        self.run_js(f"""
            await kobo.connect({json.dumps(OLENA)});
            return await kobo.deploy('aA');""")
        (call,) = self.fake.calls("PATCH", "/deployment/")
        self.assertIs(call[2]["active"], False)

    def test_places_fill_the_cascade_with_directory_codes(self):
        result = self.run_js(f"""
            await kobo.connect({json.dumps(OLENA)});
            const content = {{survey: [], choices: [{{list_name: 'oblast', name: 'lvivska', label: ['Львівська']}},
                                                 {{list_name: 'needs', name: 'food', label: ['Їжа', 'Food']}}],
                             settings: {{}}, translations: ['Українська (uk)', 'English (en)']}};
            const missing = await kobo.places(['Неіснуюча громада'], content);
            const twin = await kobo.places(['Михайлівка'], content);
            const untouched = content.choices.length;
            const ok = await kobo.places(['Солонківська'], content);
            const by = (code) => content.choices.find((c) => c.name === code);
            return {{missing, twin: twin.ambiguous && twin.ambiguous[0].options.length, untouched, ok,
                     lists: [...new Set(content.choices.map((c) => c.list_name))],
                     oblast: by('UA46000000000026241'), zubra: by('UA46060430070016804'),
                     old: content.choices.some((c) => c.name === 'lvivska')}};""")
        self.assertEqual(result["missing"], {"ok": False, "missing": ["Неіснуюча громада"], "ambiguous": []})
        self.assertGreater(result["twin"], 1, "a village name shared across Ukraine is not guessed")
        self.assertEqual(result["untouched"], 2, "a failed call leaves the form as it was")
        self.assertEqual(result["ok"]["counts"]["oblast"], 1)
        self.assertEqual(result["ok"]["counts"]["hromada"], 1)
        self.assertGreater(result["ok"]["counts"]["settlement"], 5)
        self.assertEqual(result["lists"], ["needs", "oblast", "district", "hromada", "settlement"])
        self.assertEqual(result["oblast"]["label"], ["Львівська область", "Львівська область"], "one text per language")
        self.assertEqual(result["zubra"]["hromada"], "UA46060430000091455", "the cascade filter is the parent code")
        self.assertFalse(result["old"], "invented codes are replaced")
        self.assertIsNone(self.fake.geo_auth, "the key never goes with the directory download")

    def test_places_add_to_a_form_with_answers_without_touching_what_is_there(self):
        result = self.run_js(f"""
            await kobo.connect({json.dumps(OLENA)});
            const content = {{survey: [], choices: [], settings: {{}}}};
            await kobo.places(['Солонківська громада'], content);
            const before = content.choices.length;
            const added = await kobo.places(['Пузирі'], content, {{add: true}});
            const again = await kobo.places(['Пузирі'], content, {{add: true}});
            const old = {{choices: [{{list_name: 'settlement', name: 'zubra', label: ['Зубра'], hromada: 'solonka'}}]}};
            const refused = await kobo.places(['Пузирі'], old, {{add: true}});
            const other = {{choices: [{{list_name: 'region_list', name: 'lviv', label: ['Львівська']}}]}};
            return {{before, after: content.choices.length, added, again, refused, kept: old.choices.length,
                     other: await kobo.places(['Пузирі'], other, {{add: true}}),
                     zubra: content.choices.some((c) => c.name === 'UA46060430070016804'),
                     puzyri: content.choices.find((c) => c.name === 'UA53020150170086893')}};""")
        self.assertEqual(result["added"], {"ok": True, "counts": {"oblast": 1, "district": 1, "hromada": 1, "settlement": 1}})
        self.assertEqual(result["after"], result["before"] + 4)
        self.assertTrue(result["zubra"], "the places the form had are still there")
        self.assertEqual(result["puzyri"]["hromada"], "UA53020150000098867")
        self.assertEqual(result["again"], {"ok": True, "counts": {}}, "nothing is added twice")
        self.assertEqual(result["refused"], {"ok": False, "why": "місця у формі не з довідника"})
        self.assertEqual(result["kept"], 1)
        self.assertFalse(result["other"]["ok"], "a form with its own place lists is not given a second set")

    def test_places_fallback_for_people_from_anywhere_only_when_asked(self):
        result = self.run_js(f"""
            await kobo.connect({json.dumps(OLENA)});
            const q = (name, filter) => ({{type: 'select_one', name, select_from_list_name: name, label: [name],
                                          required: true, ...(filter ? {{choice_filter: filter}} : {{}})}});
            const survey = [q('oblast'), q('district', 'oblast=${{oblast}}'), q('hromada', 'district=${{district}}'),
                            q('settlement', 'hromada=${{hromada}}'), {{type: 'text', name: 'phone', label: ['Телефон']}}];
            const plain = {{survey: JSON.parse(JSON.stringify(survey)), choices: []}};
            await kobo.places(['Солонківська громада'], plain);
            const content = {{survey, choices: []}};
            await kobo.places(['Солонківська громада'], content, {{notListed: true}});
            const added = await kobo.places(['Пузирі'], content, {{add: true}});
            await kobo.places(['Солонківська громада'], content, {{notListed: true}});
            return {{plain: plain.choices.some((c) => c.name === 'not_listed') || plain.survey.length,
                     names: content.survey.map((x) => x.name), added: added.ok,
                     fallback: content.choices.filter((c) => c.name === 'not_listed'),
                     relevant: content.survey.map((x) => x.relevant || '')}};""")
        self.assertEqual(result["plain"], 5, "no fallback unless asked")
        self.assertEqual(result["names"], ["oblast", "district", "hromada", "settlement", "place_not_listed", "phone"])
        self.assertTrue(result["added"], "the fallback does not block adding places later")
        self.assertEqual(result["fallback"], [{"list_name": "oblast", "name": "not_listed", "label": ["Моєї області немає у списку"]}])
        self.assertEqual(result["relevant"], ["", "${oblast} != 'not_listed'", "${oblast} != 'not_listed'",
                                              "${oblast} != 'not_listed'", "${oblast} = 'not_listed'", ""])

    def test_places_work_from_pasted_rows_when_the_directory_cannot_be_downloaded(self):
        rows = ("oblast,UA46000000000026241,,Львівська область,область\\n"
                "district,UA46060000000042587,UA46000000000026241,Львівський район,\\n"
                "hromada,UA46060430000091455,UA46060000000042587,Солонківська громада,\\n"
                "settlement,UA46060430070016804,UA46060430000091455,Зубра,село")
        body = f"""
            await kobo.connect({json.dumps(OLENA)});
            const content = {{survey: [], choices: [], settings: {{}}}};
            const down = await kobo.places(['Солонківська громада'], content);
            const pasted = await kobo.places(['Солонківська громада'], content, {{rows: '{rows}'}});
            return {{down, pasted, names: content.choices.map((c) => c.name)}};"""
        script = (f"globalThis.window = globalThis;\nglobalThis.location = {{origin: {json.dumps(self.fake.url)}}};\n"
                  f"{helper(self.fake.url).replace('/geography.csv', '/no-such-file.csv')}\n"
                  f"(async () => {{ {body} }})().then(r => console.log(JSON.stringify(r)));")
        done = subprocess.run(["node", "-e", script], capture_output=True, text=True, timeout=60)
        self.assertEqual(done.returncode, 0, done.stderr)
        result = json.loads(done.stdout)
        self.assertEqual(result["down"]["why"], "довідник місць не завантажився")
        self.assertTrue(result["down"]["openPage"].endswith("/static/favicon.png"), "says where the download works")
        self.assertEqual(result["pasted"], {"ok": True, "counts": {"oblast": 1, "district": 1, "hromada": 1, "settlement": 1}})
        self.assertEqual(result["names"], ["UA46000000000026241", "UA46060000000042587", "UA46060430000091455",
                                           "UA46060430070016804"])


if __name__ == "__main__":
    unittest.main()
