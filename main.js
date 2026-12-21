const { app, BrowserWindow, Tray, Menu, nativeImage } = require('electron');
const { spawn } = require('child_process');
const path = require('path');
let backend, tray, mainWindow, quitting = false;
function createWindow() {
  if (mainWindow && !mainWindow.isDestroyed()) { mainWindow.show(); mainWindow.focus(); return; }
  mainWindow = new BrowserWindow({ width: 980, height: 720, minWidth: 720, minHeight: 560,
    backgroundColor: '#090d16', title: 'NEXUS — Personal Assistant',
    webPreferences: { contextIsolation: true, nodeIntegration: false } });
  mainWindow.loadFile(path.join(__dirname, 'src', 'index.html'));
  mainWindow.on('close', e => { if (!quitting) { e.preventDefault(); mainWindow.hide(); } });
}
app.whenReady().then(() => {
  app.setLoginItemSettings({ openAtLogin: true, path: process.execPath });
  const icon = nativeImage.createFromDataURL('data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAABAAAAAQCAYAAAAf8/9hAAAAI0lEQVQ4T2NkoBAwUqifYdQAqv///z8jMDAw/P///wMTAwMAAAB3AQIh5pQKAAAAAElFTkSuQmCC');
  tray = new Tray(icon); tray.setToolTip('NEXUS Personal Assistant');
  tray.setContextMenu(Menu.buildFromTemplate([{ label: 'Open NEXUS', click: createWindow }, { type: 'separator' }, { label: 'Quit NEXUS', click: () => { quitting = true; app.quit(); } }]));
  tray.on('double-click', createWindow);
  backend = spawn('python', [path.join(__dirname, 'src', 'server.py')], { windowsHide: true, stdio: 'ignore' });
  setTimeout(createWindow, 800);
  app.on('activate', () => { if (!BrowserWindow.getAllWindows().length) createWindow(); else createWindow(); });
});
app.on('before-quit', () => { quitting = true; if (backend) backend.kill(); });
