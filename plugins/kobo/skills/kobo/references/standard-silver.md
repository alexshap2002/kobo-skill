# Срібний шаблон — організація

Один запис у формі — одна організація: церква, громадська чи благодійна організація, державна установа. З
таких форм дашборд рахує охоплення по організаціях: скільки їх, де вони і скільки в них членів. Версія:
`2026-12-22-v6`.

| Блок | Питання |
|---|---|
| Звітний період | `reporting_start_date`, `reporting_end_date` (дати) — лише у формі, яку подають регулярно |
| Місце | `oblast` → `district` → `hromada` → `settlement`: де **знаходиться** організація |
| Організація | `organization_full_name` (текст), `organization_type` (`state`, `cso`), `cso_type` (`ngo`, `charitable`, `religious`, `other`) |
| Охоплення | `members_count` (ціле число) |

## Правила

1. **Ядро обов'язкове:** місце (усі чотири рівні), `organization_full_name`, `organization_type` разом із
   `cso_type` і `members_count`. За цими питаннями дашборд упізнає срібну форму, без них запис не прийме.
2. **Звітний період — обидва питання або жодного.** Якщо з прохання не видно, спитай працівника, чи
   організації заповнюють форму один раз, чи регулярно. Регулярно (за місяць, квартал, рік) — став обидва
   питання. Один раз (реєстрація, заявка на допомогу) — не став: дашборд візьме дату заповнення.
3. Кожне питання — без змін: та сама технічна назва, тип, список і коди варіантів. Копіюй рядки з вмісту
   нижче як є. Підпис можна уточнити під тих, хто заповнює: «церкви» замість «організації». Варіантів
   `organization_type` і `cso_type` не додавай і не прибирай. Церква — це `cso` і `religious`; чого серед
   типів немає — `other`.
4. `cso_type` питай лише коли `organization_type` — `cso`: умова вже є у вмісті, не прибирай її.
   Якщо всі організації форми одного типу (наприклад, лише церкви) і працівник не хоче про тип питати,
   заміни обидва питання прихованими обчисленнями з тими самими назвами, і дашборд отримає тип сам:
   ```
   {"type": "calculate", "name": "organization_type", "calculation": "'cso'"},
   {"type": "calculate", "name": "cso_type", "calculation": "'religious'"}
   ```
   Для державних установ — лише `organization_type` зі значенням `'state'`, без `cso_type`. Це не
   відхилення, про нього не питай.
5. Питання шаблону можуть стояти зверху форми або у звичайній групі (`begin_group`), але ніколи в
   повторюваній (`begin_repeat`). Кожна назва шаблону — один раз на форму: якщо вона трапляється двічі,
   дашборд її не візьме.
6. Місця — лише з довідника `geography.csv`, так само, як у золотому шаблоні (`standard-gold.md`, правило
   4): справжні місця вставляє `kobo.places`, списки у зразку нижче — лише приклад.
7. Власні питання форми (контактна особа, телефон, що потрібно організації, скільки серед членів молоді)
   додавай вільно, зі своїми технічними назвами. Питань жодного із золотих чи бронзового шаблонів у срібну форму не
   став.

## Що вважати відхиленням

- назву, тип чи кількість членів організації запитано під іншою технічною назвою або іншим типом (тип —
  текстом, кількість — текстом чи проміжками «до 50», «50–100»);
- у списках типів інші коди чи інші варіанти;
- немає частини ядра (правило 1) або є лише одна з двох дат звітного періоду;
- питання шаблону стоїть у повторюваній групі чи трапляється у формі двічі;
- місце — текстом, іншим списком чи з кодами не з довідника.

## Вміст шаблону

Перші два питання (звітний період) — лише для форми, яку подають регулярно (правило 2).

```json
{
  "survey": [
    {"type": "date", "name": "reporting_start_date", "label": ["Дата початку звітного періоду"], "required": true},
    {"type": "date", "name": "reporting_end_date", "label": ["Дата завершення звітного періоду"], "required": true, "constraint": ". >= ${reporting_start_date}", "constraint_message": ["Не раніше за дату початку звітного періоду."]},
    {"type": "select_one", "select_from_list_name": "oblast", "name": "oblast", "label": ["Область"], "required": true, "appearance": "minimal"},
    {"type": "select_one", "select_from_list_name": "district", "name": "district", "label": ["Район"], "required": true, "appearance": "minimal", "choice_filter": "oblast=${oblast}"},
    {"type": "select_one", "select_from_list_name": "hromada", "name": "hromada", "label": ["Громада"], "required": true, "appearance": "minimal", "choice_filter": "district=${district}"},
    {"type": "select_one", "select_from_list_name": "settlement", "name": "settlement", "label": ["Населений пункт"], "required": true, "appearance": "minimal", "choice_filter": "hromada=${hromada}"},
    {"type": "text", "name": "organization_full_name", "label": ["Повна юридична назва організації"], "required": true},
    {"type": "select_one", "select_from_list_name": "organization_type", "name": "organization_type", "label": ["Який тип організації ви представляєте?"], "required": true},
    {"type": "select_one", "select_from_list_name": "cso_type", "name": "cso_type", "label": ["Якщо ви представляєте організацію громадянського суспільства, зазначте її тип"], "required": true, "relevant": "${organization_type} = 'cso'"},
    {"type": "integer", "name": "members_count", "label": ["Кількість членів організації"], "required": true, "constraint": ". >= 0", "constraint_message": ["Введіть 0 або більше."]}
  ],
  "choices": [
    {"list_name": "oblast", "name": "UA46000000000026241", "label": ["Львівська область"]},
    {"list_name": "district", "name": "UA46060000000042587", "label": ["Львівський район"], "oblast": "UA46000000000026241"},
    {"list_name": "hromada", "name": "UA46060250000025047", "label": ["Львівська громада"], "district": "UA46060000000042587"},
    {"list_name": "hromada", "name": "UA46060430000091455", "label": ["Солонківська громада"], "district": "UA46060000000042587"},
    {"list_name": "settlement", "name": "UA46060250010015970", "label": ["Львів"], "hromada": "UA46060250000025047"},
    {"list_name": "settlement", "name": "UA46060430070016804", "label": ["Зубра"], "hromada": "UA46060430000091455"},
    {"list_name": "organization_type", "name": "state", "label": ["Державна"]},
    {"list_name": "organization_type", "name": "cso", "label": ["Організація громадянського суспільства"]},
    {"list_name": "cso_type", "name": "ngo", "label": ["Громадська організація"]},
    {"list_name": "cso_type", "name": "charitable", "label": ["Благодійна організація"]},
    {"list_name": "cso_type", "name": "religious", "label": ["Релігійна організація"]},
    {"list_name": "cso_type", "name": "other", "label": ["Інше"]}
  ],
  "settings": {},
  "translations": [null],
  "translated": ["constraint_message", "hint", "label"]
}
```
