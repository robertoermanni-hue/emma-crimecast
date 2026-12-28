// Motore di Safari (WebKit), schermo da iPhone, sito e audio veri.
const { webkit, devices } = require('playwright');
const URL_ = 'https://robertoermanni-hue.github.io/emma-crimecast/';
const NOMI = ['Sky Crime Podcast', 'Elisa True Crime', 'Indagini', 'Demoni Urbani', 'Mente Criminale', 'Dentro il caso'];
(async () => {
  for (let i = 0; i < 40; i++) { // aspetta che la nuova versione sia pubblicata
    if ((await (await fetch(URL_ + '?' + Date.now())).text()).includes('tryT')) break;
    await new Promise(r => setTimeout(r, 15000));
  }
  const br = await webkit.launch();
  for (const nome of NOMI) {
    const c = await br.newContext({ ...devices['iPhone 14'] }), p = await c.newPage(), errs = [], out = { nome };
    p.on('pageerror', e => errs.push(e.message));
    const playing = async () => { const a = await p.evaluate(() => au.currentTime); await p.waitForTimeout(3000); return (await p.evaluate(() => au.currentTime)) - a > 1.5; };
    try {
      await p.goto(URL_); await p.waitForSelector('[data-open]');
      out.copertine = await p.evaluate(async () => { const i = document.querySelector('#view img'); i.loading = 'eager'; try { await i.decode(); return true } catch (e) { return false } });
      await p.locator('[data-tab=all]').click();
      await p.locator('[data-open]').filter({ hasText: nome }).first().click(); await p.waitForSelector('[data-play]');
      await p.locator('[data-order]').click();
      await p.locator('[data-play]').nth(1).click(); await p.waitForTimeout(8000);
      out.suona = await playing();
      await p.evaluate(() => { au.currentTime = 120 }); await p.waitForTimeout(8000);
      out.salto = await p.evaluate(() => au.currentTime > 119);
      await p.locator('#pp').click(); await p.reload(); await p.waitForSelector('.hero'); await p.waitForTimeout(2500);
      await p.locator('.hero').click(); await p.waitForTimeout(20000);
      console.log('DIAGR', nome, JSON.stringify(await p.evaluate(() => ({ t: au.currentTime, d: au.duration, rs: au.readyState, paused: au.paused, pos: S.pos[S.last.u], host: au.currentSrc.split('/')[2], err: au.error && au.error.code }))));
      out.riprende = await p.evaluate(() => au.currentTime > 115 && !au.paused);
      const prima = await p.locator('#tit').textContent();
      await p.evaluate(() => { au.currentTime = au.duration - 2 }); await p.waitForTimeout(15000);
      out.successiva = (await p.locator('#tit').textContent()) !== prima && await playing();
    } catch (e) { out.errore = e.message.split('\n')[0]; }
    out.js = errs; console.log('SAFARI ' + JSON.stringify(out)); await c.close();
  }
  await br.close();
})();
