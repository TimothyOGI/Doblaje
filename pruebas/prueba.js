// Prueba de humo: abre la app con micrófono simulado, graba dos tomas, revisa, descarta y exporta.
// Uso: npm run prueba   (necesita xvfb y playwright disponibles)
const { _electron } = require('playwright');
const fs = require('fs'), path = require('path'), os = require('os');
(async () => {
  const home = fs.mkdtempSync(path.join(os.tmpdir(), 'estudio-'));
  const raiz = path.join(__dirname, '..');
  const app = await _electron.launch({
    executablePath: path.join(raiz, 'node_modules/electron/dist/electron'),
    args: [raiz, '--no-sandbox', '--use-fake-device-for-media-stream', '--use-fake-ui-for-media-stream', ...(process.argv[2] ? ['--proyecto=' + process.argv[2]] : [])],
    env: { ...process.env, HOME: home } });
  const p = await app.firstWindow();
  const errores = [];
  p.on('pageerror', e => errores.push(e.message));
  await p.waitForTimeout(3000);
  const ok = (c, m) => { console.log((c ? 'OK   ' : 'FALLA ') + m); if (!c) process.exitCode = 1; };
  const st = await p.evaluate(() => ({ dir: root && root.path, mic: !!mic, partes: DATA.length, pers: Object.keys(QUIEN), titulo: P && P.titulo, video: !!N().video }));
  console.log(st);
  ok(st.partes > 0 && st.mic, 'abre el proyecto y el micrófono');
  await p.evaluate(() => { const b = document.querySelectorAll('#chips .chip'); if (!proj.mio.length) b[Math.min(1, b.length - 1)].click(); });
  await p.waitForTimeout(300);
  const linea = await p.evaluate(() => { const i = N().lineas.findIndex(esMia); ponerFoco(i, false); const l = N().lineas[i]; return { i, id: l.id, espera: (Math.min(ROLL, l.t0) + l.t1 - l.t0 + POST + 1.5) * 1000 }; });
  for (let k = 0; k < 2; k++) { await p.keyboard.press('Enter'); await p.waitForTimeout(linea.espera); }
  ok(await p.evaluate(id => (T[id] || []).length === 2 && proj.sel[id] === 2, linea.id), 'graba dos tomas de la línea ' + linea.id);
  // una toma grabada muy bajito (40 dB menos) debe subir a un nivel de diálogo sin saturar
  const niv = await p.evaluate(id => { const tk = T[id][0], d = tk.buf.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] *= 0.01; tk.niv = 0;
    const g = nivel(tk); let pico = 0; for (const x of d) pico = Math.max(pico, Math.abs(x) * g); tk.niv = 0; for (let i = 0; i < d.length; i++) d[i] *= 100; return { g, pico }; }, linea.id);
  ok(niv.g > 5 && niv.pico <= 0.9, 'nivela una toma baja (×' + niv.g.toFixed(1) + ', pico ' + niv.pico.toFixed(2) + ')');
  await p.keyboard.press('1'); await p.waitForTimeout(1200);
  ok(await p.evaluate(id => playing === 'rev' && proj.sel[id] === 1, linea.id), 'tecla 1: elige la toma 1 y la reproduce en contexto');
  if (st.video) ok(await p.evaluate(() => !$('vid').paused && Math.abs($('vid').currentTime - pos()) < 0.4), 'el video sigue a la pista');
  await p.keyboard.press('Space');
  await p.click('.ln[data-i="' + linea.i + '"] .tk .x'); await p.waitForTimeout(500);
  await p.click('#expBtn'); await p.waitForFunction(() => !exportando && /exportado|No se pudo/.test($('toast').textContent), null, { timeout: 60000 });
  ok(/exportado/.test(await p.textContent('#toast')), 'exporta el audio');
  await app.evaluate(({ shell }) => { shell.openPath = async () => ''; });      // que la prueba no abra el explorador de archivos
  await p.click('#expVidBtn'); await p.waitForFunction(() => !exportando && /Video listo|No se pudo/.test($('toast').textContent), null, { timeout: 180000 });
  const tv = await p.textContent('#toast'); ok(/Video listo/.test(tv), 'exporta el video' + (/Video listo/.test(tv) ? '' : ': ' + tv));
  await p.screenshot({ path: path.join(home, 'pantalla.png') });
  await p.reload(); await p.waitForTimeout(3000);
  ok(await p.evaluate(id => (T[id] || []).length === 1, linea.id), 'al reabrir encuentra las tomas en disco');
  ok(!errores.length, 'sin errores de página' + (errores.length ? ': ' + errores.join(' | ') : ''));
  const dir = st.dir; await app.close();
  console.log('carpeta:', dir);
  const walk = (d, pre = '') => fs.readdirSync(d, { withFileTypes: true }).forEach(e => { if (/^(audio|img|video)$/.test(e.name)) return; console.log(pre + e.name + (e.isDirectory() ? '/' : ' ' + fs.statSync(path.join(d, e.name)).size)); if (e.isDirectory()) walk(path.join(d, e.name), pre + '  '); });
  walk(dir); console.log('captura:', path.join(home, 'pantalla.png'));
})();
