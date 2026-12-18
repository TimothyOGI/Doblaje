const { app, BrowserWindow, ipcMain, dialog, shell, session } = require('electron');
const fs = require('fs/promises');
const path = require('path');

const kind = async p => { try { return (await fs.stat(p)).isDirectory() ? 'dir' : 'file'; } catch { return null; } };

// Proyecto de ejemplo (la cantata): se copia a Documentos la primera vez y cuando falta su proyecto.json.
// Las tomas ya grabadas en esa carpeta no se tocan.
ipcMain.handle('fs:defaultDir', async () => {
  const p = path.join(app.getPath('documents'), 'Estudio de doblaje - Cantata');
  const src = path.join(app.isPackaged ? process.resourcesPath : __dirname, 'proyectos', 'cantata');
  await fs.mkdir(p, { recursive: true });
  if ((await kind(path.join(p, 'proyecto.json'))) !== 'file') await fs.cp(src, p, { recursive: true, force: true });
  return p;
});
ipcMain.handle('fs:arg', () => { const a = process.argv.find(x => x.startsWith('--proyecto=')); return a ? path.resolve(a.slice(11)) : null; });
ipcMain.handle('fs:pick', async (e, start) => {
  const r = await dialog.showOpenDialog(BrowserWindow.fromWebContents(e.sender), {
    title: 'Carpeta del proyecto (la que tiene proyecto.json)', defaultPath: start || undefined,
    properties: ['openDirectory', 'createDirectory'] });
  return r.canceled ? null : r.filePaths[0];
});
ipcMain.handle('fs:join', (e, a, b) => path.join(a, path.basename(b)));
ipcMain.handle('fs:kind', (e, p) => kind(p));
ipcMain.handle('fs:mkdir', (e, p) => fs.mkdir(p, { recursive: true }));
ipcMain.handle('fs:list', async (e, p) =>
  (await fs.readdir(p, { withFileTypes: true })).map(d => ({ name: d.name, dir: d.isDirectory(), path: path.join(p, d.name) })));
ipcMain.handle('fs:read', (e, p) => fs.readFile(p));
ipcMain.handle('fs:write', (e, p, data) => fs.writeFile(p, Buffer.from(data.buffer, data.byteOffset, data.byteLength)));
ipcMain.handle('fs:remove', async (e, p) => ((await kind(p)) === 'dir' ? fs.rmdir(p) : fs.unlink(p)));
ipcMain.handle('fs:url', (e, p) => require('url').pathToFileURL(p).href);
// Une el audio doblado con el video del proyecto (sin recomprimir la imagen) o, si no hay video,
// arma uno con las ilustraciones en sus tiempos. Usa el ffmpeg que viene con la app.
const ffmpeg = () => app.isPackaged ? path.join(process.resourcesPath, 'ffmpeg', 'ffmpeg.exe') : 'ffmpeg';
ipcMain.handle('fs:video', async (e, o) => {
  let lista = null;
  try {
    const args = ['-y', '-hide_banner', '-loglevel', 'error'];
    if (o.video) args.push('-i', o.video, '-i', o.audio, '-map', '0:v:0', '-map', '1:a:0', '-c:v', 'copy');
    else {
      if (!o.cues || !o.cues.length) throw new Error('el proyecto no tiene video ni ilustraciones');
      const f = p => "file '" + p.replace(/\\/g, '/').replace(/'/g, "'\\''") + "'";
      const lineas = [];
      o.cues.forEach(([img, t], k) => {
        const hasta = k + 1 < o.cues.length ? o.cues[k + 1][1] : o.dur;
        lineas.push(f(img), 'duration ' + Math.max(0.04, hasta - (k ? t : 0)).toFixed(3));
      });
      lineas.push(f(o.cues[o.cues.length - 1][0]));
      lista = o.salida + '.lista.txt';
      await fs.writeFile(lista, lineas.join('\n') + '\n');
      args.push('-f', 'concat', '-safe', '0', '-i', lista, '-i', o.audio, '-map', '0:v:0', '-map', '1:a:0',
        '-vf', 'scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2,fps=25,format=yuv420p',
        '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-t', String(o.dur));
    }
    args.push('-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', o.salida);
    await new Promise((res, rej) => require('child_process').execFile(ffmpeg(), args, { maxBuffer: 1 << 24, windowsHide: true },
      (err, so, se) => err ? rej(new Error(err.code === 'ENOENT' ? 'no se encontró ffmpeg' : (se || err.message).trim().split('\n').slice(-2).join(' '))) : res()));
    return { ok: true };
  } catch (err) { return { ok: false, error: err.message }; }
  finally { if (lista) fs.unlink(lista).catch(() => {}); }
});
ipcMain.handle('fs:show', (e, p) => shell.openPath(p));

app.whenReady().then(() => {
  // solo se permite el micrófono y elegir la salida de audio
  session.defaultSession.setPermissionRequestHandler((wc, perm, cb) => cb(['media', 'speaker-selection'].includes(perm)));
  session.defaultSession.setPermissionCheckHandler((wc, perm) => ['media', 'speaker-selection'].includes(perm));
  const win = new BrowserWindow({
    width: 1400, height: 900, minWidth: 980, minHeight: 620, backgroundColor: '#14161a', autoHideMenuBar: true,
    title: 'Estudio de doblaje',
    webPreferences: { preload: path.join(__dirname, 'preload.js'), contextIsolation: true, nodeIntegration: false, autoplayPolicy: 'no-user-gesture-required' }
  });
  win.setMenu(null);
  win.webContents.setWindowOpenHandler(() => ({ action: 'deny' }));
  win.loadFile(path.join(__dirname, 'app', 'index.html'));
});
app.on('window-all-closed', () => app.quit());
