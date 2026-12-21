from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1] / "plugins/kobo/skills/kobo"


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


class SkillDocTest(unittest.TestCase):
    def test_frontmatter(self):
        m = re.match(r"---\nname: kobo\ndescription: (.+)\n---\n", read(SKILL / "SKILL.md"))
        self.assertIsNotNone(m)
        self.assertLessEqual(len(m.group(1)), 1024)

    def test_references_exist_and_are_named(self):
        named = set(re.findall(r"`references/([\w-]+\.md)`", read(SKILL / "SKILL.md")))
        present = {p.name for p in (SKILL / "references").glob("*.md")}
        self.assertEqual(named, present)

    def test_no_traces_of_the_old_helper_program(self):
        for doc in [SKILL / "SKILL.md", *(SKILL / "references").glob("*.md")]:
            text = read(doc)
            for old in ("$KOBO", "scripts/kobo", "~/.kobo"):
                self.assertNotIn(old, text, f"{doc.name} still mentions {old}")

    def test_key_lives_in_the_work_folder_file(self):
        self.assertIn("kobo-ключ.txt", read(SKILL / "SKILL.md"))

    def template(self, kind: str) -> dict:
        text = read(SKILL / f"references/standard-{kind}.md")
        self.assertIn("2026-12-22-v6", text, "the template's version is named")
        self.assertNotIn("2026-12-07-v5", text, "no stale version is left")
        blocks = re.findall(r"```json\n(.*?)```", text, re.S)
        self.assertEqual(len(blocks), 1)
        return json.loads(blocks[0])

    def test_each_template_is_valid_form_content(self):
        for kind, size in (("gold", 60), ("silver", 10), ("bronze", 44)):
            content = self.template(kind)
            survey, choices = content["survey"], content["choices"]
            self.assertEqual(len(survey), size, kind)
            names = [q["name"] for q in survey]
            self.assertEqual(len(names), len(set(names)), "technical names are unique")
            lists = {c["list_name"] for c in choices}
            for i, q in enumerate(survey):
                self.assertNotIn("group", q["type"], "template questions stay out of groups")
                if q["type"].startswith("select"):
                    self.assertIn(q["select_from_list_name"], lists, q["name"])
                for col in ("label", "hint", "constraint_message"):
                    if col in q:
                        self.assertIn(col, content["translated"], q["name"])
                        self.assertEqual(len(q[col]), len(content["translations"]), q["name"])
                if "choice_filter" in q:
                    column = q["choice_filter"].split("=")[0].strip()
                    self.assertTrue(any(column in c for c in choices if c["list_name"] == q["select_from_list_name"]),
                                    q["name"])
                for col in ("relevant", "constraint", "choice_filter"):
                    for ref in re.findall(r"\$\{(\w+)\}", q.get(col, "")):
                        self.assertIn(ref, names[:i], f"{kind}: {q['name']} refers to an earlier question")
            for c in choices:
                self.assertEqual(len(c["label"]), len(content["translations"]), c["name"])

    def test_gold_is_the_household_template_with_an_idp_flag(self):
        text = read(SKILL / "references/standard-gold.md")
        self.assertTrue(text.startswith("# Золотий шаблон — домогосподарство\n"))
        survey = self.template("gold")["survey"]
        names = [q["name"] for q in survey]
        flag = survey[names.index("low_income") + 1]
        self.assertEqual(flag, {"type": "select_one", "select_from_list_name": "yesno", "name": "idp_household",
                                "label": ["Чи є в родині внутрішньо переміщені особи (ВПО)?"], "required": True})
        self.assertEqual(names[-1], "idp_household")
        self.assertIn("`idp_household`", text.split("## Правила")[0], "the summary table names it")

    def test_silver_and_bronze_use_the_dashboard_column_names(self):
        place = ["oblast", "district", "hromada", "settlement"]
        ages = {"children": ("boys_0_17", "girls_0_17"), "adults": ("men_18_59", "women_18_59"),
                "elderly": ("men_60_plus", "women_60_plus")}
        family = ["service_member_family", "veteran_family", "fallen_warrior_family", "missing_soldier_family",
                  "captivity_soldier_family"]
        event = ["event_name", "event_date", *place, "total_participants"]
        for group, genders in ages.items():
            own = ["idp", "disability", *(["large_family", "low_income", "orphans"] if group == "children" else []),
                   *family]
            event += [f"{group}_total", *genders, f"{group}_vulnerable", *(f"{group}_{x}" for x in own)]
        event.append("comments")
        self.assertEqual([q["name"] for q in self.template("bronze")["survey"]], event)
        self.assertEqual([q["name"] for q in self.template("silver")["survey"]],
                         ["reporting_start_date", "reporting_end_date", *place, "organization_full_name",
                          "organization_type", "cso_type", "members_count"])
        codes = lambda content, name: [c["name"] for c in content["choices"] if c["list_name"] == name]
        self.assertEqual(codes(self.template("silver"), "organization_type"), ["state", "cso"])
        self.assertEqual(codes(self.template("silver"), "cso_type"), ["ngo", "charitable", "religious", "other"])

    def test_place_questions_are_the_same_in_all_three_templates(self):
        levels = ("oblast", "district", "hromada", "settlement")
        def place(kind):
            content = self.template(kind)
            return ([q for q in content["survey"] if q["name"] in levels],
                    [c for c in content["choices"] if c["list_name"] in levels])
        self.assertEqual(place("silver"), place("gold"))
        self.assertEqual(place("bronze"), place("gold"))
        # people pick places from a dropdown, not a long column of radio buttons
        self.assertEqual({q.get("appearance") for q in place("gold")[0]}, {"minimal"})

    def test_skill_names_the_three_kinds_and_asks_which_one(self):
        text = read(SKILL / "SKILL.md")
        for kind in ("Золотий — людина або домогосподарство", "Срібний — організація", "Бронзовий — масовий захід",
                     "Яка це форма?", "Одна форма — один шаблон"):
            self.assertIn(kind, text)

    def test_every_form_gets_the_same_consent_question(self):
        row = ('{"type": "acknowledge", "name": "consent", "label": ["Натискаючи тут, я даю згоду на обробку моїх '
               'персональних даних"], "required": true}')
        json.loads(row)
        self.assertIn(row, read(SKILL / "SKILL.md"))
        self.assertIn(row, read(SKILL / "references/forms.md"), "the example form uses the same question")

    def test_a_form_without_project_gets_one_fixed_name(self):
        self.assertIn("рівно «Без проєкту»", read(SKILL / "SKILL.md"))

    def test_place_directory_is_whole_and_consistent(self):
        import csv
        with (SKILL / "references/geography.csv").open(encoding="utf-8", newline="") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(list(rows[0]), ["level", "code", "parent", "name", "category"])
        levels = ["oblast", "district", "hromada", "settlement"]
        counts = {lv: sum(r["level"] == lv for r in rows) for lv in levels}
        self.assertEqual(counts, {"oblast": 27, "district": 139, "hromada": 1769, "settlement": 29641})
        by = {r["code"]: r for r in rows}
        self.assertEqual(len(by), len(rows), "codes are unique")
        for r in rows:
            self.assertTrue(re.fullmatch(r"[A-Za-z0-9_]+", r["code"]), r)
            for v in r.values():
                self.assertNotRegex(v, r'[,"]', "the page helper splits lines on commas")
            if r["level"] == "oblast":
                self.assertEqual(r["parent"], "")
            else:
                self.assertEqual(by[r["parent"]]["level"], levels[levels.index(r["level"]) - 1], r)
        for kind in ("gold", "silver", "bronze"):
            for c in self.template(kind)["choices"]:
                if c["list_name"] in levels:
                    self.assertEqual(by[c["name"]]["level"], c["list_name"], "the sample uses directory codes")

    def test_page_helper_reads_the_directory_from_this_repository(self):
        url = re.search(r"const GEO_URL = '([^']+)';", read(SKILL / "references/api.md")).group(1)
        self.assertEqual(url, "https://raw.githubusercontent.com/alexshap2002/kobo-skill/main/"
                              "plugins/kobo/skills/kobo/references/geography.csv")


if __name__ == "__main__":
    unittest.main()
