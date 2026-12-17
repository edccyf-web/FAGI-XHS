const os = require('node:os');
const path = require('node:path');

const site = 'https://www.xiaohongshu.com';
const id = '[0-9a-f]{24}';
const profilePath = new RegExp('^/user/profile/(' + id + ')/?$','i');
const notePath = new RegExp('^/(?:(?:explore|discovery/item)/|user/profile/' + id + '/)(' + id + ')/?$','i');
const publicHosts = new Set(['xiaohongshu.com', 'www.xiaohongshu.com']);
const inputHosts = new Set([...publicHosts, 'xhslink.com', 'www.xhslink.com']);
const loginScreen = /扫码登录|扫码或手机|手机(?:号|验证码)登录/;
const loginText = /^(?:登录(?:小红书|查看|\/注册)?|立即登录|去登录|登录后查看(?:全部)?|log in|sign in)$/i;

function safeUrl(value, hosts = inputHosts) {
  try {
    const url = new URL(value);
    if (url.protocol === 'https:' && !url.port && !url.username && !url.password && hosts.has(url.hostname)) return url;
  } catch {}
  return null;
}

function noteId(value) {
  const url = safeUrl(value, publicHosts);
  return url?.pathname.match(notePath)?.[1];
}

// 内部接口只作为候选证据。仅输出与当前页面笔记 ID 一致的公开互动字段。
function metrics(payload, visibleIds) {
  const matches = new Map();
  const remaining = [payload];
  for (let n = 0; n < 2500 && remaining.length; n++) {
    const item = remaining.pop();
    if (!item || typeof item !== 'object') continue;
    const key = item.noteId ?? item.note_id ?? item.id;
    const counts = item.interactInfo ?? item.interact_info;
    if (visibleIds.has(key) && counts && typeof counts === 'object') {
      const record = {};
      for (const [label, variants] of Object.entries({
        liked: ['likedCount', 'liked_count'], saved: ['collectedCount', 'collected_count'],
        commented: ['commentCount', 'comment_count'], shared: ['shareCount', 'share_count']
      })) {
        const raw = counts[variants[0]] ?? counts[variants[1]];
        if ((typeof raw === 'number' && Number.isSafeInteger(raw) && raw >= 0) ||
            (typeof raw === 'string' && /^\d+(?:[.,]\d+)?(?:[万千wWkK]|\+)?$/.test(raw))) record[label] = raw;
      }
      if (Object.keys(record).length) matches.set(key, record);
    }
    for (const child of Object.values(item)) {
      if (child && typeof child === 'object') remaining.push(child);
    }
  }
  return matches;
}

async function snapshot(page, limit) {
  const data = await page.evaluate(() => {
    const visible = el => el.getClientRects().length && getComputedStyle(el).visibility !== 'hidden';
    const text = (selector, max) => [...document.querySelectorAll(selector)].find(visible)?.innerText?.trim().slice(0, max) ?? '';
    return {
      title: document.title,
      profile: text('.user-info, .user-info-container, .user-name', 1800),
      detail: text('#noteContainer, .note-detail-mask, .note-content, .note-scroller', 4500),
      links: [...document.querySelectorAll('a[href]')].filter(visible).map(a => ({
        url: a.href,
        text: (a.closest('section.note-item, .note-item') ?? a).innerText?.trim().slice(0, 300) ?? ''
      })),
      login: [...document.querySelectorAll('button, a, [role="button"], [id="login-btn"], [class*="login-btn"]')]
        .filter(visible).map(el => el.innerText?.trim()).filter(Boolean).slice(0, 100),
      bodyStart: document.body?.innerText?.trim().slice(0, 1100) ?? ''
    };
  });
  const cards = new Map();
  for (const row of data.links) {
    const key = noteId(row.url);
    const previous = cards.get(key);
    if (key && (previous ? !previous.text && row.text : cards.size < limit)) cards.set(key, row);
  }
  return { ...data, links: [...cards].slice(0, limit).map(([noteId, row]) => ({ noteId, ...row })) };
}

function state(url, data, status, useLoginHint = false) {
  const parsed = safeUrl(url, publicHosts);
  if (!parsed) return 'unavailable';
  const pathname = parsed.pathname;
  if (status === 403 || status === 429 || /安全验证|访问过于频繁|操作频繁|verify you are human/i.test(data.bodyStart)) return 'blocked';
  if (status === 401 || /\/login(?:\/|$)/i.test(pathname) ||
      /扫码登录|手机(?:号|验证码)登录|登录后查看(?:全部)?/i.test(data.bodyStart)) return 'login_required';
  if (notePath.test(pathname) && data.detail) return 'ok';
  if (profilePath.test(pathname) && (data.profile || data.links.length)) return 'ok';
  if (useLoginHint && data.login.some(label => loginText.test(label))) return 'login_required';
  return 'unavailable';
}

async function observe(page, url, limit, scrolls, deadline) {
  const pending = [];
  const bodies = [];
  const onResponse = response => {
    const address = response.url();
    let host;
    try { host = new URL(address).hostname; } catch { return; }
    if (!(host === 'xiaohongshu.com' || host.endsWith('.xiaohongshu.com')) ||
        !address.startsWith('https:') || !response.ok() ||
        !['fetch', 'xhr'].includes(response.request().resourceType()) ||
        !response.headers()['content-type']?.includes('json') || pending.length >= 20) return;
    pending.push(response.json().then(body => { bodies.push(body); }).catch(() => {}));
  };
  page.on('response', onResponse); // 必须早于导航。监听自然产生的响应，不另发请求。
  const timeout = () => Math.max(1, Math.min(8000, deadline - Date.now()));
  try {
    const response = await page.goto(url, { waitUntil: 'domcontentloaded', timeout: timeout() });
    if (!safeUrl(page.url(), publicHosts)) return { status: 'unavailable' };
    let data = await snapshot(page, limit);
    let access = state(page.url(), data, response?.status());
    if (access === 'unavailable') {
      await page.locator('.user-info, .user-info-container, .user-name, #noteContainer, .note-content, a[href*="/explore/"]')
        .first().waitFor({ state: 'visible', timeout: Math.min(2200, timeout()) }).catch(() => {});
      data = await snapshot(page, limit);
      access = state(page.url(), data, response?.status(), true);
    }
    for (let i = 0; access === 'ok' && profilePath.test(new URL(page.url()).pathname) &&
         data.links.length < limit && i < scrolls && deadline - Date.now() > 1000; i++) {
      const last = data.links.at(-1)?.url;
      await page.mouse.wheel(0, 1500);
      if (last) {
        await page.waitForFunction(href => [...document.querySelectorAll('a[href*="/explore/"],a[href*="/discovery/item/"]')]
          .at(-1)?.href !== href, last, { timeout: Math.min(950, timeout()) }).catch(() => {});
      }
      const next = await snapshot(page, limit);
      access = state(page.url(), next, response?.status());
      const oldIds = new Set(data.links.map(row => row.noteId));
      const added = next.links.some(row => !oldIds.has(row.noteId));
      data = { ...next, links: [...new Map([...data.links, ...next.links].map(row => [row.noteId, row])).values()].slice(0, limit) };
      if (!added) break;
    }
    const addr = safeUrl(page.url(), publicHosts);
    const finalUrl = addr ? addr.origin + addr.pathname : null;
    if (access !== 'ok') return { status: access, url: finalUrl };
    const detailId = noteId(page.url());
    const visibleIds = new Set(detailId ? [detailId] : data.links.map(row => row.noteId));
    let timer;
    if (pending.length) {
      await Promise.race([
        Promise.all(pending),
        new Promise(resolve => { timer = setTimeout(resolve, Math.min(timeout(), 500)); })
      ]);
      clearTimeout(timer);
    }
    const candidates = Object.fromEntries(bodies.flatMap(body => [...metrics(body, visibleIds)]));
    return {
      status: 'ok', url: finalUrl, observedAt: new Date().toISOString(), title: data.title,
      profile: data.profile, notes: detailId ? [] : data.links, detailId, detail: data.detail,
      pageResponseCandidates: candidates
    };
  } catch (error) {
    if (error.name !== 'TimeoutError' && !page.isClosed()) throw error;
    return { status: page.isClosed() ? 'browser_closed' : 'timeout' };
  } finally {
    page.off('response', onResponse);
  }
}

async function openLogin(page) {
  await page.bringToFront();
  const form = page.getByText(loginScreen).first();
  if (await form.isVisible()) return true;
  const button = page.getByText(loginText, { exact: true });
  for (const element of await button.all()) {
    if (await element.isVisible()) {
      await element.click({ timeout: 2000 }).catch(() => {});
      break;
    }
  }
  return form.waitFor({ state: 'visible', timeout: 1800 }).then(() => true, () => false);
}

async function main() {
  const [mode, budget, ...inputs] = process.argv.slice(2);
  const limits = { quick: { notes: 12, scrolls: 2, urls: 9, seconds: 90 }, deep: { notes: 30, scrolls: 5, urls: 30, seconds: 240 } };
  const limit = Object.hasOwn(limits, mode) ? limits[mode] : null;
  const seconds = Number(budget);
  const urls = [...new Set(inputs)];
  if (!limit || !Number.isInteger(seconds) || seconds < 1 || seconds > limit.seconds ||
      !urls.length || urls.length > limit.urls || urls.some(url => !safeUrl(url))) {
    throw new Error('用法: node scripts/collect.cjs quick|deep 剩余采集秒数 小红书URL [小红书URL …]');
  }
  let chromium;
  try { ({ chromium } = require('playwright')); } catch {
    console.log(JSON.stringify({ status: 'browser_unavailable', reason: 'playwright_missing' }));
    process.exitCode = 2;
    return;
  }
  const profile = path.join(os.homedir(), '.fagi', 'xiaohongshu-browser');
  const deadline = Date.now() + seconds * 1000;
  let context;
  try {
    context = await chromium.launchPersistentContext(profile, {
      headless: false, timeout: Math.min(8000, seconds * 1000), handleSIGINT: false, handleSIGTERM: false
    });
  } catch (error) {
    const message = String(error.message);
    const reason = /ProcessSingleton|profile.*in use|user data directory.*already/i.test(message) ? 'profile_in_use' :
      /executable doesn't exist/i.test(message) ? 'browser_missing' : 'visible_browser_launch_failed';
    console.log(JSON.stringify({ status: 'browser_unavailable', reason }));
    process.exitCode = 2;
    return;
  }
  try {
    function emit(result) {
      console.log(JSON.stringify(result));
    }
    const page = context.pages()[0] ?? await context.newPage();
    for (const [index, url] of urls.entries()) {
      if (Date.now() >= deadline || page.isClosed()) {
        emit({ index, status: page.isClosed() ? 'browser_closed' : 'budget_exhausted' });
        break;
      }
      const result = await observe(page, url, limit.notes, limit.scrolls, deadline);
      emit({ index, ...result });
      if (result.status === 'login_required') {
        // 给用户一个真实、可操作的窗口。接手结束后由 Agent 用同一配置重跑未完成链接。
        if (page.isClosed()) break;
        const loginFormVisible = await openLogin(page).catch(() => false);
        emit({ status: 'login_window_ready', index, loginFormVisible });
        // 登录期间不导航、不刷接口。用户完成后由 Agent 结束本次会话并续跑。
        await new Promise(resolve => {
          const timer = setTimeout(resolve, 90000);
          context.once('close', () => { clearTimeout(timer); resolve(); });
          process.once('SIGINT', () => { clearTimeout(timer); resolve(); });
          process.once('SIGTERM', () => { clearTimeout(timer); resolve(); });
        });
        break;
      }
      if (['blocked', 'browser_closed'].includes(result.status)) break;
    }
  } finally {
    await context.close().catch(() => {});
  }
}

if (require.main === module) {
  main().catch(error => {
    // 保留调试所需的错误类别，避免把访问链接或浏览器凭证混入输出。
    console.log(JSON.stringify({ status: 'collector_error', reason: error.name }));
    process.exitCode = 1;
  });
}

module.exports = { metrics, observe, openLogin };
