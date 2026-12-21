# Золотий шаблон — людина

Стандартний шаблон для реєстрацій. Один запис у формі — одна людина: та, чия дата народження й стать
записані. Якщо батьки реєструють дитину, це запис про дитину; якщо дорослі реєструються самі, про дорослого.
Беруть його форми реєстрації на табір, зустріч, клуб, навчання чи конференцію і видача допомоги одній людині.
З питань шаблону дані всіх форм збираються в спільний дашборд. Версія: `2026-12-22-v6`. Коли записують
родину разом з її складом (скільки в ній жінок, чоловіків, дітей), це шаблон «домогосподарство»
(`standard-gold.md`). Поруч є срібний шаблон для організацій (`standard-silver.md`) і бронзовий для масових
заходів (`standard-bronze.md`).

| Блок | Питання |
|---|---|
| Місце | `oblast` → `district` → `hromada` → `settlement`: де **живе** людина; кожен список фільтрує наступний |
| Людина | `date_of_birth` (дата), `gender` (`man`, `woman`) |
| Категорії | `vulnerability` (кілька варіантів, обов'язкове), `military_status` (кілька варіантів, лише якщо вибрано `military_veteran_family`) |

## Правила

1. Можна взяти всі питання шаблону або частину, але кожне — без змін: та сама технічна назва, тип,
   список і коди варіантів. Копіюй рядки з вмісту нижче як є. Підпис двох питань про категорії залежить від
   того, кого питають (правило 6).
2. Місце — усі чотири рівні разом, ті самі рядки, що в золотому шаблоні «домогосподарство». Місця беруться
   лише з довідника `geography.csv`: код кожного місця — КАТОТТГ, назва — українською, як у довіднику. Списки
   місць у зразку нижче — лише приклад. Справжні місця проєкту вставляє `kobo.places` (`api.md`, розділ 3,
   «Місця у формі»). Коди не вигадуй, населений пункт текстом не пиши.
3. Питання шаблону можуть стояти зверху форми або у звичайній групі (`begin_group`), але ніколи в повторюваній
   (`begin_repeat`). Кожна назва шаблону — один раз на форму: якщо вона трапляється двічі, дашборд її не візьме.
4. `date_of_birth` обов'язкова. Лише коли питати дату народження недоречно (наприклад, у формі конференції),
   питай замість неї `age` — ціле число від 0 до 120, підпис «Скільки повних років?». Якщо у формі є і дата, і вік,
   дашборд бере дату.
5. `vulnerability` обов'язкова в кожній формі «людина»: без неї не видно, скільки серед людей ВПО, людей з
   інвалідністю чи з родин військових. `military_status` став лише разом з нею і лише так, як у зразку:
   з `relevant` (питання з'являється, коли вибрано `military_veteran_family`) і `required`. Решту
   `vulnerability` не змінюй: коди й порядок варіантів лишаються стандартними, `none` і `prefer_not`
   не поєднуються з іншими (обмеження в зразку).
6. **Один з двох наборів списків на форму.** Зразок нижче — для форми, де реєструють дитину: у ньому
   `vulnerability_child` і `military_status_child`. Для форми, де дорослі реєструються самі, зміни лише
   `select_from_list_name` двох питань: `vulnerability` → `vulnerability_adult`, `military_status` →
   `military_status_adult`, а підписи питань такі:
   - `vulnerability`: «Чи належите Ви до однієї або кількох категорій?»;
   - `military_status`: «Уточніть, будь ласка, категорію».

   Інший набір списків із форми прибери. Назви `vulnerability` і `military_status` лишаються однакові в обох
   наборах. Коли у формі і діти, і дорослі, це дві форми.
7. **Варіанти категорій ніколи не набирай руками** в конструкторі Kobo: так з'являються коди з самих
   підкреслень (`____________`), яких дашборд не розпізнає. Бери вміст зразка цілком, як у
   `api.md`, розділ 3, і не змінюй кодів.
8. Де й коли проходить захід (табір, зміна, клуб, адреса, дата), питай окремим необов'язковим питанням зі своєю
   назвою, наприклад `event_place` чи `camp_session`, а не в `settlement`: інакше дашборд покаже табір як
   місце проживання. З `event_place` дашборд будує масові заходи. Варіанти такого питання мають власні назви
   (`session_1`), коди з довідника їм не потрібні.
9. Якщо працівник свідомо лишає своє питання замість питання шаблону (своя стать, категорії своїми словами), дай
   йому іншу технічну назву (`respondent_gender`, `my_category`), а не назву із шаблону: інакше чужі дані
   потраплять у колонку дашборду.
10. Питань інших шаблонів у форму «людина» не став: `boys_0_17` та інші лічильники складу — це шаблон
    «домогосподарство», а в бронзовому — учасники заходу.

## Коди категорій

`vulnerability`:

| Код | Підпис: дитина | Підпис: дорослий |
|---|---|---|
| `idp` | Дитина із сім'ї ВПО | Внутрішньо переміщена особа (ВПО) |
| `disability` | Дитина з інвалідністю | Особа з інвалідністю |
| `special_educational_needs` | Дитина з особливими освітніми потребами | — |
| `orphan` | Дитина, яка втратила одного або обох батьків | — |
| `large_family` | Дитина з багатодітної родини | — |
| `low_income_family` | Дитина з малозабезпеченої родини | — |
| `military_veteran_family` | Дитина з родини військовослужбовця або ветерана | Член родини військових |
| `self_service_member` | — | Я військовослужбовець / військовослужбовиця |
| `self_veteran` | — | Я ветеран / ветеранка війни |
| `none` | Жодна з категорій не стосується | Не належу до жодної з категорій |
| `prefer_not` | — | Не бажаю відповідати |

`military_status` (кілька варіантів: один з батьків може бути ветераном, а інший загиблим). Дорослий, який
сам служить або є ветераном, позначає це в `vulnerability` (`self_service_member`, `self_veteran`), а не тут:
уточнення лише про членів родини.

| Код | Підпис: дитина | Підпис: дорослий |
|---|---|---|
| `service_member` | Дитина військовослужбовця | Член родини військовослужбовця |
| `veteran` | Дитина ветерана | Член родини ветерана |
| `fallen_warrior` | Дитина загиблого / загиблої воїна | Член родини загиблого воїна |
| `missing_soldier` | Дитина безвісти зниклого воїна | Член родини безвісти зниклого воїна |
| `captivity_soldier` | Дитина воїна в полоні | Член родини воїна в полоні |

## Що вважати відхиленням

У формі «людина» питання про місце, дату народження, стать і категорії беруться із шаблону (скільки з них —
правила 4 і 5). Відхилення — це коли те, що є в шаблоні, запитано інакше:
- питання про категорії (ВПО, інвалідність, військові, малозабезпечені) має іншу назву чи інші коди, ніж
  `vulnerability` і `military_status`;
- коди варіантів складаються з самих підкреслень або написані руками, а не взяті зі зразка;
- `none` чи `prefer_not` можна поєднати з іншими варіантами (немає обмеження);
- уточнення про військових без `relevant` і `required` або з вибором одного варіанта;
- немає ні дати народження, ні віку; вік запитано під іншою назвою чи не числом; немає категорій
  `vulnerability` взагалі;
- місце не з довідника: інші назви питань, текст замість списку, коди не КАТОТТГ (`lvivska`, `region_list`);
- питання шаблону змінене, стоїть у повторюваній групі чи двічі у формі (правила 1 і 3);
- у `settlement` записано місце чи дату заходу, а не місце проживання (правило 8).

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
    {"type": "select_multiple", "select_from_list_name": "vulnerability_child", "name": "vulnerability", "label": ["До яких категорій належить дитина?"], "required": true, "constraint": "not((selected(., 'none') or selected(., 'prefer_not')) and count-selected(.) > 1)", "constraint_message": ["\"Жодна\" чи \"Не бажаю відповідати\" не поєднується з іншими варіантами."]},
    {"type": "select_multiple", "select_from_list_name": "military_status_child", "name": "military_status", "label": ["Уточніть, будь ласка, до якої саме категорії належить дитина"], "relevant": "selected(${vulnerability}, 'military_veteran_family')", "required": true}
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
    {"list_name": "vulnerability_child", "name": "idp", "label": ["Дитина із сім'ї ВПО"]},
    {"list_name": "vulnerability_child", "name": "disability", "label": ["Дитина з інвалідністю"]},
    {"list_name": "vulnerability_child", "name": "special_educational_needs", "label": ["Дитина з особливими освітніми потребами"]},
    {"list_name": "vulnerability_child", "name": "orphan", "label": ["Дитина, яка втратила одного або обох батьків"]},
    {"list_name": "vulnerability_child", "name": "large_family", "label": ["Дитина з багатодітної родини"]},
    {"list_name": "vulnerability_child", "name": "low_income_family", "label": ["Дитина з малозабезпеченої родини"]},
    {"list_name": "vulnerability_child", "name": "military_veteran_family", "label": ["Дитина з родини військовослужбовця або ветерана"]},
    {"list_name": "vulnerability_child", "name": "none", "label": ["Жодна з категорій не стосується"]},
    {"list_name": "vulnerability_adult", "name": "idp", "label": ["Внутрішньо переміщена особа (ВПО)"]},
    {"list_name": "vulnerability_adult", "name": "disability", "label": ["Особа з інвалідністю"]},
    {"list_name": "vulnerability_adult", "name": "military_veteran_family", "label": ["Член родини військових"]},
    {"list_name": "vulnerability_adult", "name": "self_service_member", "label": ["Я військовослужбовець / військовослужбовиця"]},
    {"list_name": "vulnerability_adult", "name": "self_veteran", "label": ["Я ветеран / ветеранка війни"]},
    {"list_name": "vulnerability_adult", "name": "none", "label": ["Не належу до жодної з категорій"]},
    {"list_name": "vulnerability_adult", "name": "prefer_not", "label": ["Не бажаю відповідати"]},
    {"list_name": "military_status_child", "name": "service_member", "label": ["Дитина військовослужбовця"]},
    {"list_name": "military_status_child", "name": "veteran", "label": ["Дитина ветерана"]},
    {"list_name": "military_status_child", "name": "fallen_warrior", "label": ["Дитина загиблого / загиблої воїна"]},
    {"list_name": "military_status_child", "name": "missing_soldier", "label": ["Дитина безвісти зниклого воїна"]},
    {"list_name": "military_status_child", "name": "captivity_soldier", "label": ["Дитина воїна в полоні"]},
    {"list_name": "military_status_adult", "name": "service_member", "label": ["Член родини військовослужбовця"]},
    {"list_name": "military_status_adult", "name": "veteran", "label": ["Член родини ветерана"]},
    {"list_name": "military_status_adult", "name": "fallen_warrior", "label": ["Член родини загиблого воїна"]},
    {"list_name": "military_status_adult", "name": "missing_soldier", "label": ["Член родини безвісти зниклого воїна"]},
    {"list_name": "military_status_adult", "name": "captivity_soldier", "label": ["Член родини воїна в полоні"]}
  ],
  "settings": {},
  "translations": [null],
  "translated": ["constraint_message", "hint", "label"]
}
```
