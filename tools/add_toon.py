"""공유 페이지(/toon/)에 네컷 한 편을 추가하거나 바꾼다.

사용: python3 tools/add_toon.py "제목" [그림 4장이 있는 폴더] [--id 영문이름]
  폴더를 생략하면 ~/Downloads 에서 편집기가 저장한 가장 최근 '얌미_1컷~4컷.png' 를 씁니다.
  같은 --id 로 다시 실행하면 그 편을 덮어씁니다. 그다음 `vercel --prod --yes` 로 배포.
"""
import argparse, glob, json, os, re, subprocess, tempfile, unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / 'toon'
CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
HEAD = 'const EPISODES = '

def newest(folder, n):
    """맥 파일 이름은 자모가 풀려 있을 수 있어 NFC 로 맞춰 비교. '얌미_1컷 (2).png' 도 인정."""
    pat = re.compile(rf'(얌미_)?{n}컷( \(\d+\))?\.png')
    found = [p for p in Path(folder).expanduser().iterdir() if pat.fullmatch(unicodedata.normalize('NFC', p.name))]
    if not found:
        raise SystemExit(f'{folder} 에 {n}컷 PNG가 없어요.')
    return max(found, key=lambda p: p.stat().st_mtime)

def shot(html, size, out):
    with tempfile.TemporaryDirectory() as d:
        page, png = Path(d, 'p.html'), Path(d, 'p.png')
        page.write_text('<meta charset="utf-8">' + html, encoding='utf-8')
        subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--hide-scrollbars', f'--user-data-dir={d}/profile',
                        f'--window-size={size}', '--force-device-scale-factor=1', '--virtual-time-budget=8000',
                        f'--screenshot={png}', page.as_uri()], check=True, capture_output=True, timeout=90)
        jpg(png, out, 85)

def jpg(src, out, quality):
    subprocess.run(['sips', '-s', 'format', 'jpeg', '-s', 'formatOptions', str(quality), str(src), '--out', str(out)], check=True, capture_output=True)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('title')
    ap.add_argument('folder', nargs='?', default='~/Downloads')
    ap.add_argument('--id')
    a = ap.parse_args()
    text = (ROOT / 'list.js').read_text(encoding='utf-8')
    head, body = text.split(HEAD, 1)
    eps = json.loads(body.strip().rstrip(';'))
    ep_id = a.id or f'ep{len(eps) + 1}'
    if not re.fullmatch(r'[a-z0-9-]+', ep_id):
        raise SystemExit('--id 는 영문 소문자, 숫자, - 만 쓸 수 있어요.')
    sources = [newest(a.folder, n) for n in range(1, 5)]   # 4장이 다 있는지 먼저 확인

    out = ROOT / ep_id
    out.mkdir(exist_ok=True)
    for n, src in enumerate(sources, 1):
        jpg(src, out / f'{n}.jpg', 82)
        print(f'{n}컷: {src}')
    imgs = ''.join(f'<img src="{(out / f"{n}.jpg").as_uri()}">' for n in range(1, 5))
    title = a.title.replace('&', '&amp;').replace('<', '&lt;')
    shot('<style>body{margin:0;width:2160px;height:2280px;background:#fff;font-family:"Apple SD Gothic Neo"}div{display:grid;grid-template-columns:1068px 1068px;gap:24px}'
         'img{width:1068px;display:block}p{margin:0;height:120px;line-height:120px;text-align:center;font-size:44px;font-weight:700;color:#42281a}</style>'
         f'<div>{imgs}</div><p>얌픽에서 메뉴 고르기 · dinner-pick-three.vercel.app · 그림: AI(Gemini)</p>', '2160,2280', out / 'all.jpg')
    shot('<style>body{margin:0;width:1200px;height:630px;overflow:hidden;background:#fdf1ec;font-family:"Apple SD Gothic Neo";color:#1b2333;display:flex;align-items:center}'
         'section{width:570px;padding-left:44px;box-sizing:border-box}h1{font-size:62px;line-height:1.25;margin:0 0 18px;word-break:keep-all}p{font-size:30px;margin:0;color:#b84a17;font-weight:800}'
         'div{display:grid;grid-template-columns:300px 300px;gap:8px}img{width:300px;display:block;border-radius:12px}</style>'
         f'<section><h1>{title}</h1><p>얌미 네컷 · 얌픽</p></section><div>{imgs}</div>', '1200,630', ROOT / 'og.jpg')

    old = next((e for e in eps if e['id'] == ep_id), None)
    ep = {'id': ep_id, 'title': a.title, 'alts': old['alts'] if old and old['title'] == a.title else [f'{a.title} {n}컷' for n in range(1, 5)]}
    if old and 'hook' in old:
        ep['hook'] = old['hook']
    eps = [ep if e['id'] == ep_id else e for e in eps] if old else eps + [ep]
    (ROOT / 'list.js').write_text(head + HEAD + json.dumps(eps, ensure_ascii=False, indent=2) + ';\n', encoding='utf-8')
    print(f'완료: /toon/#{ep_id}  (전체 {len(eps)}편)')

if __name__ == '__main__':
    main()
