// Uses synthetic pages and a temporary browser profile. It makes no live site requests.
const assert = require('node:assert/strict');
const fs = require('node:fs/promises');
const os = require('node:os');
const path = require('node:path');
const { chromium } = require('playwright');
const { observe, openLogin } = require('../scripts/collect.cjs');

(async () => {
  const dir = await fs.mkdtemp(path.join(os.tmpdir(), 'fagi-browser-test-'));
  const id = 'a'.repeat(24);
  const unrelated = 'b'.repeat(24);
  const profile = 'https://www.xiaohongshu.com/user/profile/' + 'c'.repeat(24);
  const note = 'https://www.xiaohongshu.com/explore/' + id;
  let browser;
  async function launch() {
    browser = await chromium.launchPersistentContext(dir, { headless: false, timeout: 10000 });
    await browser.route('**/*', route => {
      const url = route.request().url();
      if (url.endsWith('/fixture-response')) {
        return route.fulfill({ json: [
          { note_id: id, interact_info: { liked_count: '1.2万' } },
          { note_id: unrelated, interact_info: { liked_count: '9999' } }
        ] });
      }
      if (url === profile || url === note) {
        return route.fulfill({ contentType: 'text/html; charset=utf-8', body: '<body><script>' +
          'document.body.innerHTML = document.cookie.includes("fixture=loggedin") ? ' +
          JSON.stringify(url === profile ?
            '<div class="user-info">示例账号</div><a href="' + note + '">示例笔记</a><a href="' + note + '"></a>' :
            '<div id="noteContainer">详情正文</div>') +
          ' : \'<button id="login-btn">登录</button><div id="qr" hidden>扫码登录</div>\';' +
          'document.querySelector("#login-btn")?.addEventListener("click", () => document.querySelector("#qr").hidden = false);' +
          'if (document.cookie.includes("fixture=loggedin")) {const x = new XMLHttpRequest();x.open("GET","/fixture-response",false);x.send();}' +
          '</script></body>' });
      }
      if (url === profile + '?blocked') return route.fulfill({ status: 429, body: '访问过于频繁' });
      return route.abort();
    });
    return browser.pages()[0];
  }
  try {
    let page = await launch();
    const collect = url => observe(page, url, 12, 0, Date.now() + 6000);
    assert.equal((await collect(profile)).status, 'login_required');
    assert.equal(await openLogin(page), true);
    assert.equal(await page.locator('#qr').isVisible(), true);
    await page.evaluate(() => { document.cookie = 'fixture=loggedin; Max-Age=3600; Path=/'; });
    await browser.close();
    page = await launch();
    const data = await collect(profile);
    assert.equal(data.status, 'ok');
    assert.equal(data.notes.length, 1);
    assert.equal(data.notes[0].noteId, id);
    assert.deepEqual(data.pageResponseCandidates, { [id]: { liked: '1.2万' } });
    assert.equal((await collect(note)).detail, '详情正文');
    assert.equal((await collect(profile + '?blocked')).status, 'blocked');
    console.log('PASS: 可见登录入口、跨启动会话复用、列表去重、自然响应与笔记ID关联、详情与429停止');
  } finally {
    await browser?.close();
    await fs.rm(dir, { recursive: true, force: true });
  }
})().catch(error => { console.error(error); process.exitCode = 1; });
