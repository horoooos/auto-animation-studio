(() => {
  'use strict';
  const $ = id => document.getElementById(id);
  if (!$('hq')) return;
  const repo = 'https://github.com/horoooos/auto-animation-studio';
  const clock = new Intl.DateTimeFormat('ru-RU', {
    timeZone:'Europe/Moscow', day:'numeric', month:'long', year:'numeric',
    hour:'2-digit', minute:'2-digit'
  });
  const validDate = value => typeof value === 'string' &&
    /^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2})$/.test(value) && Number.isFinite(Date.parse(value));
  const stamp = value => clock.format(new Date(value)) + ' МСК';
  const isDay = value => {
    if (typeof value !== 'string' || !/^\d{4}-\d{2}-\d{2}$/.test(value)) return false;
    const raw = Date.parse(value + 'T00:00:00Z');
    return Number.isFinite(raw) && new Date(raw).toISOString().slice(0,10) === value;
  };
  const node = (tag, text, className = '') => {
    const n = document.createElement(tag);
    n.className = className;
    n.textContent = text;
    return n;
  };
  const external = (label, href) => {
    const a = node('a', label);
    a.href = href;
    a.target = '_blank';
    a.rel = 'noopener noreferrer';
    return a;
  };
  const time = value => {
    const t = node('time', stamp(value));
    t.dateTime = value;
    return t;
  };
  // Both source types are project-controlled configuration. Never turn
  // visitor-entered text into a URL, query, storage entry or network request.
  const httpsURL = value => {
    if (typeof value !== 'string') return null;
    try {
      const u = new URL(value);
      return u.protocol === 'https:' && !u.username && !u.password &&
        !u.port && !u.search && !u.hash ? u : null;
    } catch { return null; }
  };
  const sourceURL = value => {
    const u = httpsURL(value);
    return u?.origin === 'https://github.com' &&
      /^\/horoooos\/auto-animation-studio\/(?:pull\/\d+|actions\/runs\/\d+|commit\/[a-f0-9]+|blob\/main\/editions\/\d{4}-\d{2}-\d{2}\.json)$/.test(u.pathname) ? u.href : null;
  };
  const roleSourceURL = value => {
    const u = httpsURL(value);
    return sourceURL(value) || (
      u?.origin === 'https://www.youtube.com' && /^\/shorts\/[A-Za-z0-9_-]{11}$/.test(u.pathname) ? u.href : null);
  };
  const states = {
    merged:['В основном коде',''], verified:['Проверено',''],
    in_progress:['В работе по последней сверке','warn'],
    pending:['Ожидает проверки','warn'], blocked:['Есть препятствие','bad']
  };
  const evidence = value => {
    const row = node('div', '', 'hq-evidence');
    if (validDate(value.at)) row.append(time(value.at));
    if (value.href) row.append(external(value.label, value.href));
    return row;
  };
  const task = (item, href) => {
    const card = node('article','','hq-task');
    const top = node('div','','hq-task-head');
    const [label, style] = states[item.state];
    top.append(node('h4',item.title),node('span',label,style));
    card.append(top,node('p',item.detail),evidence({at:item.verifiedAt, href, label:item.source.label}));
    return card;
  };
  let lastSnapshot = null;
  let lastPlan = null;
  let loading = null;

  function showSnapshot(data) {
    if (data.version !== 1 || !validDate(data.checkedAt) ||
        !Array.isArray(data.roles) || !Array.isArray(data.tasks)) throw Error('Invalid public snapshot');
    const validRoles = data.roles.filter(r => r && typeof r.title === 'string' && typeof r.scope === 'string');
    const roles = $('hq-roles');
    const cards = validRoles.map(role => {
      const card = node('li','',role.director === true ? 'hq-lead' : '');
      card.append(node('h4',role.title),node('p',role.scope));
      const recent = role.lastAction;
      if (recent && Object.hasOwn(states, recent.state) && validDate(recent.verifiedAt) &&
          Date.parse(recent.verifiedAt) <= Date.parse(data.checkedAt) && typeof recent.detail === 'string') {
        const [label, style] = states[recent.state];
        const state = node('div','','hq-role-state');
        state.append(node('span',label,style),node('p',recent.detail));
        const href = roleSourceURL(recent.source?.url);
        state.append(evidence({at:recent.verifiedAt, href, label:recent.source?.label || 'Источник'}));
        card.append(state);
      }
      return card;
    });
    roles.replaceChildren(...(cards.length ? cards : [node('li','Состав не подтверждён в публичном срезе.')]));
    const work = [], counts = new Map();
    for (const item of data.tasks) {
      if (!item || !Object.hasOwn(states, item.state) || !validDate(item.verifiedAt) || Date.parse(item.verifiedAt) > Date.parse(data.checkedAt) ||
          typeof item.title !== 'string' || typeof item.detail !== 'string' ||
          typeof item.source?.label !== 'string') continue;
      const href = sourceURL(item.source.url);
      if (href) {
        work.push(task(item, href));
        counts.set(item.state, (counts.get(item.state) || 0) + 1);
      }
    }
    $('hq-counts').replaceChildren(...Array.from(counts, ([state, count]) => {
      const [label, style] = states[state];
      return node('span',label + ' · ' + count,style);
    }));
    $('hq-tasks').replaceChildren(...(work.length ? work : [node('p','Нет задач с подтверждённым публичным источником.')]));
    lastSnapshot = data.checkedAt;
    $('hq-stamp').textContent = 'Проверено ' + stamp(lastSnapshot) + '. Не онлайн.';
    const intake = $('hq-intake');
    const candidate = httpsURL(data.intakeUrl);
    const verifiedIntake = candidate?.hostname.endsWith('.chatgpt.site') ? candidate : null;
    intake.hidden = !verifiedIntake;
    if (verifiedIntake) intake.href = verifiedIntake.href;
    else intake.removeAttribute('href');
  }

  function refresh() {
    if (loading) return loading;
    loading = fetch('hq-snapshot.json',{cache:'no-store'}).then(r => {
      if (!r.ok) throw Error('Snapshot unavailable');
      return r.json();
    }).then(showSnapshot).catch(() => {
      if (lastSnapshot) {
        $('hq-stamp').textContent = 'Не удалось обновить. Последний срез: ' + stamp(lastSnapshot) + '.';
        return;
      }
      $('hq-stamp').textContent = 'Публичный срез недоступен.';
      $('hq-roles').replaceChildren(node('li','Состав команды не удалось загрузить.'));
      $('hq-tasks').replaceChildren(node('p','Нет подтверждённых данных о задачах.'));
    }).finally(() => { loading = null; });
    return loading;
  }

  function showPlan(data) {
    if (!Array.isArray(data?.days) || !isDay(data.today) || !validDate(data.updated)) return planUnavailable();
    const days = data.days.filter(d => isDay(d?.day) && Array.isArray(d.renderSlots) && d.renderSlots.length === 7)
      .sort((a,b) => a.day.localeCompare(b.day));
    const day = days.find(d => d.day > data.today) || days.find(d => d.day === data.today);
    if (!day) return planUnavailable();
    const ready = day.renderSlots.filter(slot => slot?.state === 'ready').length;
    const top = node('div','','hq-task-head');
    top.append(node('h4','Календарь выпуска'),node('span',ready + ' из 7',ready === 7 ? '' : 'warn'));
    const label = new Intl.DateTimeFormat('ru-RU',{timeZone:'UTC',day:'numeric',month:'long'}).format(new Date(day.day + 'T12:00:00Z'));
    const summary = ready + ' из 7 сценариев на ' + label + ' прошли входную проверку. Это не число готовых роликов или публикаций.';
    const proof = evidence({at:data.updated, href:repo + '/blob/main/editions/' + day.day + '.json',label:'Файл календаря'});
    if (/^\d+$/.test(data.run)) proof.append(external('Запуск Pages', repo + '/actions/runs/' + data.run));
    $('hq-plan').replaceChildren(top,node('p',summary),proof);
    lastPlan = data.updated;
  }

  function planUnavailable() {
    const card = $('hq-plan');
    if (lastPlan) {
      let note = card.querySelector('.hq-plan-error');
      if (!note) {
        note = node('p','Новый снимок календаря недоступен. Выше последняя проверка.','hq-plan-error');
        card.append(note);
      }
    } else card.replaceChildren(node('h4','Календарь выпуска'),node('p','Нет проверенных данных о готовности сценариев.'));
  }

  const form = $('hq-form'), draft = $('hq-draft'), preview = $('hq-preview'), result = $('hq-composer-status');
  form.addEventListener('submit', event => {
    event.preventDefault();
    const title = $('hq-task').value.trim(), target = $('hq-result').value.trim();
    if (!title || !target) {
      result.textContent = 'Заполни оба поля. Ничего не отправлено.';
      return;
    }
    draft.value = 'Задача для студии «А что, если…»\nКому: ' + $('hq-role').value +
      '\nЧто сделать: ' + title + '\nКакой результат нужен: ' + target;
    preview.hidden = false;
    result.textContent = 'Черновик готов. Ничего не отправлено.';
  });
  form.addEventListener('input', () => {
    draft.value = '';
    preview.hidden = true;
    result.textContent = 'Ничего не отправлено.';
  });
  $('hq-copy').addEventListener('click', async () => {
    if (!draft.value) return;
    try {
      await navigator.clipboard.writeText(draft.value);
      result.textContent = 'Текст скопирован. Ничего не отправлено.';
    } catch {
      draft.focus();
      draft.select();
      result.textContent = 'Скопируй выделенный текст вручную. Ничего не отправлено.';
    }
  });
  $('hq-build').disabled = false;
  window.studioHQ = Object.freeze({refresh,showPlan,planUnavailable});
})();
