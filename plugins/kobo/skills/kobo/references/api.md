# Запити до Kobo зі сторінки eu.kobotoolbox.org

## Зміст
1. Помічник
2. Форми: список і подробиці
3. Створення форми
4. Зміна форми і повернення до попередньої версії
5. Розгортання, архів, посилання
6. Доступ колегам
7. Відповіді: читання, виправлення, статуси, видалення
8. Excel, фото й файли
9. Копія перед зміною

## 1. Помічник

- Відкрий у браузері `https://eu.kobotoolbox.org/`. Входити в акаунт не треба.
- Виконай помічник нижче **дослівно**, нічого не скорочуючи й не переписуючи. У ньому закладено правила
  безпеки: ключ іде лише на eu.kobotoolbox.org, ключі головних акаунтів не приймаються.
- Потім виконай `await kobo.connect('<ключ>')`. Ключ з `kobo-ключ.txt` вписуй прямо в цей виклик:
  працівник дав його саме для роботи з його Kobo. У відповідях працівнику ключ не повторюй.
- Кожен фрагмент коду з цього файлу запускай як `(async () => { … })()`. Тоді працюють і `await`, і
  `return`.
- Один запуск має тривати не довше 20 секунд. Вивантаження в Excel роби кількома запусками: перший створює
  його, наступні лише перевіряють через `kobo.wait` (розділ 8).
- Сторінка може не дати виконати код: тоді буде помилка про Content Security Policy чи `unsafe-eval`, або
  після запуску `typeof kobo` дорівнюватиме `'undefined'`. Тоді відкрий
  `https://eu.kobotoolbox.org/static/favicon.png` і виконай помічник там. Це той самий сайт, усе інше
  працює так само.
- Після перезавантаження сторінки чи переходу на іншу помічник зникає. Виконай його і `kobo.connect` знову.

```js
window.kobo = (() => {
  const SITE = 'https://eu.kobotoolbox.org';
  const MAIN = ['kobo_ymbefree', 'kobo_edobro'];
  const ROLES = {
    view: ['view_asset', 'view_submissions'],
    edit: ['view_asset', 'change_asset', 'view_submissions', 'add_submissions', 'change_submissions',
      'validate_submissions'],
    full: ['view_asset', 'change_asset', 'manage_asset', 'view_submissions', 'add_submissions',
      'change_submissions', 'delete_submissions', 'validate_submissions'],
  };
  let key = null;
  let me = null;
  const last = (url) => url.replace(/\/$/, '').split('/').pop();
  const has = (asset, user) => new Set((asset.permissions || [])
    .filter((p) => last(p.user) === user).map((p) => last(p.permission)));

  // Kobo request with the employee's key: {status, data}. status 0 means Kobo never answered.
  async function kobo(method, path, body) {
    const url = new URL(path, SITE);
    if (location.origin !== SITE || url.origin !== SITE) return {status: 0, data: {}, error: 'лише на сторінці Kobo'};
    if (!key) return {status: 0, data: {}, error: 'спершу kobo.connect(ключ)'};
    const form = body instanceof FormData;
    let r;
    try {
      r = await fetch(url, {
        method,
        credentials: 'omit', // only the key decides whose account this is
        headers: {
          Authorization: 'Token ' + key,
          Accept: 'application/json',
          ...(body === undefined || form ? {} : {'Content-Type': 'application/json'}),
        },
        body: body === undefined || form ? body : JSON.stringify(body),
      });
    } catch (e) {
      // a change may still have reached Kobo: check before repeating it
      return {status: 0, data: {}, error: 'немає зв\'язку з Kobo', maybeSent: method !== 'GET'};
    }
    const text = await r.text();
    let data = text;
    try { data = JSON.parse(text); } catch (e) { /* not JSON: keep the text */ }
    return {status: r.status, data};
  }

  // A refused key never replaces the one already working.
  kobo.connect = async (k) => {
    const clean = String(k).replace(/[\s\u200b-\u200d\u2060\ufeff]/g, '');
    if (!/^[0-9a-f]{40}$/i.test(clean)) return {ok: false, why: 'ключ не підійшов'};
    const before = key;
    key = clean;
    const who = await kobo('GET', '/me/');
    if (who.status === 200 && !MAIN.includes(who.data.username)) {
      me = who.data.username;
      return {ok: true, username: me};
    }
    key = before;
    if (who.status === 200) return {ok: false, why: 'головний акаунт організації'};
    if (who.status === 401 || who.status === 403) return {ok: false, why: 'ключ не підійшов', status: who.status};
    return {ok: false, why: 'Kobo не відповідає', status: who.status};
  };

  kobo.all = async (path) => {
    const out = [];
    for (let next = path; next;) {
      const r = await kobo('GET', next);
      if (r.status !== 200) return r;
      out.push(...r.data.results);
      next = r.data.next;
    }
    return {status: 200, data: out};
  };

  // Gives `user` every permission of `role` the form lacks, one at a time, never touching anyone else.
  kobo.share = async (uid, user, role = 'full') => {
    if (!ROLES[role]) return {ok: false, error: 'роль: view, edit або full'};
    const asset = `/api/v2/assets/${uid}/`;
    const got = await kobo('GET', asset);
    if (got.status !== 200) return {ok: false, status: got.status, error: got.data};
    const a = got.data;
    const assignable = new Set((a.assignable_permissions || []).map((p) => last(p.url)));
    const wanted = ROLES[role].filter((p) => !assignable.size || assignable.has(p));
    const before = has(a, user);
    for (const p of wanted.filter((p) => !before.has(p))) {
      // Kobo answers a permission it already has with the existing one; the re-read below decides
      await kobo('POST', `${asset}permission-assignments/`, {
        user: `${SITE}/api/v2/users/${user}/`,
        permission: `${SITE}/api/v2/permissions/${p}/`,
      });
    }
    const after = has((await kobo('GET', asset)).data, user);
    const missing = wanted.filter((p) => !after.has(p));
    return {ok: missing.length === 0, missing};
  };

  // The employee's own forms that no organisation fully has. A form one organisation fully has is left
  // alone, even if the other has a little: that may be on purpose.
  kobo.unshared = async () => {
    const forms = await kobo.all('/api/v2/assets/?q=asset_type:survey&limit=300');
    if (forms.status !== 200) return forms;
    const out = [];
    for (let a of forms.data.filter((f) => f.owner__username === me)) {
      if (!a.permissions) a = (await kobo('GET', `/api/v2/assets/${a.uid}/`)).data;
      const state = MAIN.map((user) => {
        const got = has(a, user);
        return ROLES.full.every((p) => got.has(p)) ? 'full' : got.size ? 'partial' : 'none';
      });
      if (!state.includes('full')) out.push({uid: a.uid, name: a.name, kobo_ymbefree: state[0], kobo_edobro: state[1]});
    }
    return {status: 200, data: out};
  };

  // Projects named in the descriptions of every form the employee sees (exactly as written), and the employee's own
  // forms without one.
  kobo.projects = async () => {
    const forms = await kobo.all('/api/v2/assets/?q=asset_type:survey&limit=300');
    if (forms.status !== 200) return forms;
    const projects = {};
    const missing = [];
    for (const a of forms.data) {
      const d = (a.settings || {}).description || '';
      if (d.trim()) projects[d] = (projects[d] || 0) + 1;
      else if (a.owner__username === me) missing.push({uid: a.uid, name: a.name});
    }
    return {status: 200, projects, missing};
  };

  // Deploys the current version: the first time POST, afterwards PATCH with that version (an archived form stays
  // archived).
  kobo.deploy = async (uid) => {
    const got = await kobo('GET', `/api/v2/assets/${uid}/`);
    if (got.status !== 200) return got;
    const a = got.data;
    return a.has_deployment
      ? kobo('PATCH', `/api/v2/assets/${uid}/deployment/`, {active: a.deployment__active, version_id: a.version_id})
      : kobo('POST', `/api/v2/assets/${uid}/deployment/`, {active: true});
  };

  // Checks an export task for up to `seconds`; run again while its status is not final.
  kobo.wait = async (path, seconds = 12) => {
    const until = Date.now() + seconds * 1000;
    for (;;) {
      const r = await kobo('GET', path);
      if (r.status !== 200 || ['complete', 'error'].includes(r.data.status) || Date.now() > until) return r;
      await new Promise((ok) => setTimeout(ok, 2000));
    }
  };

  // Starts saving a file from Kobo into the browser's downloads. Only started: the browser may ask or block.
  kobo.download = async (path, filename) => {
    const url = new URL(path, SITE);
    if (location.origin !== SITE || url.origin !== SITE || !key) return {status: 0};
    let r;
    try {
      r = await fetch(url, {credentials: 'omit', headers: {Authorization: 'Token ' + key}});
    } catch (e) {
      return {status: 0, error: 'немає зв\'язку з Kobo'};
    }
    if (!r.ok) return {status: r.status};
    const blob = await r.blob();
    const link = document.createElement('a');
    link.href = URL.createObjectURL(blob);
    link.download = filename;
    link.click();
    return {status: r.status, started: filename, bytes: blob.size};
  };

  // Puts the organisation's place directory into a form: the named places with their parents and everything
  // inside them, coded with KATOTTG. Changes `content` only when every place was found exactly once.
  // {add: true} keeps the place choices the form already has; {rows: '<csv lines>'} uses lines copied from the
  // local geography.csv instead of downloading the directory. {notListed: true} adds the fallback «Моєї області
  // немає у списку» with a text question in place of district, hromada and settlement (only on request).
  const GEO_URL = 'https://raw.githubusercontent.com/alexshap2002/kobo-skill/main/plugins/kobo/skills/kobo/references/geography.csv';
  const LEVELS = ['oblast', 'district', 'hromada', 'settlement'];
  const norm = (s) => String(s).toLowerCase().replace(/['`ʼ‘]/g, '’').replace(/\s+/g, ' ').trim();
  const directory = (text) => {
    const rows = text.trim().split('\n').map((line) => {
      const [level, code, parent, name, category] = line.trim().split(',');
      return {level, code, parent, name, category};
    }).filter((x) => LEVELS.includes(x.level));
    return {rows, byCode: new Map(rows.map((x) => [x.code, x]))};
  };
  let whole = null;
  const NOT_LISTED = 'not_listed';
  kobo.places = async (places, content, {add = false, rows = null, notListed = false} = {}) => {
    if (!rows && !whole) {
      let r;
      try {
        r = await fetch(GEO_URL, {credentials: 'omit'});   // public file, never the key
      } catch (e) {
        r = null;
      }
      // The ordinary Kobo page forbids other sites; its static files do not.
      if (!r || !r.ok) return {ok: false, why: 'довідник місць не завантажився', openPage: SITE + '/static/favicon.png'};
      whole = directory(await r.text());
    }
    const geo = rows ? directory(rows) : whole;
    const own = (content.choices || []).filter((c) => LEVELS.includes(c.list_name) && c.name !== NOT_LISTED);
    // Adding directory codes next to a form's home-made ones would show every place twice.
    // Directory codes are KATOTTG (UA + 17 digits) or the directory's own CDH_… ids for the districts of Kyiv and Sevastopol.
    if (add && (!own.length || own.some((c) => !/^(UA\d{17}|CDH_)/.test(c.name)))) return {ok: false, why: 'місця у формі не з довідника'};
    const path = (x) => {
      const names = [];
      for (let p = x; p; p = geo.byCode.get(p.parent)) names.unshift(p.name);
      return names.join(' → ');
    };
    const keep = new Set();
    const missing = [];
    const ambiguous = [];
    for (const place of places) {
      let hits = geo.rows.filter((x) => x.code === place || norm(x.name) === norm(place));
      if (!hits.length) hits = geo.rows.filter((x) => x.level !== 'settlement' && norm(x.name).startsWith(norm(place) + ' '));
      const within = (x, top) => { for (let p = geo.byCode.get(x.parent); p; p = geo.byCode.get(p.parent)) if (p === top) return true; return false; };
      hits = hits.filter((x) => !hits.some((top) => within(x, top)));   // Київ the city, not Київ inside Київ
      if (!hits.length) { missing.push(place); continue; }
      if (hits.length > 1) {
        ambiguous.push({place, options: hits.slice(0, 20).map((x) => ({code: x.code, path: path(x)}))});
        continue;
      }
      for (let p = hits[0]; p; p = geo.byCode.get(p.parent)) keep.add(p.code);
      for (let inside = new Set([hits[0].code]); inside.size;) {
        const next = new Set();
        for (const x of geo.rows) if (inside.has(x.parent)) { keep.add(x.code); next.add(x.code); }
        inside = next;
      }
    }
    if (missing.length || ambiguous.length) return {ok: false, missing, ambiguous};
    const chosen = geo.rows.filter((x) => keep.has(x.code));
    const twins = new Map();
    for (const x of chosen) twins.set(x.parent + '|' + x.name, (twins.get(x.parent + '|' + x.name) || 0) + 1);
    const langs = (content.translations || [null]).length;
    const choices = chosen.map((x) => {
      const text = twins.get(x.parent + '|' + x.name) > 1 && x.category ? `${x.name} (${x.category})` : x.name;
      const c = {list_name: x.level, name: x.code, label: Array(langs).fill(text)};
      if (x.level !== 'oblast') c[LEVELS[LEVELS.indexOf(x.level) - 1]] = x.parent;
      return c;
    });
    const old = content.choices || [];
    const has = new Set(old.map((c) => c.list_name + '|' + c.name));
    const fresh = add ? choices.filter((c) => !has.has(c.list_name + '|' + c.name)) : choices;
    content.choices = (add ? old : old.filter((c) => !LEVELS.includes(c.list_name) || c.name === NOT_LISTED)).concat(fresh);
    if (notListed) {
      if (!content.choices.some((c) => c.list_name === 'oblast' && c.name === NOT_LISTED)) {
        content.choices.push({list_name: 'oblast', name: NOT_LISTED, label: Array(langs).fill('Моєї області немає у списку')});
      }
      const survey = content.survey || [];
      for (const q of survey) {
        if (['district', 'hromada', 'settlement'].includes(q.name)) q.relevant = "${oblast} != 'not_listed'";
      }
      const last = survey.map((q) => q.name).reduce((at, name, i) => (LEVELS.includes(name) ? i : at), -1);
      if (last >= 0 && !survey.some((q) => q.name === 'place_not_listed')) {
        survey.splice(last + 1, 0, {type: 'text', name: 'place_not_listed', required: true,
          label: Array(langs).fill('Де саме? Область, громада, населений пункт'), relevant: "${oblast} = 'not_listed'"});
      }
    }
    const counts = {};
    for (const c of fresh) counts[c.list_name] = (counts[c.list_name] || 0) + 1;
    return {ok: true, counts};
  };

  return kobo;
})();
```

Що повертають виклики:
- **`kobo(метод, шлях, тіло)`** → `{status, data}`. `status: 0` означає, що Kobo не відповів. Якщо при
  цьому `maybeSent: true`, зміна могла дійти: перевір, перш ніж повторювати.
- **`kobo.connect(ключ)`** → `{ok: true, username}` або `{ok: false, why}`. `why` буває: «ключ не
  підійшов», «головний акаунт організації», «Kobo не відповідає».
- **`kobo.all(шлях)`** → усі сторінки списку разом.
- **`kobo.share(uid, логін, роль)`** → `{ok, missing}`.
- **`kobo.unshared()`** → власні форми працівника, яких організація не має повністю.
- **`kobo.deploy(uid)`** → розгортає форму.
- **`kobo.wait(шлях)`** → стан вивантаження.
- **`kobo.download(шлях, назва)`** → `{started, bytes}`. Завантаження лише запущено (розділ 8).
- **`kobo.places(місця, content, {add, rows})`** → `{ok: true, counts}` — скільки варіантів місць вставлено
  у `content`, або `{ok: false, …}`, і тоді `content` не змінено (розділ 3, «Місця у формі»).

**Повертай собі лише потрібне.** Відбирай поля через `map`, а великі дані рахуй прямо на сторінці. Тоді
розмова не забивається тисячами рядків, і нічого не обрізається.

## 2. Форми: список і подробиці

```
const r = await kobo.all('/api/v2/assets/?q=asset_type:survey&limit=300');
return r.data.map((a) => ({uid: a.uid, name: a.name, owner: a.owner__username,
  status: a.deployment_status, answers: a.deployment__submission_count, project: (a.settings || {}).description}));
```

- `status`: `deployed` — розгорнута, `draft` — чернетка, `archived` — архівна.
- Форми з іншим `owner` — чужі, ними з працівником поділилися.
- Працівник називає форму назвою; знайди її `uid` у цьому списку. Якщо збігів кілька, перепитай.

Подробиці: `kobo('GET', '/api/v2/assets/<uid>/')`. Найпотрібніше там:
- `content` — вміст форми: питання й варіанти (чернетка, яку редагують);
- `has_deployment`, `version_id`, `deployed_version_id`;
- `permissions` — хто має доступ: `user` і `permission` закінчуються логіном і назвою права;
- `deployment__links` — посилання для заповнення.

Що люди заповнюють зараз (розгорнута версія): `/api/v2/assets/<uid>/versions/<deployed_version_id>/` →
`content`.

**Поширення на організацію.** Форма поділена, коли в `permissions` є `kobo_ymbefree` або `kobo_edobro` з
усіма правами `full`.
- Власні форми працівника, яких жодна організація не має повністю: `await kobo.unshared()`. Повертає `uid`, `name` і стан для
  кожної організації: `full`, `partial` або `none`.
- Поділитися або доповнити права: `kobo.share(uid, 'kobo_ymbefree')` чи `kobo.share(uid, 'kobo_edobro')`.

**Проєкт форми** — це її опис (`settings.description`). Проєкти й власні форми без проєкту:
`await kobo.projects()`. Записати проєкт у власну форму:
```
const project = 'Назва проєкту';
const r = await kobo('PATCH', '/api/v2/assets/<uid>/', {settings: {description: project}});
return {status: r.status, saved: r.status === 200 && (r.data.settings || {}).description === project};
```
Решту налаштувань форми Kobo лишає. Нової версії це не створює, розгортати не треба.

## 3. Створення форми

Спершу запитай про вид форми, організацію і проєкт і звір форму з її шаблоном (SKILL.md, «Чотири шаблони
форми»).

**З вмісту** (формат — у `forms.md`):
```
const project = 'Назва проєкту';   // до літери як у kobo.projects()
const r = await kobo('POST', '/api/v2/assets/', {name: 'Назва', asset_type: 'survey', content, settings: {description: project}});
return {status: r.status, uid: r.data.uid, project: (r.data.settings || {}).description};   // 201 — створено
```
Якщо `project` не збігся, запиши проєкт рецептом із розділу 2. Під час створення Kobo вміст не перевіряє.
Помилки він назве при розгортанні: відповідь 400 з поясненням. Тоді виправ вміст і розгорни ще раз.

**Місця у формі.** Варіанти для `oblast`, `district`, `hromada` і `settlement` беруться лише з довідника
організації `geography.csv`: 27 областей, 139 районів, 1 769 громад і 29 641 населений пункт, код кожного —
КАТОТТГ. Вигадувати коди чи вписувати місця вручну не можна.
1. Спитай працівника, де працює проєкт: які області, райони чи громади. Громада потрапляє у форму з усіма
   своїми населеними пунктами, район — з усіма громадами, область — з усім, що в ній є. Можна назвати й
   окреме місто чи село: тоді у форму потрапить лише воно зі своєю громадою, районом і областю.
2. `kobo.places` працює лише на запасній сторінці: звичайна сторінка Kobo не дає завантажити довідник. Тому
   перед ним відкрий `https://eu.kobotoolbox.org/static/favicon.png`, виконай там помічник і `kobo.connect`
   (розділ 1). Усе інше на цій сторінці працює так само, повертатися на звичайну не треба.
3. Вставляй місця в тому ж запуску, що й створення форми, перед `POST`. Усі місця форми передавай одним
   викликом: він замінює всі варіанти місць у `content`.
   ```
   const g = await kobo.places(['Солонківська громада', 'Житомирська область'], content);
   if (!g.ok) return g;   // форма ще не змінена
   ```
4. Що робити з відмовою:
   - `missing` — такої назви в довіднику немає. Назву пиши повністю, як у довіднику: «Львівська область»,
     «Львівський район», «Солонківська громада». Перевір написання в `references/geography.csv` і спитай
     працівника.
   - `ambiguous` — назва трапляється кілька разів: покажи працівнику варіанти (`path`) і передай код
     вибраного замість назви.
   - `why: 'довідник місць не завантажився'` — ти не на запасній сторінці (пункт 2). Якщо й на ній не
     вийшло, передай рядки з файлу сам (пункт 6).
5. **Пошук без Kobo.** Знайти код, громаду чи район місця можна просто у файлі `references/geography.csv`:
   колонки `level`, `code`, `parent`, `name`, `category`; `parent` — код громади, району чи області, куди
   входить місце. Шукай за назвою, далі йди вгору за `parent`. Сторінка Kobo, ключ і крок 5 зі `SKILL.md` для
   такої довідки не потрібні.
6. **Без завантаження.** Якщо довідник не завантажується, знайди у файлі рядки потрібних місць, усіх їхніх
   населених пунктів і всіх місць вище за ними (громада, район, область) і передай їх текстом, як у файлі:
   ```
   const rows = `oblast,UA46000000000026241,,Львівська область,область
   district,UA46060000000042587,UA46000000000026241,Львівський район,
   hromada,UA46060430000091455,UA46060000000042587,Солонківська громада,
   settlement,UA46060430070016804,UA46060430000091455,Зубра,село`;   // і решта сіл громади
   const g = await kobo.places(['Солонківська громада'], content, {rows});
   ```
   Так вставляй громаду чи кілька. Цілий район чи область цим способом не передавай: це тисячі рядків.
7. **Запасний варіант «Моєї області немає у списку»** — лише на вимогу (`SKILL.md`, «Чотири шаблони форми»,
   п. 5). Той самий виклик з `{notListed: true}`, після того як питання про місце вже є в `content.survey`:
   ```
   const g = await kobo.places(['Харківська область', 'Донецька область'], content, {notListed: true});
   ```
   В області з'являється останній варіант `not_listed`; район, громада й населений пункт тоді не питаються,
   натомість з'являється текстове питання `place_not_listed` («Де саме? Область, громада, населений пункт»).
   Наступні виклики `kobo.places`, зокрема з `{add: true}`, цей варіант зберігають.
8. **Нове місце у формі, де вже є відповіді.** Старих варіантів не замінюй (`SKILL.md`, «Захист», п. 3):
   додай лише нові. Спершу копія форми (розділ 9), тоді на запасній сторінці (пункт 2):
   ```
   const path = '/api/v2/assets/<uid>/';
   const content = (await kobo('GET', path)).data.content;
   const g = await kobo.places(['Пузирі'], content, {add: true});   // наявні варіанти лишаються
   if (!g.ok) return g;
   const r = await kobo('PATCH', path, {content});
   return {status: r.status, added: g.counts};
   ```
   - Додаються лише рядки, яких у формі ще немає: саме місце, все, що в ньому, і все, що над ним.
   - Якщо місце в довіднику одне, але не там, де чекає працівник (він каже «на Харківщині», а село є лише на
     Полтавщині) чи не в тій області, що решта місць форми, спершу назви йому громаду, район і область і
     спитай, чи це воно.
   - `why: 'місця у формі не з довідника'` — це стара форма: списки місць у ній називаються інакше або
     варіанти мають власні коди (`lvivska`, `zubra`). Тоді додай один рядок вручну в її власний список:
     код місця — з довідника, колонки-фільтри — ті самі й з тими самими кодами, що в сусідніх рядках, підпис —
     стільки разів, скільки у формі мов. Якщо громади, району чи області цього місця у формі ще немає, додай
     так само і їх. Наявних кодів форми не перейменовуй: на них тримаються старі відповіді.
     Про шаблон при цьому не питай і форму не переробляй (`SKILL.md`, «Чотири шаблони форми», п. 7).
   - Додати місце — це не зміна питань шаблону: питання про відхилення від шаблону не став.
   - Після зміни форму треба розгорнути заново (розділ 5); спитай працівника.

**Копія наявної форми:** те саме тіло, але `{clone_from: '<uid>', name: 'Назва', asset_type: 'survey',
settings: {description: project}}`.

**З файлу XLSForm** (Excel у робочій теці): прочитай аркуші `survey`, `choices` і `settings` будь-яким
способом, перетвори їх на вміст форми (`forms.md`, розділ 1) і створи форму з нього. Сам файл на сторінку не
передавай: переписаний вручну, він легко псується. Перед створенням скажи працівнику, скільки питань
вийшло.

**Далі для кожної нової форми:**
1. Поділися з організацією: `await kobo.share(uid, 'kobo_ymbefree')` для «Будь вільний»,
   `'kobo_edobro'` для «Є добро», для обох — обидва виклики. Перевір, що `ok: true`.
2. Розгорни її: `await kobo.deploy(uid)`. Відповідь 200 чи 201 означає успіх. Дай посилання (розділ 5).

## 4. Зміна форми і повернення до попередньої версії

1. Збережи копію форми (розділ 9).
2. Знайди місце зміни. Повертай собі лише короткий перелік питань, а не весь вміст:
   ```
   const c = (await kobo('GET', '/api/v2/assets/<uid>/')).data.content;
   return c.survey.map((q, i) => [i, q.type, q.name, (q.label || [])[0]]);
   ```
3. Якщо у формі вже є відповіді (`deployment__submission_count` більше 0), вважай, що відповіді є на всі
   наявні питання й варіанти. Ризиковану зміну спершу обговори з працівником (SKILL.md, «Захист», п. 3).
4. Зміну роби на сторінці одним фрагментом. Вміст форми в розмову не переписуй: так ненароком не зіпсуєш
   інші питання.
   ```
   const path = '/api/v2/assets/<uid>/';
   const c = (await kobo('GET', path)).data.content;
   c.survey.splice(5, 0, {type: 'integer', name: 'children_n', label: ['Скільки дітей?']});   // приклад
   return (await kobo('PATCH', path, {content: c})).status;   // 200 — збережено
   ```
   Колонки, задані списками, мають бути в `translated` (`forms.md`, розділ 1).
5. Якщо форма розгорнута і зміни мають запрацювати одразу, виконай `kobo.deploy(uid)`.

**Повернути попередню версію.** Kobo зберігає всі версії форми:
1. Список версій: `kobo.all('/api/v2/assets/<uid>/versions/?limit=100')` → `uid`, `date_modified`,
   `date_deployed`.
2. Поверни вибрану версію прямо на сторінці:
   ```
   const v = await kobo('GET', '/api/v2/assets/<uid>/versions/<версія>/');
   if (v.status !== 200) return v;
   return (await kobo('PATCH', '/api/v2/assets/<uid>/', {content: v.data.content})).status;
   ```
3. За потреби розгорни.

Версії Kobo — головний шлях повернення. Копія в `Kobo-копії` — запасний, коли потрібної версії в Kobo
немає. Тоді візьми `content` з файлу копії й збережи його так само.

## 5. Розгортання, архів, посилання

- **Розгорнути** (нову форму чи нову версію): `kobo.deploy(uid)`. Відповідь 400 означає помилку у вмісті
  форми: Kobo пояснить, що не так.
- **Архівувати** (форма перестає приймати відповіді):
  `kobo('PATCH', '/api/v2/assets/<uid>/deployment/', {active: false})`.
- **Повернути з архіву:** той самий запит з `{active: true}`.
- **Посилання.** Після розгортання в подробицях форми є `deployment__links`:
  - `url` — веб-форма для заповнення в браузері;
  - `offline_url` — та сама форма для роботи без інтернету.

  У KoboCollect збирачі додають сервер `https://kc-eu.kobotoolbox.org` і свій логін, а потім завантажують
  форму («Get Blank Form»). Бачать вони лише форми, якими з ними поділилися.

## 6. Доступ колегам

Потрібні логін колеги в Kobo і назва форми. Якщо їх немає, запитай: «Який у Петра логін у Kobo і до якої
форми дати доступ?»

- **Чи є такий користувач:** `kobo('GET', '/api/v2/users/<логін>/')` → 200.
- **Дати доступ:** `kobo.share(uid, '<логін>', 'view' | 'edit' | 'full')`.
  - `view` — лише бачити форму й відповіді;
  - `edit` — ще й змінювати форму, додавати й виправляти відповіді;
  - `full` — усе, зокрема видаляти.
- **Де в колеги є доступ:** переглянь `permissions` у подробицях власних форм працівника й назви ті, де є
  цей логін.
- **Відкликати.** Ніколи не відкликай доступ у `kobo_ymbefree` і `kobo_edobro`.
  1. Спершу запитай: «Петро (<логін>) більше не бачитиме форму "<назва>" і її відповіді. Забрати доступ?
     Ви впевнені?»
  2. Після «так» виконай:
     ```
     const a = (await kobo('GET', '/api/v2/assets/<uid>/')).data;
     for (const p of a.permissions.filter((p) => p.user.endsWith('/users/<логін>/'))) {
       await kobo('DELETE', p.url);   // 204, або 404, якщо право вже зникло разом з іншим
     }
     ```

## 7. Відповіді: читання, виправлення, статуси, видалення

- **Усі відповіді в порядку подання:**
  `kobo.all('/api/v2/assets/<uid>/data/?limit=1000&sort=' + encodeURIComponent('{"_id":1}'))`. Форма,
  яку ще не розгортали, відповідей не має: Kobo відповідає 400.
- **Великі дані:**
  - рахуй підсумки прямо на сторінці й повертай лише цифри. Бери лише потрібні питання:
    `&fields=` + `encodeURIComponent('["oblast"]')` (назва — як ключ у записі; питання з групи — з групою: `contacts/phone`);
  - якщо потрібні самі записи, бери частинами: `&start=0&limit=100`, `&start=100…`.

  Як виглядають записи, описано в `data-and-reports.md`.
- **Про які записи каже працівник.** `_id` — це внутрішній номер Kobo, довге число. «Запис 12» у словах
  працівника — найчастіше 12-й рядок таблиці чи Excel у порядку подання, а не `_id`. Знайди записи за
  порядком або за змістом (ім'я, дата) і покажи їх працівнику, перш ніж щось змінювати.
- **Записи за `_id`:**
  `'/api/v2/assets/<uid>/data/?query=' + encodeURIComponent(JSON.stringify({_id: {$in: [412345678]}}))`.
- **Чужа форма.** Перед зміною перевір у `permissions`, що працівник має право: `change_submissions` для
  виправлень, `validate_submissions` для статусів, `delete_submissions` для видалення. Якщо права немає, копію не роби й скажи:
  «Цю форму з вами поділили лише для перегляду, тому змінити запис не вийде. Попросіть власника форми
  (<логін>) дати вам право на редагування.»
- **Виправити значення** (питання не з повторюваної групи):
  ```
  const r = await kobo('PATCH', '/api/v2/assets/<uid>/data/bulk/',
    {payload: {submission_ids: [412345678], data: {'household/hh_size': '4', city: 'lviv'}}});
  return {status: r.status, failures: r.data.failures};   // 200 і 0 — усе виправлено
  ```
  - Значення пиши, як у даних: технічну назву варіанта, а не підпис.
  - Питання в групі пиши повним шляхом.
  - Питання з повторюваних груп так не змінити. Їх виправляють у Kobo вручну: Data → запис → Edit.
- **Статус перевірки:**
  ```
  kobo('PATCH', '/api/v2/assets/<uid>/data/validation_statuses/',
    {payload: {submission_ids: [412345678], 'validation_status.uid': 'validation_status_approved'}})
  ```
  Інші статуси: `validation_status_not_approved`, `validation_status_on_hold`.
- **Видалити відповіді** (лише після «так»): для кожного `_id`
  `kobo('DELETE', '/api/v2/assets/<uid>/data/<_id>/')` → 204.
- **Видалити форму** (лише після «так»): `kobo('DELETE', '/api/v2/assets/<uid>/')` → 204.

## 8. Excel, фото й файли

**Excel з людськими підписами** (так само, як вивантажує сам Kobo):
1. Перший запуск створює вивантаження:
   ```
   const c = await kobo('POST', '/api/v2/assets/<uid>/exports/', {type: 'xls', lang: '_default',
     fields_from_all_versions: true, hierarchy_in_labels: false, group_sep: '/', multiple_select: 'both'});
   return {status: c.status, export: c.data.uid, error: c.status > 201 ? c.data : undefined};
   ```
   201 означає, що вивантаження створено. 200 — таке саме вже готується, бери його `uid`. 400 буває, якщо
   форму ще не розгортали.
2. Наступні запуски перевіряють і, коли готово, завантажують:
   ```
   const s = await kobo.wait('/api/v2/assets/<uid>/exports/<export>/');
   if (s.data.status === 'complete') return await kobo.download(s.data.result, 'Назва форми.xlsx');
   return {status: s.status, state: s.data.status};   // ще не готово — запусти знову
   ```
3. `started` означає лише, що завантаження почалося. Скажи працівнику: «Файл "Назва форми.xlsx" має
   з'явитися в теці «Завантаження». Якщо з'явиться питання про завантаження, натисніть "Дозволити".»
4. Якщо завантаження не почалося чи працівник каже, що файлу немає:
   - до 200 записів — збери Excel сам з записів (розділ 7) і поклади в робочу теку;
   - більше — попроси завантажити його в самому Kobo: форма → **Data** → **Downloads**. Вивантаження, яке
     ти вже створив, буде там у списку.

**Фото й файли** відповіді лежать у записі в `_attachments`:
- пропускай ті, де `is_deleted: true`;
- щоб зберегти файл: `kobo.download(att.download_url, att.media_file_basename)`.

Фото бувають великі, тому спершу скажи, скільки їх, і завантажуй лише потрібні. Перед кількома файлами
скажи: «Якщо з'явиться питання про завантаження кількох файлів, натисніть "Дозволити"». Потім спитай, чи
файли з'явилися.

## 9. Копія перед зміною

**Де.** Копії лежать у робочій теці працівника: `Kobo-копії/<назва форми>/`. У назві теки заміни символи
`/ \ : * ? " < > |` на `-`. Кожна копія — це файл з датою й часом у назві, наприклад
`2026-11-05 14-30 форма.json`.

**Як.** Повертай копію зі сторінки готовим текстом (`return JSON.stringify(…)`) і записуй його у файл
дослівно, без скорочень і «…». Записуй так само, як будь-який файл у робочу теку. Після запису перевір, що
файл є і в ньому стільки питань чи записів, скільки в Kobo. Якщо чогось бракує (результат зі сторінки
прийшов обрізаним), бери менші частини. Поки копія неповна, зміну не роби.

**Форма** — перед будь-якою її зміною:
```
const g = await kobo('GET', '/api/v2/assets/<uid>/');
if (g.status !== 200) return g;
const a = g.data;
return JSON.stringify({uid: a.uid, name: a.name, saved: new Date().toISOString(),
  deployed_version_id: a.deployed_version_id, content: a.content});
```
Збережи це як `… форма.json`.

**Відповіді:**
- **Перед виправленням значень чи статусів** зберігай лише `_id` і старі значення того, що зміниться,
  наприклад `[{"_id": 412345678, "city": "kyiv"}]`. Файл — `… старі значення.json`. Цього досить, щоб
  повернути.
- **Перед видаленням до 20 записів** (окремих чи всієї форми) зберігай їх повністю: запит за `_id`
  (розділ 7), частинами по 10. Файл — `… відповіді.json`.
- **Перед видаленням понад 20 записів чи форми з ними** копією буде Excel, який вивантажує сам Kobo
  (розділ 8): він точний і не проходить через розмову. Попроси: «Файл "<назва форми>.xlsx" має з'явитися в
  теці «Завантаження». Перенесіть його, будь ласка, в теку «Kobo-копії» у вашій теці «<назва теки>» і напишіть
  "готово".» Перевір, що файл там є і не порожній, і лише тоді видаляй.

Фото в копію не входять.

**Повернути з копії:**
- форму — розділ 4;
- значення — виправленням зі `… старі значення.json` (розділ 7).

Видалені відповіді назад у Kobo повертає адміністратор.
