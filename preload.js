const { contextBridge, ipcRenderer } = require('electron');
const call = name => (...a) => ipcRenderer.invoke('fs:' + name, ...a);
contextBridge.exposeInMainWorld('nativeFS', Object.fromEntries(
  ['defaultDir', 'pick', 'join', 'kind', 'mkdir', 'list', 'read', 'write', 'remove', 'show', 'url', 'arg', 'video'].map(n => [n, call(n)])));
