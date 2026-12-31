# Раз в 10 минут: держать в base.txt рабочий адрес помощника и заливать на GitHub Pages.
# Постоянный QR в книге (roman-yatsemirskyi.github.io/otvet/?k=…) всегда ведёт туда, где помощник сейчас.
# С 31.12.2026 основной — сервер Oracle (работает без ноутбука); туннель ноутбука — запасной, только если сервер не отвечает.
# nip.io, а не sslip.io: DNS части провайдеров (в т.ч. нашего) не знает sslip.io.
import re, subprocess, os, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__))
SERVER = 'https://79-76-54-106.nip.io'
LOG = 'D:/work/qr-helper/tunnel.log'          # сюда пишет туннель cloudflared
NW = 0x08000000                                # без мелькающих окон


def git(*a):
    return subprocess.run(['git', '-C', HERE, *a], capture_output=True, text=True, creationflags=NW, timeout=120)


def alive(url, tries=2):
    for _ in range(tries):
        try:
            if urllib.request.urlopen(url + '/', timeout=20).status == 200:
                return True
        except Exception:
            pass
    return False


def tunnel():
    try:
        urls = re.findall(r'https://[a-z0-9-]+\.trycloudflare\.com', open(LOG, encoding='utf-8', errors='ignore').read())
    except OSError:
        return None
    return urls[-1] if urls else None


f = os.path.join(HERE, 'base.txt')
old = open(f).read().strip()
if alive(SERVER):
    new = SERVER
else:
    t = tunnel()
    new = t if t and alive(t) else None
if new and new != old:
    open(f, 'w', newline='\n').write(new + '\n')
    git('-c', 'user.name=roman-yatsemirskyi', '-c', 'user.email=romanyatsemirskyi@users.noreply.github.com', 'commit', '-qam', 'новий адрес помічника')
    r = git('push', '-q')
    print('обновлено: ' + new if r.returncode == 0 else 'ошибка push: ' + r.stderr[-200:])
