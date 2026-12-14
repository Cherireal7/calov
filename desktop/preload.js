const {contextBridge,ipcRenderer}=require('electron');
contextBridge.exposeInMainWorld('calovDesktop',{
 chooseAudioFile:kind=>ipcRenderer.invoke('audio-source',kind),
 reconnect:()=>ipcRenderer.invoke('reconnect-service'),
 approve:()=>ipcRenderer.invoke('approve-critical'),
 shutdown:()=>ipcRenderer.invoke('shutdown-calov'),
 microphonePermission:()=>ipcRenderer.invoke('microphone-permission'),
 onResume:callback=>{const listener=()=>callback();ipcRenderer.on('system-resumed',listener);return()=>ipcRenderer.removeListener('system-resumed',listener);},
 onShortcut:callback=>{const listener=()=>callback();ipcRenderer.on('voice-shortcut',listener);return()=>ipcRenderer.removeListener('voice-shortcut',listener);}
});
