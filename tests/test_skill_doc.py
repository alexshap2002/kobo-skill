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
        for kind, size in (("gold", 60), ("person", 8), ("silver", 10), ("bronze", 44)):
            content = self.template(kind)
            survey, choices = content["survey"], content["choices"]
            self.assertEqual(len(survey), size, kind)
            names = [q["name"] for q in survey]
            self.assertEqual(len(names), len(set(names)), "technical names are unique")
            lists = {c["list_name"] for c in choices}
            for i, q in enumerate(survey):
                self.assertNotIn("group", q["type"], "the template JSON itself is flat")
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

    def test_place_questions_are_the_same_in_all_four_templates(self):
        levels = ("oblast", "district", "hromada", "settlement")
        def place(kind):
            content = self.template(kind)
            return ([q for q in content["survey"] if q["name"] in levels],
                    [c for c in content["choices"] if c["list_name"] in levels])
        for kind in ("person", "silver", "bronze"):
            self.assertEqual(place(kind), place("gold"), kind)
        # people pick places from a dropdown, not a long column of radio buttons
        self.assertEqual({q.get("appearance") for q in place("gold")[0]}, {"minimal"})

    def test_skill_names_the_four_kinds_and_asks_which_one(self):
        text = read(SKILL / "SKILL.md")
        for kind in ("Золотий — людина", "Золотий — домогосподарство", "Срібний — організація",
                     "Бронзовий — масовий захід", "Яка це форма?", "Одна форма — один шаблон",
                     "## Чотири шаблони форми", "`references/standard-person.md`"):
            self.assertIn(kind, text)
        for stale in ("Три шаблони", "три шаблони", "трьох шаблонах", "Золотий — людина або домогосподарство"):
            self.assertNotIn(stale, text)
        question = text.split("Яка це форма?")[1].split("Якщо вид видно")[0]
        for answer in ("людина", "домогосподарство", "організація", "масовий захід", "інша"):
            self.assertIn(answer, question)
        for doc in (SKILL / "references").glob("*.md"):
            self.assertNotIn("Три шаблони", read(doc), doc.name)

    def test_household_subgroups_cannot_exceed_their_group(self):
        """The hub rejects a whole family when a subgroup is larger than its group."""
        totals = ("boys_0_17", "girls_0_17", "men_18_59", "women_18_59", "men_60_plus", "women_60_plus")
        checked = 0
        for q in self.template("gold")["survey"]:
            total = next((x for x in totals if q["name"].endswith("_" + x)), None)
            if total:
                self.assertEqual(q["constraint"], ". >= 0 and . <= ${%s}" % total, q["name"])
                checked += 1
        self.assertEqual(checked, 44)

    def test_person_template_is_one_person_with_fixed_category_lists(self):
        text = read(SKILL / "references/standard-person.md")
        self.assertTrue(text.startswith("# Золотий шаблон — людина\n"))
        content = self.template("person")
        survey = content["survey"]
        self.assertEqual([q["name"] for q in survey], ["oblast", "district", "hromada", "settlement",
                                                       "date_of_birth", "gender", "vulnerability", "military_status"])
        gold = {q["name"]: q for q in self.template("gold")["survey"]}
        for q in survey[:6]:
            self.assertEqual(q, gold[q["name"]], q["name"])
        gold_choices = [c for c in self.template("gold")["choices"] if c["list_name"] in
                        ("oblast", "district", "hromada", "settlement", "gender")]
        self.assertEqual([c for c in content["choices"] if c["list_name"] in
                          ("oblast", "district", "hromada", "settlement", "gender")], gold_choices)
        codes = lambda name: [c["name"] for c in content["choices"] if c["list_name"] == name]
        status = ["service_member", "veteran", "fallen_warrior", "missing_soldier", "captivity_soldier"]
        self.assertEqual(codes("vulnerability_child"), ["idp", "disability", "special_educational_needs", "orphan",
                                                        "large_family", "low_income_family",
                                                        "military_veteran_family", "none"])
        self.assertEqual(codes("vulnerability_adult"), ["idp", "disability", "military_veteran_family",
                                                        "self_service_member", "self_veteran", "none", "prefer_not"])
        self.assertEqual(codes("military_status_child"), status)
        self.assertEqual(codes("military_status_adult"), status)
        for c in content["choices"]:
            self.assertFalse(set(c["name"]) <= {"_"}, "no code made only of underscores")
        vulnerability, military = survey[6], survey[7]
        self.assertEqual((vulnerability["type"], vulnerability["select_from_list_name"], vulnerability["required"]),
                         ("select_multiple", "vulnerability_child", True))
        self.assertEqual(vulnerability["constraint"],
                         "not((selected(., 'none') or selected(., 'prefer_not')) and count-selected(.) > 1)")
        self.assertIn("constraint_message", vulnerability)
        self.assertEqual((military["type"], military["select_from_list_name"], military["required"]),
                         ("select_multiple", "military_status_child", True))
        self.assertEqual(military["relevant"], "selected(${vulnerability}, 'military_veteran_family')")
        self.assertIn("select_from_list_name", text.split("## Вміст шаблону")[0], "the adult swap is explained")
        self.assertIn("vulnerability_adult", text.split("## Вміст шаблону")[0])

    def test_gold_silver_bronze_allow_plain_groups_like_the_hub_reads_them(self):
        for kind in ("silver", "bronze"):
            text = read(SKILL / f"references/standard-{kind}.md")
            self.assertNotIn("не клади в групи", text, kind)
            self.assertIn("begin_repeat", text, kind)
        gold = read(SKILL / "references/standard-gold.md")
        self.assertNotIn("реєстрації на захід досить місця, дати народження і статі", gold)
        self.assertIn("standard-person.md", gold.split("## Що вважати відхиленням")[1].split("## Вміст")[0])

    def test_named_registrations_go_to_person_and_age_is_not_a_free_name(self):
        bronze = read(SKILL / "references/standard-bronze.md")
        self.assertIn("це золота форма «людина» (`standard-person.md`)", bronze)
        self.assertNotIn("це золота форма (`standard-gold.md`)", bronze)
        for doc in (SKILL / "references").glob("*.md"):
            self.assertNotRegex(read(doc), r"(реєстрац|поіменно)[^.]*золот\w* форм\w* \(`standard-gold\.md`\)", doc.name)
        gold = read(SKILL / "references/standard-gold.md")
        self.assertIn("`respondent_age`", gold)
        self.assertNotIn("(`age`,", gold, "`age` is the name the person template reads")

    def test_skill_makes_a_registration_a_person_form_with_required_vulnerability(self):
        text = read(SKILL / "SKILL.md")
        self.assertIn("обов'язкова", text.split("Скільки питань брати")[1].split("**Місця")[0])
        for check in ("Перевірка перед розгортанням", "count-selected", "`relevant`", "`required`"):
            self.assertIn(check, text)

    def test_final_review_fixes(self):
        person = read(SKILL / "references/standard-person.md")
        skill = read(SKILL / "SKILL.md")
        counters = ("boys_0_17", "girls_0_17", "men_18_59", "women_18_59", "men_60_plus", "women_60_plus")
        # T12b: a copyable `age` row, either date_of_birth or age
        row = re.search(r"## Рядок `age`.*?```\n(\{.*?\})\n```", person, re.S)
        self.assertIsNotNone(row)
        age = json.loads(row.group(1))
        self.assertEqual((age["type"], age["name"], age["constraint"]),
                         ("integer", "age", ". >= 0 and . <= 120"))
        self.assertIn("не обома", person)
        # I1: the pre-deploy check is for new forms and forms already on the template; rule 7 wins otherwise
        check = skill.split("**Перевірка перед розгортанням")[1].split("## Довідки")[0]
        self.assertIn("лише для нової форми", skill)
        self.assertIn("правило 7 сильніше за правило 6", skill)
        # I2: household forms always carry all six counters
        for name in counters:
            self.assertIn(name, check)
            self.assertIn(name, read(SKILL / "references/standard-gold.md").split("## Що вважати")[0])
        self.assertIn("| Респондент |", read(SKILL / "references/standard-gold.md"))
        # I3: a person form always has the place questions and gender, also with `age`
        for name in ("oblast", "district", "hromada", "settlement", "gender"):
            self.assertIn(name, check)
        self.assertIn("**завжди** має чотири питання про місце", person)
        # I4: an «інша» form uses its own names
        other = skill.split("**Інша форма**")[1].split("1. **Спершу")[0]
        for name in ("respondent_birth_date", "date_of_birth", "vulnerability", "oblast"):
            self.assertIn(name, other)
        # M1: only `event_place` builds events, the date goes into the option label
        self.assertNotIn("camp_session", person)
        self.assertNotIn("необов'язков", person)
        self.assertIn("Табір, 15.07", person)
        # M2/M4: one message that fits every list; one gender wording
        self.assertNotIn('\\"Жодна\\"', person)
        self.assertNotIn("загиблого / загиблої", person)
        # M3: no repeat group for several children
        self.assertIn("Повторюваної групи (`begin_repeat`) для дітей не\n    роби", person)
        # M6
        for kind in ("bronze", "silver"):
            self.assertIn("жодного із золотих", read(SKILL / f"references/standard-{kind}.md"))

    def test_round_two_fixes(self):
        skill = read(SKILL / "SKILL.md")
        check = skill.split("**Перевірка перед розгортанням")[1].split("## Довідки")[0]
        # N1: items 1-6 are scoped to «людина»; household and silver/bronze have their own lines
        self.assertIn("Для форми «людина»", check)
        self.assertIn("Для форми «домогосподарство»", check)
        self.assertIn("Срібну й бронзову форму звіряй із власним файлом", check)
        self.assertNotIn("\n7. ", check)
        person_items = check.split("Для форми «людина»")[1].split("Для форми «домогосподарство»")[0]
        self.assertEqual(re.findall(r"^(\d)\. ", person_items, re.M), list("123456"))
        # N3: an «інша» form points choice_filter at its own names
        self.assertIn("${respondent_oblast}", skill)
        # N4-N6: one message, no camp_session anywhere, grammar
        gold = read(SKILL / "references/standard-gold.md")
        self.assertNotIn("camp_session", gold)
        self.assertIn("event_place", gold)
        self.assertNotIn("Цей варіант", read(SKILL / "references/standard-person.md"))
        self.assertNotIn("в бронзову", read(SKILL / "references/standard-bronze.md"))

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
        for kind in ("gold", "person", "silver", "bronze"):
            for c in self.template(kind)["choices"]:
                if c["list_name"] in levels:
                    self.assertEqual(by[c["name"]]["level"], c["list_name"], "the sample uses directory codes")

    def test_page_helper_reads_the_directory_from_this_repository(self):
        url = re.search(r"const GEO_URL = '([^']+)';", read(SKILL / "references/api.md")).group(1)
        self.assertEqual(url, "https://raw.githubusercontent.com/alexshap2002/kobo-skill/main/"
                              "plugins/kobo/skills/kobo/references/geography.csv")


if __name__ == "__main__":
    unittest.main()
