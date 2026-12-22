# Бронзовий шаблон — масовий захід

Один запис у формі — один проведений захід: свято, концерт, акція, роздача, зустріч, де учасників не
записували поіменно. Форму заповнює організатор після заходу і вказує самі числа: скільки було учасників,
скільки серед них дітей, дорослих і людей 60+, і скільки з вразливих категорій. Версія: `2026-12-22-v6`.

Якщо учасників записують поіменно (реєстрація, список присутніх), це золота форма «людина» (`standard-person.md`), а
не бронзова: кількість учасників заходу дашборд порахує з таких записів сам.

| Блок | Питання |
|---|---|
| Захід | `event_name` (текст), `event_date` (дата) |
| Місце | `oblast` → `district` → `hromada` → `settlement`: де **пройшов** захід |
| Учасники | `total_participants` |
| Діти 0–17 | `children_total`, `boys_0_17`, `girls_0_17`, `children_vulnerable` (`yes`, `no`) і «З них …»: `children_idp`, `children_disability`, `children_large_family`, `children_low_income`, `children_orphans`, `children_service_member_family`, `children_veteran_family`, `children_fallen_warrior_family`, `children_missing_soldier_family`, `children_captivity_soldier_family` |
| Дорослі 18–59 | `adults_total`, `men_18_59`, `women_18_59`, `adults_vulnerable` і «З них …»: `adults_idp`, `adults_disability`, `adults_service_member_family`, `adults_veteran_family`, `adults_fallen_warrior_family`, `adults_missing_soldier_family`, `adults_captivity_soldier_family` |
| Люди 60+ | `elderly_total`, `men_60_plus`, `women_60_plus`, `elderly_vulnerable` і «З них …»: `elderly_idp`, `elderly_disability`, `elderly_service_member_family`, `elderly_veteran_family`, `elderly_fallen_warrior_family`, `elderly_missing_soldier_family`, `elderly_captivity_soldier_family` |
| Додатково | `comments` (текст) |

## Правила

1. **Ядро обов'язкове:** `event_name`, `event_date`, місце (усі чотири рівні), `total_participants` і три
   підсумки за віком: `children_total`, `adults_total`, `elderly_total`. За цими питаннями дашборд упізнає
   бронзову форму, без них запис не прийме. Якщо якоїсь вікової групи на заході не буває, її підсумок усе
   одно лишається у формі: організатор впише 0.
2. Решту бери за потребою, але блоками: стать — обидва питання вікової групи; питання «З них …» — лише
   разом з питанням про вразливі категорії своєї групи (`children_vulnerable` тощо).
3. Кожне питання — без змін: та сама технічна назва, тип, умова показу й обмеження. Копіюй рядки з вмісту
   нижче як є. Обмеження стежать, щоб числа сходилися: три вікові підсумки разом дають
   `total_participants`, стать разом дає підсумок групи, жодне «З них …» не більше за свою групу. Без них
   дашборд запис відхилить.
4. Якщо береш не всі блоки, прибери з обмежень і умов згадки про питання, яких у формі немає: Kobo не
   розгорне форму з посиланням на відсутнє питання.
5. Питання шаблону можуть стояти зверху форми або у звичайній групі (`begin_group`), але ніколи в
   повторюваній (`begin_repeat`). Кожна назва шаблону — один раз на форму: якщо вона трапляється двічі,
   дашборд її не візьме.
   Щоб розділити форму на частини, згрупуй блок у звичайну групу або постав перед ним підпис (`note`).
6. Місця — лише з довідника `geography.csv`, так само, як у золотому шаблоні (`standard-gold.md`, правило
   4): справжні місця вставляє `kobo.places`, списки у зразку нижче — лише приклад.
7. Назви `boys_0_17`, `girls_0_17`, `men_18_59`, `women_18_59`, `men_60_plus`, `women_60_plus` є і в
   золотому шаблоні, але там це склад родини, а тут — учасники заходу. Тому питань жодного із золотих чи срібного
   шаблонів у бронзову форму не став. Власні питання форми (хто проводив, фото, партнери) додавай вільно, зі
   своїми технічними назвами.
8. Згода на обробку персональних даних у бронзовій формі не потрібна: у ній лише числа. Додай її, тільки
   якщо у формі є питання про людину, наприклад ім'я чи телефон організатора (`SKILL.md`, «Згода», п. 4).

## Що вважати відхиленням

- назву, дату чи кількість учасників запитано під іншою технічною назвою або іншим типом (кількість —
  текстом чи проміжками);
- питання про кількість мають назви, які роздав сам Kobo (`man`, `woman_001`, `idp_002`), а не назви шаблону;
- немає частини ядра (правило 1);
- вікові межі інші, ніж 0–17, 18–59 і 60+;
- вразливі категорії — «так/ні» замість кількості або одним списком з кількома відповідями;
- питання шаблону стоїть у повторюваній групі чи трапляється у формі двічі;
- місце — текстом, іншим списком чи з кодами не з довідника.

## Вміст шаблону

```json
{
  "survey": [
    {"type": "text", "name": "event_name", "label": ["Назва заходу"], "required": true},
    {"type": "date", "name": "event_date", "label": ["Дата проведення"], "required": true},
    {"type": "select_one", "select_from_list_name": "oblast", "name": "oblast", "label": ["Область"], "required": true, "appearance": "minimal"},
    {"type": "select_one", "select_from_list_name": "district", "name": "district", "label": ["Район"], "required": true, "appearance": "minimal", "choice_filter": "oblast=${oblast}"},
    {"type": "select_one", "select_from_list_name": "hromada", "name": "hromada", "label": ["Громада"], "required": true, "appearance": "minimal", "choice_filter": "district=${district}"},
    {"type": "select_one", "select_from_list_name": "settlement", "name": "settlement", "label": ["Населений пункт"], "required": true, "appearance": "minimal", "choice_filter": "hromada=${hromada}"},
    {"type": "integer", "name": "total_participants", "label": ["Загальна кількість учасників"], "required": true, "constraint": ". >= 1", "constraint_message": ["Вкажіть кількість учасників від 1."]},
    {"type": "integer", "name": "children_total", "label": ["Кількість дітей 0–17 років серед учасників"], "required": true, "constraint": ". >= 0 and . <= ${total_participants}", "constraint_message": ["Від 0 до загальної кількості учасників."]},
    {"type": "integer", "name": "boys_0_17", "label": ["З них хлопців"], "hint": ["Якщо невідомо, залиште порожнім."], "relevant": "${children_total} > 0", "constraint": ". >= 0 and . <= ${children_total}", "constraint_message": ["Від 0 до кількості дітей 0–17 років."]},
    {"type": "integer", "name": "girls_0_17", "label": ["З них дівчат"], "hint": ["Якщо невідомо, залиште порожнім."], "relevant": "${children_total} > 0", "constraint": ". >= 0 and . <= ${children_total} and (${boys_0_17} = '' or ${boys_0_17} + . = ${children_total})", "constraint_message": ["Хлопці й дівчата разом мають дати кількість дітей."]},
    {"type": "select_one", "select_from_list_name": "yesno", "name": "children_vulnerable", "label": ["Чи є серед дітей 0–17 років вразливі категорії?"], "relevant": "${children_total} > 0"},
    {"type": "integer", "name": "children_idp", "label": ["З них дітей 0–17 років зі статусом ВПО"], "hint": ["Якщо невідомо, залиште порожнім."], "relevant": "${children_vulnerable} = 'yes'", "constraint": ". >= 0 and . <= ${children_total}", "constraint_message": ["Від 0 до кількості дітей 0–17 років."]},
    {"type": "integer", "name": "children_disability", "label": ["З них дітей 0–17 років з інвалідністю"], "hint": ["Якщо невідомо, залиште порожнім."], "relevant": "${children_vulnerable} = 'yes'", "constraint": ". >= 0 and . <= ${children_total}", "constraint_message": ["Від 0 до кількості дітей 0–17 років."]},
    {"type": "integer", "name": "children_large_family", "label": ["З них дітей 0–17 років з багатодітних сімей"], "hint": ["Якщо невідомо, залиште порожнім."], "relevant": "${children_vulnerable} = 'yes'", "constraint": ". >= 0 and . <= ${children_total}", "constraint_message": ["Від 0 до кількості дітей 0–17 років."]},
    {"type": "integer", "name": "children_low_income", "label": ["З них дітей 0–17 років з малозабезпечених сімей"], "hint": ["Якщо невідомо, залиште порожнім."], "relevant": "${children_vulnerable} = 'yes'", "constraint": ". >= 0 and . <= ${children_total}", "constraint_message": ["Від 0 до кількості дітей 0–17 років."]},
    {"type": "integer", "name": "children_orphans", "label": ["З них дітей-сиріт 0–17 років"], "hint": ["Якщо невідомо, залиште порожнім."], "relevant": "${children_vulnerable} = 'yes'", "constraint": ". >= 0 and . <= ${children_total}", "constraint_message": ["Від 0 до кількості дітей 0–17 років."]},
    {"type": "integer", "name": "children_service_member_family", "label": ["З них дітей 0–17 років із сімей військовослужбовців"], "hint": ["Якщо невідомо, залиште порожнім."], "relevant": "${children_vulnerable} = 'yes'", "constraint": ". >= 0 and . <= ${children_total}", "constraint_message": ["Від 0 до кількості дітей 0–17 років."]},
    {"type": "integer", "name": "children_veteran_family", "label": ["З них дітей 0–17 років із сімей ветеранів війни"], "hint": ["Якщо невідомо, залиште порожнім."], "relevant": "${children_vulnerable} = 'yes'", "constraint": ". >= 0 and . <= ${children_total}", "constraint_message": ["Від 0 до кількості дітей 0–17 років."]},
    {"type": "integer", "name": "children_fallen_warrior_family", "label": ["З них дітей 0–17 років із сімей загиблих воїнів"], "hint": ["Якщо невідомо, залиште порожнім."], "relevant": "${children_vulnerable} = 'yes'", "constraint": ". >= 0 and . <= ${children_total}", "constraint_message": ["Від 0 до кількості дітей 0–17 років."]},
    {"type": "integer", "name": "children_missing_soldier_family", "label": ["З них дітей 0–17 років із сімей безвісти зниклих воїнів"], "hint": ["Якщо невідомо, залиште порожнім."], "relevant": "${children_vulnerable} = 'yes'", "constraint": ". >= 0 and . <= ${children_total}", "constraint_message": ["Від 0 до кількості дітей 0–17 років."]},
    {"type": "integer", "name": "children_captivity_soldier_family", "label": ["З них дітей 0–17 років із сімей воїнів у полоні"], "hint": ["Якщо невідомо, залиште порожнім."], "relevant": "${children_vulnerable} = 'yes'", "constraint": ". >= 0 and . <= ${children_total}", "constraint_message": ["Від 0 до кількості дітей 0–17 років."]},
    {"type": "integer", "name": "adults_total", "label": ["Кількість дорослих 18–59 років серед учасників"], "required": true, "constraint": ". >= 0 and . <= ${total_participants}", "constraint_message": ["Від 0 до загальної кількості учасників."]},
    {"type": "integer", "name": "men_18_59", "label": ["З них чоловіків"], "hint": ["Якщо невідомо, залиште порожнім."], "relevant": "${adults_total} > 0", "constraint": ". >= 0 and . <= ${adults_total}", "constraint_message": ["Від 0 до кількості дорослих 18–59 років."]},
    {"type": "integer", "name": "women_18_59", "label": ["З них жінок"], "hint": ["Якщо невідомо, залиште порожнім."], "relevant": "${adults_total} > 0", "constraint": ". >= 0 and . <= ${adults_total} and (${men_18_59} = '' or ${men_18_59} + . = ${adults_total})", "constraint_message": ["Чоловіки й жінки разом мають дати кількість дорослих."]},
    {"type": "select_one", "select_from_list_name": "yesno", "name": "adults_vulnerable", "label": ["Чи є серед дорослих 18–59 років вразливі категорії?"], "relevant": "${adults_total} > 0"},
    {"type": "integer", "name": "adults_idp", "label": ["З них дорослих 18–59 років зі статусом ВПО"], "hint": ["Якщо невідомо, залиште порожнім."], "relevant": "${adults_vulnerable} = 'yes'", "constraint": ". >= 0 and . <= ${adults_total}", "constraint_message": ["Від 0 до кількості дорослих 18–59 років."]},
    {"type": "integer", "name": "adults_disability", "label": ["З них дорослих 18–59 років з інвалідністю"], "hint": ["Якщо невідомо, залиште порожнім."], "relevant": "${adults_vulnerable} = 'yes'", "constraint": ". >= 0 and . <= ${adults_total}", "constraint_message": ["Від 0 до кількості дорослих 18–59 років."]},
    {"type": "integer", "name": "adults_service_member_family", "label": ["З них дорослих 18–59 років із сімей військовослужбовців"], "hint": ["Якщо невідомо, залиште порожнім."], "relevant": "${adults_vulnerable} = 'yes'", "constraint": ". >= 0 and . <= ${adults_total}", "constraint_message": ["Від 0 до кількості дорослих 18–59 років."]},
    {"type": "integer", "name": "adults_veteran_family", "label": ["З них дорослих 18–59 років із сімей ветеранів війни"], "hint": ["Якщо невідомо, залиште порожнім."], "relevant": "${adults_vulnerable} = 'yes'", "constraint": ". >= 0 and . <= ${adults_total}", "constraint_message": ["Від 0 до кількості дорослих 18–59 років."]},
    {"type": "integer", "name": "adults_fallen_warrior_family", "label": ["З них дорослих 18–59 років із сімей загиблих воїнів"], "hint": ["Якщо невідомо, залиште порожнім."], "relevant": "${adults_vulnerable} = 'yes'", "constraint": ". >= 0 and . <= ${adults_total}", "constraint_message": ["Від 0 до кількості дорослих 18–59 років."]},
    {"type": "integer", "name": "adults_missing_soldier_family", "label": ["З них дорослих 18–59 років із сімей безвісти зниклих воїнів"], "hint": ["Якщо невідомо, залиште порожнім."], "relevant": "${adults_vulnerable} = 'yes'", "constraint": ". >= 0 and . <= ${adults_total}", "constraint_message": ["Від 0 до кількості дорослих 18–59 років."]},
    {"type": "integer", "name": "adults_captivity_soldier_family", "label": ["З них дорослих 18–59 років із сімей воїнів у полоні"], "hint": ["Якщо невідомо, залиште порожнім."], "relevant": "${adults_vulnerable} = 'yes'", "constraint": ". >= 0 and . <= ${adults_total}", "constraint_message": ["Від 0 до кількості дорослих 18–59 років."]},
    {"type": "integer", "name": "elderly_total", "label": ["Кількість людей 60+ років серед учасників"], "required": true, "constraint": ". >= 0 and ${children_total} + ${adults_total} + . = ${total_participants}", "constraint_message": ["Діти, дорослі й люди 60+ разом мають дати загальну кількість учасників."]},
    {"type": "integer", "name": "men_60_plus", "label": ["З них чоловіків"], "hint": ["Якщо невідомо, залиште порожнім."], "relevant": "${elderly_total} > 0", "constraint": ". >= 0 and . <= ${elderly_total}", "constraint_message": ["Від 0 до кількості людей 60+ років."]},
    {"type": "integer", "name": "women_60_plus", "label": ["З них жінок"], "hint": ["Якщо невідомо, залиште порожнім."], "relevant": "${elderly_total} > 0", "constraint": ". >= 0 and . <= ${elderly_total} and (${men_60_plus} = '' or ${men_60_plus} + . = ${elderly_total})", "constraint_message": ["Чоловіки й жінки разом мають дати кількість людей 60+."]},
    {"type": "select_one", "select_from_list_name": "yesno", "name": "elderly_vulnerable", "label": ["Чи є серед людей 60+ років вразливі категорії?"], "relevant": "${elderly_total} > 0"},
    {"type": "integer", "name": "elderly_idp", "label": ["З них людей 60+ років зі статусом ВПО"], "hint": ["Якщо невідомо, залиште порожнім."], "relevant": "${elderly_vulnerable} = 'yes'", "constraint": ". >= 0 and . <= ${elderly_total}", "constraint_message": ["Від 0 до кількості людей 60+ років."]},
    {"type": "integer", "name": "elderly_disability", "label": ["З них людей 60+ років з інвалідністю"], "hint": ["Якщо невідомо, залиште порожнім."], "relevant": "${elderly_vulnerable} = 'yes'", "constraint": ". >= 0 and . <= ${elderly_total}", "constraint_message": ["Від 0 до кількості людей 60+ років."]},
    {"type": "integer", "name": "elderly_service_member_family", "label": ["З них людей 60+ років із сімей військовослужбовців"], "hint": ["Якщо невідомо, залиште порожнім."], "relevant": "${elderly_vulnerable} = 'yes'", "constraint": ". >= 0 and . <= ${elderly_total}", "constraint_message": ["Від 0 до кількості людей 60+ років."]},
    {"type": "integer", "name": "elderly_veteran_family", "label": ["З них людей 60+ років із сімей ветеранів війни"], "hint": ["Якщо невідомо, залиште порожнім."], "relevant": "${elderly_vulnerable} = 'yes'", "constraint": ". >= 0 and . <= ${elderly_total}", "constraint_message": ["Від 0 до кількості людей 60+ років."]},
    {"type": "integer", "name": "elderly_fallen_warrior_family", "label": ["З них людей 60+ років із сімей загиблих воїнів"], "hint": ["Якщо невідомо, залиште порожнім."], "relevant": "${elderly_vulnerable} = 'yes'", "constraint": ". >= 0 and . <= ${elderly_total}", "constraint_message": ["Від 0 до кількості людей 60+ років."]},
    {"type": "integer", "name": "elderly_missing_soldier_family", "label": ["З них людей 60+ років із сімей безвісти зниклих воїнів"], "hint": ["Якщо невідомо, залиште порожнім."], "relevant": "${elderly_vulnerable} = 'yes'", "constraint": ". >= 0 and . <= ${elderly_total}", "constraint_message": ["Від 0 до кількості людей 60+ років."]},
    {"type": "integer", "name": "elderly_captivity_soldier_family", "label": ["З них людей 60+ років із сімей воїнів у полоні"], "hint": ["Якщо невідомо, залиште порожнім."], "relevant": "${elderly_vulnerable} = 'yes'", "constraint": ". >= 0 and . <= ${elderly_total}", "constraint_message": ["Від 0 до кількості людей 60+ років."]},
    {"type": "text", "name": "comments", "label": ["Додаткові коментарі"]}
  ],
  "choices": [
    {"list_name": "oblast", "name": "UA46000000000026241", "label": ["Львівська область"]},
    {"list_name": "district", "name": "UA46060000000042587", "label": ["Львівський район"], "oblast": "UA46000000000026241"},
    {"list_name": "hromada", "name": "UA46060250000025047", "label": ["Львівська громада"], "district": "UA46060000000042587"},
    {"list_name": "hromada", "name": "UA46060430000091455", "label": ["Солонківська громада"], "district": "UA46060000000042587"},
    {"list_name": "settlement", "name": "UA46060250010015970", "label": ["Львів"], "hromada": "UA46060250000025047"},
    {"list_name": "settlement", "name": "UA46060430070016804", "label": ["Зубра"], "hromada": "UA46060430000091455"},
    {"list_name": "yesno", "name": "yes", "label": ["Так"]},
    {"list_name": "yesno", "name": "no", "label": ["Ні"]}
  ],
  "settings": {},
  "translations": [null],
  "translated": ["constraint_message", "hint", "label"]
}
```
