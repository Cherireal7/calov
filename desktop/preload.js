const {contextBridge,ipcRenderer}=require('electron');
contextBridge.exposeInMainWorld('calovDesktop',{
 shutdown:()=>ipcRenderer.invoke('shutdown-calov'),
 microphonePermission:()=>ipcRenderer.invoke('microphone-permission'),
 onShortcut:callback=>{const listener=()=>callback();ipcRenderer.on('voice-shortcut',listener);return()=>ipcRenderer.removeListener('voice-shortcut',listener);}
});
