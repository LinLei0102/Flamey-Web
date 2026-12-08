(() => {
  'use strict';
  const config = window.FlameyAnalyticsConfig;
  if (!config || !/^phc_[A-Za-z0-9]+$/.test(config.projectToken)) return;
  const prefix = 'Flamey.Analytics.v1.';
  const consentKey = prefix + 'consent', sessionKey = prefix + 'session';
  const allowedEvents = new Set(['page_opened', 'game_loaded', 'loading_failed', 'new_game_started',
    'game_continued', 'tutorial_completed', 'first_upgrade_purchased', 'first_skill_point_spent',
    'train_evolution_unlocked', 'game_completed', 'session_duration', 'itch_page_clicked', 'x_page_clicked']);
  const milestones = {tutorial_completed: 1, first_upgrade_purchased: 2, first_skill_point_spent: 4,
    train_evolution_unlocked: 8, game_completed: 16, new_game_started: 32};
  const read = (storage, key) => { try { return window[storage].getItem(key); } catch (_) { return null; } };
  const write = (storage, key, value) => { try { window[storage].setItem(key, value); } catch (_) {} };
  const remove = (storage, key) => { try { window[storage].removeItem(key); } catch (_) {} };
  const runPattern = /^[a-f0-9]{32}$/i;
  const forcedOff = navigator.globalPrivacyControl === true || navigator.doNotTrack === '1';
  let choice = read('localStorage', consentKey);
  let enabled = choice === 'yes' && !forcedOff;
  let session = null, state = emptyState(), run = '', language = /^ru\b/i.test(navigator.language) ? 'ru' : 'en';
  let gameActive = false, startedAt = null, loaded = false, failure = null, menuVisible = false;
  let pageSent = false, loadedSent = false, failureSent = false, inFlight = null, retryAt = 0;
  const pageAt = new Date().toISOString();
  let traffic = {};

  function emptyState() { return {queue: [], totals: {}, reported: {}, seen: {}, checkpoint: null}; }
  function uuid() { return crypto.randomUUID(); }
  function key() { return prefix + session; }
  function persist() {
    if (enabled && session) write('localStorage', key(), JSON.stringify({...state, storedAt: Date.now()}));
  }
  function source() {
    const params = new URL(location.href).searchParams;
    const campaign = name => /^[a-z0-9._-]{1,48}$/i.test(params.get(name) || '') ? params.get(name) : undefined;
    let referrer;
    try { referrer = new URL(document.referrer).hostname; } catch (_) {}
    return {traffic_source: campaign('utm_source') || referrer || 'direct',
      utm_medium: campaign('utm_medium'), utm_campaign: campaign('utm_campaign')};
  }
  function event(name, extra = {}, id = uuid()) {
    return {event: name, uuid: id, distinct_id: session, timestamp: new Date().toISOString(), properties: {
      $session_id: session, $process_person_profile: false, $geoip_disable: true, $ip: null,
      $lib: 'flamey-manual', $lib_version: '1',
      build_version: config.buildVersion, app_version: config.appVersion, language,
      ...traffic, ...(run ? {run_id: run} : {}), ...extra
    }};
  }
  function validEvent(item) {
    return item && allowedEvents.has(item.event) && typeof item.uuid === 'string' &&
      typeof item.distinct_id === 'string' && item.properties && typeof item.properties === 'object';
  }
  function enqueue(item) {
    if (state.queue.some(old => old.uuid === item.uuid)) return;
    // Keep only the latest unsent duration total; totals are aggregated with MAX, never SUM.
    const duration = item.event === 'session_duration' ? state.queue.findIndex(old => old.event === item.event &&
      old.distinct_id === item.distinct_id && old.properties.run_id === item.properties.run_id &&
      !inFlight?.ids.has(old.uuid)) : -1;
    if (duration >= 0) state.queue.splice(duration, 1);
    // shortcut: retain at most 64 offline events; use IndexedDB if extended offline analytics becomes necessary.
    if (state.queue.length >= 64) state.queue.shift();
    state.queue.push(item);
  }
  function capture(name, milestone = 0) {
    if (!enabled || !session || !allowedEvents.has(name)) return;
    let id;
    if (milestone) {
      if (milestones[name] !== milestone || !runPattern.test(run) || ((state.seen[run] || 0) & milestone)) return;
      state.seen[run] = (state.seen[run] || 0) | milestone;
      // Deterministic UUID also deduplicates retries or an older save/backup with the same run ID.
      const hex = run.slice(0, 24) + milestone.toString(16).padStart(8, '0');
      id = `${hex.slice(0, 8)}-${hex.slice(8, 12)}-${hex.slice(12, 16)}-${hex.slice(16, 20)}-${hex.slice(20)}`;
    }
    enqueue(event(name, {}, id));
    persist();
    flush();
  }
  function accrue() {
    const now = performance.now();
    if (startedAt !== null && run) state.totals[run] = (state.totals[run] || 0) + Math.max(0, now - startedAt);
    startedAt = enabled && gameActive && run && document.visibilityState === 'visible' && document.hasFocus() ? now : null;
  }
  function checkpoint(report = false) {
    accrue();
    if (!enabled || !session) return;
    if (run && state.totals[run] > 0) {
      const total = state.totals[run];
      state.checkpoint = event('session_duration', {active_seconds: Math.floor(total / 1000)});
      if (report || total - (state.reported[run] || 0) >= 60000) {
        enqueue(state.checkpoint);
        state.reported[run] = total;
      }
    }
    persist();
  }
  function recover() {
    try {
      const keys = Object.keys(localStorage).filter(name => name.startsWith(prefix) && name !== key() &&
        name !== consentKey).slice(0, 32);
      for (const oldKey of keys) {
        const raw = read('localStorage', oldKey), old = JSON.parse(raw);
        // A live tab refreshes its checkpoint every 10 seconds, including while hidden.
        if (!old || Date.now() - old.storedAt < 120000) continue;
        if (Date.now() - old.storedAt < 7 * 86400000) {
          for (const item of (Array.isArray(old.queue) ? old.queue : []).slice(-64))
            if (validEvent(item)) enqueue(item);
          if (validEvent(old.checkpoint)) enqueue(old.checkpoint);
        }
        persist();
        if (read('localStorage', oldKey) === raw) remove('localStorage', oldKey);
      }
    } catch (_) {}
  }
  function start() {
    session = read('sessionStorage', sessionKey);
    if (!/^[a-f0-9-]{36}$/i.test(session || '')) session = uuid();
    write('sessionStorage', sessionKey, session);
    try {
      const old = JSON.parse(read('localStorage', key()));
      if (old && Date.now() - old.storedAt < 7 * 86400000) {
        state = emptyState();
        state.queue = (Array.isArray(old.queue) ? old.queue : []).filter(validEvent).slice(-64);
        for (const field of ['totals', 'reported', 'seen'])
          for (const [id, value] of Object.entries(old[field] || {}).slice(-32))
            if (runPattern.test(id) && Number.isFinite(value) && value >= 0) state[field][id] = value;
        if (validEvent(old.checkpoint)) state.checkpoint = old.checkpoint;
        if (state.checkpoint) enqueue(state.checkpoint);
      }
    } catch (_) { state = emptyState(); }
    traffic = source();
    recover();
    lifecycle();
    accrue();
  }
  function lifecycle() {
    if (!enabled || !session) return;
    if (!pageSent) {
      const opened = event('page_opened'); opened.timestamp = pageAt;
      enqueue(opened); pageSent = true;
    }
    if (loaded && !loadedSent) { enqueue(event('game_loaded')); loadedSent = true; }
    if (failure && !failureSent) { enqueue(event('loading_failed', {stage: failure})); failureSent = true; }
    persist(); flush();
  }
  async function flush() {
    if (!enabled || !session || inFlight || !state.queue.length || Date.now() < retryAt) return;
    const batch = state.queue.slice(0, 8), controller = new AbortController();
    const flight = {controller, ids: new Set(batch.map(item => item.uuid))};
    inFlight = flight;
    const timeout = setTimeout(() => controller.abort(), 10000);
    try {
      const response = await fetch('https://eu.i.posthog.com/batch/', {
        method: 'POST', credentials: 'omit', referrerPolicy: 'no-referrer', keepalive: true,
        headers: {'Content-Type': 'application/json'}, signal: controller.signal,
        body: JSON.stringify({api_key: config.projectToken, batch})
      });
      if (!response.ok) throw new Error('analytics unavailable');
      if (enabled && inFlight === flight) {
        state.queue = state.queue.filter(item => !flight.ids.has(item.uuid));
        persist(); retryAt = 0;
      }
    } catch (_) { retryAt = Date.now() + 60000; }
    finally {
      clearTimeout(timeout);
      if (inFlight === flight) inFlight = null;
    }
  }
  function choose(value, saveChoice = true) {
    accrue();
    enabled = value === 'yes' && !forcedOff;
    choice = enabled ? 'yes' : 'no';
    if (saveChoice) write('localStorage', consentKey, choice);
    if (enabled) start();
    else {
      inFlight?.controller.abort(); inFlight = null;
      try { for (const name of Object.keys(localStorage))
        if (name.startsWith(prefix) && name !== consentKey) remove('localStorage', name); } catch (_) {}
      remove('sessionStorage', sessionKey);
      state = emptyState(); session = null; startedAt = null;
      pageSent = loadedSent = failureSent = false;
    }
    panel.hidden = true;
    document.getElementById('unity-canvas')?.focus();
  }

  const privacy = document.createElement('button');
  privacy.id = 'analytics-privacy'; privacy.type = 'button'; privacy.hidden = true;
  const panel = document.createElement('section');
  panel.id = 'analytics-consent'; panel.setAttribute('role', 'dialog');
  panel.setAttribute('aria-labelledby', 'analytics-title');
  panel.innerHTML = '<strong id="analytics-title"></strong><p id="analytics-description"></p>' +
    '<a id="analytics-policy" href="https://posthog.com/privacy" target="_blank" rel="noopener noreferrer"></a>' +
    '<div><button id="analytics-no" type="button"></button><button id="analytics-yes" type="button"></button></div>';
  document.body.append(privacy, panel);
  const labels = {
    en: ['Analytics', 'Help improve Flamey?',
      'Allow gameplay milestones, active play time, language, build and traffic source to be sent to PostHog (EU)? ' +
      'Uses random session/run IDs and browser storage, without recording your screen, automatic interaction tracking or location. ' +
      'Optional: play normally if you decline. Change your choice here anytime.',
      'PostHog privacy policy', 'Decline / turn off', 'Allow analytics'],
    ru: ['Аналитика', 'Помочь улучшить Flamey?',
      'Разрешить отправку этапов прохождения, активного времени игры, языка, версии и источника перехода в PostHog (ЕС)? ' +
      'Используются случайные ID сессии/прохождения и хранилище браузера, без записи экрана, автоматического сбора взаимодействий и геолокации. ' +
      'Можно отказаться и играть как обычно. Выбор можно изменить здесь в любой момент.',
      'Политика конфиденциальности PostHog', 'Отказаться / отключить', 'Разрешить аналитику'],
    zh: ['统计', '帮助改进 Flamey？',
      '是否允许把游戏里程碑、活跃游玩时长、语言、构建版本与流量来源发送到 PostHog（欧盟）？' +
      '仅使用随机会话/对局 ID 与浏览器存储，不会录屏、不会自动追踪交互行为、不收集位置信息。' +
      '这是可选项：拒绝后照常游玩。随时可以在这里更改选择。',
      'PostHog 隐私政策', '拒绝 / 关闭', '允许统计']
  };
  // Chinese build: the game's "en" slot holds Chinese and its "ru" slot holds English,
  // so the consent widget follows the slot the player picked.
  const zhBuild = window.FlameyZhBuild === true;
  function translate() {
    const uiLang = zhBuild ? (language === 'ru' ? 'en' : 'zh') : language;
    const text = labels[uiLang] || labels.en;
    privacy.textContent = text[0];
    ['analytics-title', 'analytics-description', 'analytics-policy', 'analytics-no', 'analytics-yes']
      .forEach((id, index) => { document.getElementById(id).textContent = text[index + 1]; });
    document.getElementById('analytics-yes').disabled = forcedOff;
    if (forcedOff) document.getElementById('analytics-description').textContent +=
      uiLang === 'ru' ? ' Сбор отключён настройкой приватности браузера.'
        : uiLang === 'zh' ? ' 你的浏览器隐私设置已禁用收集。'
        : ' Your browser privacy preference disables collection.';
  }
  privacy.onclick = () => { panel.hidden = !panel.hidden; };
  document.getElementById('analytics-no').onclick = () => choose('no');
  document.getElementById('analytics-yes').onclick = () => choose('yes');
  window.addEventListener('keydown', e => {
    if (panel.contains(e.target) || e.target === privacy) e.stopImmediatePropagation();
  }, true);
  window.addEventListener('flamey-analytics', e => {
    if (e.detail?.event === 'itch_page_clicked' || e.detail?.event === 'x_page_clicked') capture(e.detail.event);
  });
  window.addEventListener('storage', e => {
    if (e.key === consentKey && e.newValue !== 'yes') choose('no', false);
  });
  function visibility() { checkpoint(document.visibilityState !== 'visible' || !document.hasFocus()); accrue(); flush(); }
  document.addEventListener('visibilitychange', visibility);
  window.addEventListener('focus', visibility);
  window.addEventListener('blur', visibility);
  window.addEventListener('pagehide', () => { checkpoint(true); startedAt = null; flush(); });
  window.addEventListener('pageshow', () => { accrue(); });
  window.addEventListener('online', () => { retryAt = 0; flush(); });
  setInterval(() => { checkpoint(); if (enabled) { recover(); flush(); } }, 10000);
  window.FlameyAnalytics = {
    capture,
    context(id, lang) {
      if (id !== run) { checkpoint(true); startedAt = null; run = runPattern.test(id) ? id : ''; }
      language = lang === 'ru' ? 'ru' : 'en'; translate(); accrue();
    },
    active(value) { accrue(); gameActive = value; accrue(); },
    menu(value) { menuVisible = value; privacy.hidden = !menuVisible; },
    loaded() { loaded = true; lifecycle(); },
    failed(stage) { failure ||= ['loader_download', 'unity_initialization', 'timeout'].includes(stage) ? stage : 'unity_initialization'; lifecycle(); }
  };
  translate();
  panel.hidden = choice === 'yes' || choice === 'no' || forcedOff;
  if (enabled) start();
})();
