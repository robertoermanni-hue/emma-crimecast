const { webkit, devices } = require('playwright');
(async () => {
  const br = await webkit.launch();
  for (const nome of ['Indagini', 'Elisa True Crime', 'Mente Criminale']) {
    const c = await br.newContext({ ...devices['iPhone 14'] }), p = await c.newPage();
    const log = async tag => console.log('DIAG', nome, tag, JSON.stringify(await p.evaluate(() => ({ t: Math.round(au.currentTime * 10) / 10, d: Math.round(au.duration || 0), rs: au.readyState, paused: au.paused, seeking: au.seeking, err: au.error && au.error.code, pos: cur ? S.pos[cur.e.u] : S.last && S.pos[S.last.u], seek: au.seekable.length ? Math.round(au.seekable.end(0)) : 0, host: au.currentSrc.split('/')[2] }))));
    try {
      await p.goto('https://robertoermanni-hue.github.io/emma-crimecast/'); await p.waitForSelector('[data-open]');
      await p.locator('[data-tab=all]').click();
      await p.locator('[data-open]').filter({ hasText: nome }).first().click(); await p.waitForSelector('[data-play]');
      await p.locator('[data-order]').click(); await p.locator('[data-play]').nth(1).click(); await p.waitForTimeout(8000);
      await p.evaluate(() => { au.currentTime = 120 }); await p.waitForTimeout(8000); await log('dopo-salto');
      await p.locator('#pp').click(); await log('pausa');
      await p.reload(); await p.waitForSelector('.hero'); await p.waitForTimeout(2500);
      await p.locator('.hero').click();
      for (const s of [2, 8, 20]) { await p.waitForTimeout(s * 1000); await log('ripresa+' + s); }
    } catch (e) { console.log('DIAG', nome, 'errore', e.message.split('\n')[0]); }
    await c.close();
  }
  await br.close();
})();
