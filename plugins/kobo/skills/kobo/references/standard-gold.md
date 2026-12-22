# Золотий шаблон — домогосподарство

Стандартний шаблон організації, його ще називають золотим стандартом. Один запис у формі — одна родина
(одне домогосподарство) разом з її складом: анкета родини, отримувач допомоги. З питань шаблону дані
всіх форм збираються в спільний дашборд. Версія: `2026-12-22-v6`: додано питання `idp_household`, решта
питань та сама, що в v5; тепер шаблон лише для домогосподарств. Реєстрації однієї людини (табір,
конференція, навчання) беруть шаблон «людина» (`standard-person.md`). Поруч є срібний
шаблон для організацій (`standard-silver.md`) і бронзовий для масових заходів (`standard-bronze.md`).

| Блок | Питання |
|---|---|
| Місце | `oblast` → `district` → `hromada` → `settlement`: кожен список фільтрує наступний |
| Респондент | `date_of_birth` (дата), `gender` (`man`, `woman`): той, хто заповнює форму |
| Родина | `military_veteran_family` (`yes`, `no`) |
| Склад домогосподарства | `boys_0_17`, `girls_0_17`, `men_18_59`, `women_18_59`, `men_60_plus`, `women_60_plus` і до кожного «З них …»: ВПО, інвалідність, діти чи сім'ї військових, ветеранів, загиблих, зниклих, полонених |
| Підсумок | `household_size`, `low_income` (`yes`, `no`), `idp_household` (`yes`, `no`) |

## Правила

1. Можна взяти всі питання шаблону або частину, але кожне — без змін: та сама технічна назва, тип,
   підпис, підказка, обмеження, список і коди варіантів. Копіюй рядки з вмісту нижче як є. Правило 2 про
   шість лічильників складу сильніше за це: їх не пропускай ніколи.
2. Місце — усі чотири рівні разом. Питання «З них …» — лише разом із загальним питанням своєї групи.
   Форма «домогосподарство» **завжди** має всі шість лічильників складу: `boys_0_17`, `girls_0_17`,
   `men_18_59`, `women_18_59`, `men_60_plus`, `women_60_plus`. За ними дашборд відрізняє родину від однієї
   людини: без цих шести форму сприйме як форму «людина», розмір родини відкине, а респондента порахує за
   одну людину. Потрібен лише розмір родини чи лише ВПО в родині — усе одно став усі шість.
3. Питання шаблону можуть стояти зверху форми або у звичайній групі (`begin_group`), але ніколи в повторюваній
   (`begin_repeat`). Кожна назва шаблону — один раз на форму: якщо вона трапляється двічі, дашборд її не візьме.
4. Місця беруться лише з довідника організації `geography.csv`: код кожного місця — КАТОТТГ, назва —
   українською, як у довіднику. Списки місць у зразку нижче — лише приклад. Справжні місця проєкту вставляє
   `kobo.places` (`api.md`, розділ 3, «Місця у формі»). Коди не вигадуй, населений пункт текстом не пиши.
5. `settlement` і решта питань про місце — де **живе** людина чи домогосподарство. Де й коли проходить
   захід (табір, зміна, клуб, адреса, дата), питай окремим питанням `event_place` (`select_one`), а не в `settlement`: інакше дашборд покаже табір як
   місце проживання. Лише з `event_place` дашборд будує масові заходи, іншої назви він не знає. Варіанти мають
   власні коди (`session_1`), коди з довідника їм не потрібні; дату заходу пиши в підписі варіанта,
   наприклад «Табір, 15.07». Коли організатор сам подає
   кількість учасників заходу, а людей поіменно не записують, це бронзова форма (`standard-bronze.md`).
6. Якщо працівник свідомо лишає своє питання замість питання шаблону (вік числом, своя стать), дай йому
   іншу технічну назву (`respondent_age`, `respondent_gender`), а не назву із шаблону: інакше чужі дані потраплять у
   колонку дашборду.
7. Питань срібного чи бронзового шаблону в золоту форму не став: у бронзовому `boys_0_17` — це учасники
   заходу, а тут — склад родини.

## Що вважати відхиленням

Скільки питань шаблону брати, вирішує працівник. Але форма, яка реєструє одну людину (табір, конференція,
навчання), — не домогосподарство: їй потрібен шаблон «людина» (`standard-person.md`), а не питання про
місце, дату народження і стать з цього файлу. Відхилення — це коли те, що є в шаблоні, запитано інакше:
- у формі є питання про місце, вік, стать чи склад родини, але не із шаблону; або немає одного з шести лічильників складу;
- питання шаблону змінене, стоїть у повторюваній групі чи двічі в формі, або з блоку взято лише частину (правила 1–3);
- те саме запитано по-своєму: вік числом замість дати народження, стать з іншими варіантами, місце
  текстом чи іншим списком, ВПО «так/ні» під своєю назвою замість `idp_household` або кількості, інвалідність «так/ні» замість кількості, розмір родини під іншою назвою;
- коди місць не з довідника (`lvivska`, `region_list`, власні скорочення) чи застарілі райони (коди `CDH_…` для Києва
  з `geography.csv` правильні);
- у `settlement` записано місце чи дату заходу, а не місце проживання (правило 5).

## Вміст шаблону

```json
{
  "survey": [
    {"type": "select_one", "select_from_list_name": "oblast", "name": "oblast", "label": ["Область"], "required": true, "appearance": "minimal"},
    {"type": "select_one", "select_from_list_name": "district", "name": "district", "label": ["Район"], "required": true, "appearance": "minimal", "choice_filter": "oblast=${oblast}"},
    {"type": "select_one", "select_from_list_name": "hromada", "name": "hromada", "label": ["Громада"], "required": true, "appearance": "minimal", "choice_filter": "district=${district}"},
    {"type": "select_one", "select_from_list_name": "settlement", "name": "settlement", "label": ["Населений пункт"], "required": true, "appearance": "minimal", "choice_filter": "hromada=${hromada}"},
    {"type": "date", "name": "date_of_birth", "label": ["Дата народження"], "required": true},
    {"type": "select_one", "select_from_list_name": "gender", "name": "gender", "label": ["Стать"], "required": true},
    {"type": "select_one", "select_from_list_name": "yesno", "name": "military_veteran_family", "label": ["Чи є в родині військовослужбовці або ветерани?"], "required": true},
    {"type": "integer", "name": "boys_0_17", "label": ["Кількість хлопців 0–17 років у домогосподарстві"], "hint": ["Якщо немає таких осіб, вкажіть 0."], "required": true, "constraint": ". >= 0", "constraint_message": ["Введіть 0 або більше."]},
    {"type": "integer", "name": "idp_boys_0_17", "label": ["З них хлопців 0–17 років зі статусом ВПО"], "hint": ["Якщо немає таких осіб, вкажіть 0."], "required": true, "constraint": ". >= 0 and . <= ${boys_0_17}", "constraint_message": ["Від 0 до кількості хлопців у домогосподарстві."]},
    {"type": "integer", "name": "disability_boys_0_17", "label": ["З них хлопців 0–17 років з інвалідністю"], "hint": ["Якщо немає таких осіб, вкажіть 0."], "required": true, "constraint": ". >= 0 and . <= ${boys_0_17}", "constraint_message": ["Від 0 до кількості хлопців у домогосподарстві."]},
    {"type": "integer", "name": "orphan_boys_0_17", "label": ["З них хлопців 0–17 років, які втратили одного або обох батьків"], "hint": ["Якщо немає таких осіб, вкажіть 0."], "required": true, "constraint": ". >= 0 and . <= ${boys_0_17}", "constraint_message": ["Від 0 до кількості хлопців у домогосподарстві."]},
    {"type": "integer", "name": "service_member_boys_0_17", "label": ["З них хлопців 0–17 років — дітей військовослужбовця"], "hint": ["Якщо немає таких осіб, вкажіть 0."], "required": true, "constraint": ". >= 0 and . <= ${boys_0_17}", "constraint_message": ["Від 0 до кількості хлопців у домогосподарстві."]},
    {"type": "integer", "name": "veteran_boys_0_17", "label": ["З них хлопців 0–17 років — дітей ветерана війни"], "hint": ["Якщо немає таких осіб, вкажіть 0."], "required": true, "constraint": ". >= 0 and . <= ${boys_0_17}", "constraint_message": ["Від 0 до кількості хлопців у домогосподарстві."]},
    {"type": "integer", "name": "fallen_warrior_boys_0_17", "label": ["З них хлопців 0–17 років — дітей загиблого/загиблої воїна"], "hint": ["Якщо немає таких осіб, вкажіть 0."], "required": true, "constraint": ". >= 0 and . <= ${boys_0_17}", "constraint_message": ["Від 0 до кількості хлопців у домогосподарстві."]},
    {"type": "integer", "name": "missing_soldier_boys_0_17", "label": ["З них хлопців 0–17 років — дітей безвісти зниклого воїна"], "hint": ["Якщо немає таких осіб, вкажіть 0."], "required": true, "constraint": ". >= 0 and . <= ${boys_0_17}", "constraint_message": ["Від 0 до кількості хлопців у домогосподарстві."]},
    {"type": "integer", "name": "captivity_soldier_boys_0_17", "label": ["З них хлопців 0–17 років — дітей воїна в полоні"], "hint": ["Якщо немає таких осіб, вкажіть 0."], "required": true, "constraint": ". >= 0 and . <= ${boys_0_17}", "constraint_message": ["Від 0 до кількості хлопців у домогосподарстві."]},
    {"type": "integer", "name": "girls_0_17", "label": ["Кількість дівчат 0–17 років у домогосподарстві"], "hint": ["Якщо немає таких осіб, вкажіть 0."], "required": true, "constraint": ". >= 0", "constraint_message": ["Введіть 0 або більше."]},
    {"type": "integer", "name": "idp_girls_0_17", "label": ["З них дівчат 0–17 років зі статусом ВПО"], "hint": ["Якщо немає таких осіб, вкажіть 0."], "required": true, "constraint": ". >= 0 and . <= ${girls_0_17}", "constraint_message": ["Від 0 до кількості дівчат у домогосподарстві."]},
    {"type": "integer", "name": "disability_girls_0_17", "label": ["З них дівчат 0–17 років з інвалідністю"], "hint": ["Якщо немає таких осіб, вкажіть 0."], "required": true, "constraint": ". >= 0 and . <= ${girls_0_17}", "constraint_message": ["Від 0 до кількості дівчат у домогосподарстві."]},
    {"type": "integer", "name": "orphan_girls_0_17", "label": ["З них дівчат 0–17 років, які втратили одного або обох батьків"], "hint": ["Якщо немає таких осіб, вкажіть 0."], "required": true, "constraint": ". >= 0 and . <= ${girls_0_17}", "constraint_message": ["Від 0 до кількості дівчат у домогосподарстві."]},
    {"type": "integer", "name": "service_member_girls_0_17", "label": ["З них дівчат 0–17 років — дітей військовослужбовця"], "hint": ["Якщо немає таких осіб, вкажіть 0."], "required": true, "constraint": ". >= 0 and . <= ${girls_0_17}", "constraint_message": ["Від 0 до кількості дівчат у домогосподарстві."]},
    {"type": "integer", "name": "veteran_girls_0_17", "label": ["З них дівчат 0–17 років — дітей ветерана війни"], "hint": ["Якщо немає таких осіб, вкажіть 0."], "required": true, "constraint": ". >= 0 and . <= ${girls_0_17}", "constraint_message": ["Від 0 до кількості дівчат у домогосподарстві."]},
    {"type": "integer", "name": "fallen_warrior_girls_0_17", "label": ["З них дівчат 0–17 років — дітей загиблого/загиблої воїна"], "hint": ["Якщо немає таких осіб, вкажіть 0."], "required": true, "constraint": ". >= 0 and . <= ${girls_0_17}", "constraint_message": ["Від 0 до кількості дівчат у домогосподарстві."]},
    {"type": "integer", "name": "missing_soldier_girls_0_17", "label": ["З них дівчат 0–17 років — дітей безвісти зниклого воїна"], "hint": ["Якщо немає таких осіб, вкажіть 0."], "required": true, "constraint": ". >= 0 and . <= ${girls_0_17}", "constraint_message": ["Від 0 до кількості дівчат у домогосподарстві."]},
    {"type": "integer", "name": "captivity_soldier_girls_0_17", "label": ["З них дівчат 0–17 років — дітей воїна в полоні"], "hint": ["Якщо немає таких осіб, вкажіть 0."], "required": true, "constraint": ". >= 0 and . <= ${girls_0_17}", "constraint_message": ["Від 0 до кількості дівчат у домогосподарстві."]},
    {"type": "integer", "name": "men_18_59", "label": ["Кількість чоловіків 18–59 років у домогосподарстві"], "hint": ["Якщо немає таких осіб, вкажіть 0."], "required": true, "constraint": ". >= 0", "constraint_message": ["Введіть 0 або більше."]},
    {"type": "integer", "name": "idp_men_18_59", "label": ["З них чоловіків 18–59 років зі статусом ВПО"], "hint": ["Якщо немає таких осіб, вкажіть 0."], "required": true, "constraint": ". >= 0 and . <= ${men_18_59}", "constraint_message": ["Від 0 до кількості чоловіків 18–59 років у домогосподарстві."]},
    {"type": "integer", "name": "disability_men_18_59", "label": ["З них чоловіків 18–59 років з інвалідністю"], "hint": ["Якщо немає таких осіб, вкажіть 0."], "required": true, "constraint": ". >= 0 and . <= ${men_18_59}", "constraint_message": ["Від 0 до кількості чоловіків 18–59 років у домогосподарстві."]},
    {"type": "integer", "name": "service_member_family_men_18_59", "label": ["З них чоловіків 18–59 років із сімей військовослужбовиць"], "hint": ["Якщо немає таких осіб, вкажіть 0."], "required": true, "constraint": ". >= 0 and . <= ${men_18_59}", "constraint_message": ["Від 0 до кількості чоловіків 18–59 років у домогосподарстві."]},
    {"type": "integer", "name": "veteran_family_men_18_59", "label": ["З них чоловіків 18–59 років із сімей ветеранок війни"], "hint": ["Якщо немає таких осіб, вкажіть 0."], "required": true, "constraint": ". >= 0 and . <= ${men_18_59}", "constraint_message": ["Від 0 до кількості чоловіків 18–59 років у домогосподарстві."]},
    {"type": "integer", "name": "fallen_warrior_family_men_18_59", "label": ["З них чоловіків 18–59 років із сімей загиблих військовослужбовиць"], "hint": ["Якщо немає таких осіб, вкажіть 0."], "required": true, "constraint": ". >= 0 and . <= ${men_18_59}", "constraint_message": ["Від 0 до кількості чоловіків 18–59 років у домогосподарстві."]},
    {"type": "integer", "name": "missing_soldier_family_men_18_59", "label": ["З них чоловіків 18–59 років із сімей безвісти зниклих військовослужбовиць"], "hint": ["Якщо немає таких осіб, вкажіть 0."], "required": true, "constraint": ". >= 0 and . <= ${men_18_59}", "constraint_message": ["Від 0 до кількості чоловіків 18–59 років у домогосподарстві."]},
    {"type": "integer", "name": "captivity_soldier_family_men_18_59", "label": ["З них чоловіків 18–59 років із сімей військовослужбовиць у полоні"], "hint": ["Якщо немає таких осіб, вкажіть 0."], "required": true, "constraint": ". >= 0 and . <= ${men_18_59}", "constraint_message": ["Від 0 до кількості чоловіків 18–59 років у домогосподарстві."]},
    {"type": "integer", "name": "women_18_59", "label": ["Кількість жінок 18–59 років у домогосподарстві"], "hint": ["Якщо немає таких осіб, вкажіть 0."], "required": true, "constraint": ". >= 0", "constraint_message": ["Введіть 0 або більше."]},
    {"type": "integer", "name": "idp_women_18_59", "label": ["З них жінок 18–59 років зі статусом ВПО"], "hint": ["Якщо немає таких осіб, вкажіть 0."], "required": true, "constraint": ". >= 0 and . <= ${women_18_59}", "constraint_message": ["Від 0 до кількості жінок 18–59 років у домогосподарстві."]},
    {"type": "integer", "name": "disability_women_18_59", "label": ["З них жінок 18–59 років з інвалідністю"], "hint": ["Якщо немає таких осіб, вкажіть 0."], "required": true, "constraint": ". >= 0 and . <= ${women_18_59}", "constraint_message": ["Від 0 до кількості жінок 18–59 років у домогосподарстві."]},
    {"type": "integer", "name": "service_member_family_women_18_59", "label": ["З них жінок 18–59 років із сімей військовослужбовців"], "hint": ["Якщо немає таких осіб, вкажіть 0."], "required": true, "constraint": ". >= 0 and . <= ${women_18_59}", "constraint_message": ["Від 0 до кількості жінок 18–59 років у домогосподарстві."]},
    {"type": "integer", "name": "veteran_family_women_18_59", "label": ["З них жінок 18–59 років із сімей ветеранів війни"], "hint": ["Якщо немає таких осіб, вкажіть 0."], "required": true, "constraint": ". >= 0 and . <= ${women_18_59}", "constraint_message": ["Від 0 до кількості жінок 18–59 років у домогосподарстві."]},
    {"type": "integer", "name": "fallen_warrior_family_women_18_59", "label": ["З них жінок 18–59 років із сімей загиблих військовослужбовців"], "hint": ["Якщо немає таких осіб, вкажіть 0."], "required": true, "constraint": ". >= 0 and . <= ${women_18_59}", "constraint_message": ["Від 0 до кількості жінок 18–59 років у домогосподарстві."]},
    {"type": "integer", "name": "missing_soldier_family_women_18_59", "label": ["З них жінок 18–59 років із сімей безвісти зниклих військовослужбовців"], "hint": ["Якщо немає таких осіб, вкажіть 0."], "required": true, "constraint": ". >= 0 and . <= ${women_18_59}", "constraint_message": ["Від 0 до кількості жінок 18–59 років у домогосподарстві."]},
    {"type": "integer", "name": "captivity_soldier_family_women_18_59", "label": ["З них жінок 18–59 років із сімей військовослужбовців у полоні"], "hint": ["Якщо немає таких осіб, вкажіть 0."], "required": true, "constraint": ". >= 0 and . <= ${women_18_59}", "constraint_message": ["Від 0 до кількості жінок 18–59 років у домогосподарстві."]},
    {"type": "integer", "name": "men_60_plus", "label": ["Кількість чоловіків 60+ років у домогосподарстві"], "hint": ["Якщо немає таких осіб, вкажіть 0."], "required": true, "constraint": ". >= 0", "constraint_message": ["Введіть 0 або більше."]},
    {"type": "integer", "name": "idp_men_60_plus", "label": ["З них чоловіків 60+ років зі статусом ВПО"], "hint": ["Якщо немає таких осіб, вкажіть 0."], "required": true, "constraint": ". >= 0 and . <= ${men_60_plus}", "constraint_message": ["Від 0 до кількості чоловіків 60+ у домогосподарстві."]},
    {"type": "integer", "name": "disability_men_60_plus", "label": ["З них чоловіків 60+ років з інвалідністю"], "hint": ["Якщо немає таких осіб, вкажіть 0."], "required": true, "constraint": ". >= 0 and . <= ${men_60_plus}", "constraint_message": ["Від 0 до кількості чоловіків 60+ у домогосподарстві."]},
    {"type": "integer", "name": "service_member_family_men_60_plus", "label": ["З них чоловіків 60+ років із сімей військовослужбовиць"], "hint": ["Якщо немає таких осіб, вкажіть 0."], "required": true, "constraint": ". >= 0 and . <= ${men_60_plus}", "constraint_message": ["Від 0 до кількості чоловіків 60+ у домогосподарстві."]},
    {"type": "integer", "name": "veteran_family_men_60_plus", "label": ["З них чоловіків 60+ років із сімей ветеранок війни"], "hint": ["Якщо немає таких осіб, вкажіть 0."], "required": true, "constraint": ". >= 0 and . <= ${men_60_plus}", "constraint_message": ["Від 0 до кількості чоловіків 60+ у домогосподарстві."]},
    {"type": "integer", "name": "fallen_warrior_family_men_60_plus", "label": ["З них чоловіків 60+ років із сімей загиблих військовослужбовиць"], "hint": ["Якщо немає таких осіб, вкажіть 0."], "required": true, "constraint": ". >= 0 and . <= ${men_60_plus}", "constraint_message": ["Від 0 до кількості чоловіків 60+ у домогосподарстві."]},
    {"type": "integer", "name": "missing_soldier_family_men_60_plus", "label": ["З них чоловіків 60+ років із сімей безвісти зниклих військовослужбовиць"], "hint": ["Якщо немає таких осіб, вкажіть 0."], "required": true, "constraint": ". >= 0 and . <= ${men_60_plus}", "constraint_message": ["Від 0 до кількості чоловіків 60+ у домогосподарстві."]},
    {"type": "integer", "name": "captivity_soldier_family_men_60_plus", "label": ["З них чоловіків 60+ років із сімей військовослужбовиць у полоні"], "hint": ["Якщо немає таких осіб, вкажіть 0."], "required": true, "constraint": ". >= 0 and . <= ${men_60_plus}", "constraint_message": ["Від 0 до кількості чоловіків 60+ у домогосподарстві."]},
    {"type": "integer", "name": "women_60_plus", "label": ["Кількість жінок 60+ років у домогосподарстві"], "hint": ["Якщо немає таких осіб, вкажіть 0."], "required": true, "constraint": ". >= 0", "constraint_message": ["Введіть 0 або більше."]},
    {"type": "integer", "name": "idp_women_60_plus", "label": ["З них жінок 60+ років зі статусом ВПО"], "hint": ["Якщо немає таких осіб, вкажіть 0."], "required": true, "constraint": ". >= 0 and . <= ${women_60_plus}", "constraint_message": ["Від 0 до кількості жінок 60+ у домогосподарстві."]},
    {"type": "integer", "name": "disability_women_60_plus", "label": ["З них жінок 60+ років з інвалідністю"], "hint": ["Якщо немає таких осіб, вкажіть 0."], "required": true, "constraint": ". >= 0 and . <= ${women_60_plus}", "constraint_message": ["Від 0 до кількості жінок 60+ у домогосподарстві."]},
    {"type": "integer", "name": "service_member_family_women_60_plus", "label": ["З них жінок 60+ років із сімей військовослужбовців"], "hint": ["Якщо немає таких осіб, вкажіть 0."], "required": true, "constraint": ". >= 0 and . <= ${women_60_plus}", "constraint_message": ["Від 0 до кількості жінок 60+ у домогосподарстві."]},
    {"type": "integer", "name": "veteran_family_women_60_plus", "label": ["З них жінок 60+ років із сімей ветеранів війни"], "hint": ["Якщо немає таких осіб, вкажіть 0."], "required": true, "constraint": ". >= 0 and . <= ${women_60_plus}", "constraint_message": ["Від 0 до кількості жінок 60+ у домогосподарстві."]},
    {"type": "integer", "name": "fallen_warrior_family_women_60_plus", "label": ["З них жінок 60+ років із сімей загиблих військовослужбовців"], "hint": ["Якщо немає таких осіб, вкажіть 0."], "required": true, "constraint": ". >= 0 and . <= ${women_60_plus}", "constraint_message": ["Від 0 до кількості жінок 60+ у домогосподарстві."]},
    {"type": "integer", "name": "missing_soldier_family_women_60_plus", "label": ["З них жінок 60+ років із сімей безвісти зниклих військовослужбовців"], "hint": ["Якщо немає таких осіб, вкажіть 0."], "required": true, "constraint": ". >= 0 and . <= ${women_60_plus}", "constraint_message": ["Від 0 до кількості жінок 60+ у домогосподарстві."]},
    {"type": "integer", "name": "captivity_soldier_family_women_60_plus", "label": ["З них жінок 60+ років із сімей військовослужбовців у полоні"], "hint": ["Якщо немає таких осіб, вкажіть 0."], "required": true, "constraint": ". >= 0 and . <= ${women_60_plus}", "constraint_message": ["Від 0 до кількості жінок 60+ у домогосподарстві."]},
    {"type": "integer", "name": "household_size", "label": ["Загальна кількість членів домогосподарства"], "required": true, "constraint": ". >= 1", "constraint_message": ["Вкажіть кількість членів домогосподарства від 1."]},
    {"type": "select_one", "select_from_list_name": "yesno", "name": "low_income", "label": ["Чи є домогосподарство малозабезпеченим / економічно незахищеним?"], "hint": ["Дохід менше 6318 грн на місяць на 1 члена домогосподарства."], "required": true},
    {"type": "select_one", "select_from_list_name": "yesno", "name": "idp_household", "label": ["Чи є в родині внутрішньо переміщені особи (ВПО)?"], "required": true}
  ],
  "choices": [
    {"list_name": "oblast", "name": "UA46000000000026241", "label": ["Львівська область"]},
    {"list_name": "district", "name": "UA46060000000042587", "label": ["Львівський район"], "oblast": "UA46000000000026241"},
    {"list_name": "hromada", "name": "UA46060250000025047", "label": ["Львівська громада"], "district": "UA46060000000042587"},
    {"list_name": "hromada", "name": "UA46060430000091455", "label": ["Солонківська громада"], "district": "UA46060000000042587"},
    {"list_name": "settlement", "name": "UA46060250010015970", "label": ["Львів"], "hromada": "UA46060250000025047"},
    {"list_name": "settlement", "name": "UA46060430070016804", "label": ["Зубра"], "hromada": "UA46060430000091455"},
    {"list_name": "gender", "name": "man", "label": ["Чоловік"]},
    {"list_name": "gender", "name": "woman", "label": ["Жінка"]},
    {"list_name": "yesno", "name": "yes", "label": ["Так"]},
    {"list_name": "yesno", "name": "no", "label": ["Ні"]}
  ],
  "settings": {},
  "translations": [null],
  "translated": ["constraint_message", "hint", "label"]
}
```
