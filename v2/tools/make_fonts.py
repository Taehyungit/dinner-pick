"""간판 글꼴을 쓰는 글자만 남겨 fonts/ 에 저장. 메뉴를 바꾸면 다시 실행.
사용: python3 tools/make_fonts.py <@fontsource 폴더>   (필요: pip install fonttools brotli)"""
import re,sys,glob,os
from fontTools import subset
from fontTools.ttLib import TTFont
D={'Gasoek':('gasoek-one','gasoek'),'BlackHan':('black-han-sans','blackhan'),'SongM':('song-myung','songmyung'),'Dokdo':('east-sea-dokdo','dokdo'),'Bagel':('bagel-fat-one','bagel'),'DoHyeon':('do-hyeon','dohyeon'),'Yeon':('yeon-sung','yeonsung'),'Gugi':('gugi','gugi')}
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));h=open(root+'/index.html').read()
names=[x.lstrip('.!').split(':')[0] for t in re.findall(r"^ '[^']+':'([^']+)'",h[h.index('const MENU={'):h.index('const POOL=')],re.M) for x in t.split(',')]
fonts=list(dict.fromkeys(re.findall(r"\['#\w+','#\w+','(\w+)'\]",h)));use={}
for n in names: use.setdefault(fonts[sum(map(ord,n))%len(fonts)],set()).update(n)
print(len(names),'개 메뉴')
os.makedirs(root+'/fonts',exist_ok=True)
for k,(pkg,out) in D.items():
    f=TTFont(glob.glob(f'{sys.argv[1]}/{pkg}/files/*korean-400-normal.woff2')[0]);miss=[c for c in use[k] if ord(c) not in f.getBestCmap()]
    if miss: print(k,'없는 글자',miss)
    s=subset.Subsetter(subset.Options());s.populate(text=''.join(use[k]));s.subset(f);f.flavor='woff2';f.save(f'{root}/fonts/{out}.woff2');print(out,len(use[k]),os.path.getsize(f'{root}/fonts/{out}.woff2'))
