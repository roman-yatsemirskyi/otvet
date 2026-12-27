# Раз в 10 минут: если адрес помощника (туннель) сменился — записать новый в base.txt и залить на GitHub Pages.
# Постоянный QR в книге (roman-yatsemirskyi.github.io/otvet/?k=…) всегда ведёт туда, где помощник сейчас.
import re, subprocess, os, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__))
LOG = 'D:/work/qr-helper/tunnel.log'          # сюда пишет туннель cloudflared
NW = 0x08000000                                # без мелькающих окон
def git(*a): return subprocess.run(['git', '-C', HERE, *a], capture_output=True, text=True, creationflags=NW, timeout=120)
urls = re.findall(r'https://[a-z0-9-]+\.trycloudflare\.com', open(LOG, encoding='utf-8', errors='ignore').read())
if urls:
    new = urls[-1]; f = os.path.join(HERE, 'base.txt'); old = open(f).read().strip()
    alive = False
    try: alive = urllib.request.urlopen(new + '/', timeout=15).status == 200
    except Exception: pass
    if new != old and alive:
        open(f, 'w', newline='\n').write(new + '\n')
        git('-c', 'user.name=roman-yatsemirskyi', '-c', 'user.email=romanyatsemirskyi@users.noreply.github.com', 'commit', '-qam', 'новий адрес помічника')
        r = git('push', '-q')
        print('обновлено' if r.returncode == 0 else 'ошибка push: ' + r.stderr[-200:])
