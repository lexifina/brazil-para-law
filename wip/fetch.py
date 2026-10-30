"""Private (not published). Fetches pages and PDFs of the Assembleia Legislativa do Pará (ALEPA).

    python -X utf8 fetch.py <url> [...]          # fetch each url (cached), print status and cache path
    python -X utf8 fetch.py --lc                 # every Lei Complementar PDF listed in .cache/lc-index.json

One process, one request at a time, >= 3 s between requests (no Crawl-delay is set: robots.txt answers 404 on both
hosts). Cache: .cache/raw/<sha256(url)> (+ .hdr), .cache/requests.jsonl. Stops on 403, 429, 5xx or a challenge page.
"""
import hashlib, json, os, subprocess, sys, time
from pathlib import Path

import psutil

psutil.Process().nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
HERE = Path(__file__).resolve().parent
CACHE = HERE / '.cache'
RAW = CACHE / 'raw'
RAW.mkdir(parents=True, exist_ok=True)
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36'
_last = [0.0]


def path(url):
    return RAW / hashlib.sha256(url.encode()).hexdigest()


def load_wait():
    log = Path(os.environ['LOCALAPPDATA']) / 'gitlaw-cpu.log'
    while True:
        try:
            last = log.read_text(encoding='utf-8', errors='replace').strip().splitlines()[-1]
            v = dict(x.split('=') for x in last.split()[1:])
            if int(v['cpu5']) <= 92 and int(v['ram']) <= 85:
                return
        except Exception:
            return
        time.sleep(60)


def get(url, delay=3.0, need_pdf=False):
    p = path(url)
    if p.exists():
        return p.read_bytes()
    load_wait()
    w = delay - (time.time() - _last[0])
    if w > 0:
        time.sleep(w)
    r = subprocess.run(['curl', '-sS', '-m', '180', '-A', UA, '-D', str(p) + '.hdr', '-o', str(p) + '.tmp',
                        '-w', '%{http_code}', url], capture_output=True)
    _last[0] = time.time()
    code = r.stdout.decode().strip()
    with open(CACHE / 'requests.jsonl', 'a', encoding='utf-8') as f:
        f.write(json.dumps({'url': url, 'status': code, 'at': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}) + '\n')
    if code in ('403', '429') or code.startswith('5'):
        raise SystemExit(f'{url}: HTTP {code}, stopping this host')
    if code != '200':
        print(url, code, flush=True)
        return None
    b = Path(str(p) + '.tmp').read_bytes()
    low = b[:3000].lower()
    if b'captcha' in low or b'cf-challenge' in low or b'just a moment' in low:
        raise SystemExit(f'{url}: challenge page, stopping')
    if need_pdf and not b.startswith(b'%PDF'):
        print(url, 'not a PDF', b[:80], flush=True)
        return None
    os.replace(str(p) + '.tmp', p)
    return b


BASE = 'https://bancodeleis.alepa.pa.gov.br/'


def index():
    """The Banco de Leis listing of Leis Complementares (tipo=4), every page -> .cache/lc-index.json."""
    import html, re
    rows, p, last = [], 1, 1
    while p <= last:
        url = f'{BASE}index.php?tipo=4' + (f'&p={p}' if p > 1 else '')
        s = get(url).decode('utf-8', 'replace')
        last = max([last] + [int(x) for x in re.findall(r'\?tipo=4&amp;p=(\d+)', s)])
        for tr in re.findall(r'(?s)<tr>(.*?)</tr>', s):
            m = re.search(r'td-num">Nº\s*([\w.]+)<small>(\d{4})</small>', tr)
            if not m:
                continue
            pdf = re.search(r'href="(arquivos/[^"]+\.pdf)"', tr, re.I)
            em = re.search(r'td-ementa-txt" title="([^"]*)"', tr)
            rows.append({'numero': m.group(1), 'ano': m.group(2), 'ementa': html.unescape(em.group(1)) if em else '',
                         'pdf': BASE + pdf.group(1) if pdf else None})
        p += 1
    (CACHE / 'lc-index.json').write_text(json.dumps(rows, ensure_ascii=False, indent=0), encoding='utf-8')
    print(len(rows), 'listed', sum(1 for r in rows if r['pdf']), 'with a PDF', flush=True)


def main():
    if sys.argv[1:] == ['--lc']:
        index()
        idx = [a for a in json.loads((CACHE / 'lc-index.json').read_text(encoding='utf-8')) if a['pdf']]
        for n, a in enumerate(idx):
            if not path(a['pdf']).exists():
                get(a['pdf'], need_pdf=True)
            if n % 20 == 0:
                print(n, a['pdf'], flush=True)
        print('done', flush=True)
        return
    for u in sys.argv[1:]:
        b = get(u)
        print(u, 'ok' if b is not None else 'none', len(b or b''), path(u), flush=True)


if __name__ == '__main__':
    main()
