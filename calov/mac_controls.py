"""Small explicit macOS allowlist; never executes model-generated commands."""
import re
import subprocess
import sys

APPS={'finder':'com.apple.finder','safari':'com.apple.Safari','calendar':'com.apple.iCal','notes':'com.apple.Notes','calculator':'com.apple.calculator'}

def handle(text):
    command=text.casefold().strip().rstrip('.!?')
    app=re.fullmatch(r'open (finder|safari|calendar|notes|calculator)',command)
    volume=re.fullmatch(r'(?:set )?(?:speaker )?volume (?:to )?(\d{1,3})(?: percent|%)?',command)
    script=None
    if volume:
        level=int(volume[1])
        if level>100:return {'action':'clarify','reply':'Choose a volume between zero and one hundred.'}
        script=f'set volume output volume {level}'
        reply=f'Speaker volume set to {level} percent.'
    elif command in ('mute speakers','unmute speakers'):
        script='set volume output muted '+('true' if command=='mute speakers' else 'false')
        reply='Speakers muted.' if command=='mute speakers' else 'Speakers unmuted.'
    elif command in ('what is my speaker volume',"what's my speaker volume"):
        script='get volume settings';reply=None
    elif app:reply=f'Opened {app[1].title()}.'
    else:return None
    if sys.platform!='darwin':return {'action':'mac_unavailable','reply':'These controls require macOS.'}
    try:
        result=subprocess.run(['/usr/bin/open','-b',APPS[app[1]]] if app else ['/usr/bin/osascript','-e',script],capture_output=True,text=True,timeout=5,check=True)
        return {'action':'mac_control','reply':reply or 'Speaker settings: '+result.stdout.strip()[:300]}
    except (OSError,subprocess.SubprocessError):
        return {'action':'mac_error','reply':'macOS could not complete that control. Check local permissions.'}
