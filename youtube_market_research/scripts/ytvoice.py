import sys,re,json,csv,time
sys.path.insert(0,'.')
from ytsearch import get,initdata,walk
def num(s):
    s=s.replace('回視聴','').replace(',','').strip()
    m=re.match(r'([\d.]+)\s*(万|億)?',s)
    if not m: return None
    v=float(m.group(1)); return int(v*(10000 if m.group(2)=='万' else 1e8 if m.group(2) else 1))
rows=list(csv.DictReader(open(sys.argv[1])))
out=[]
for r in rows:
    cid=r['URL'].rsplit('/',1)[1]
    h=get(f'https://www.youtube.com/channel/{cid}/videos?hl=ja&gl=JP'); d=initdata(h)
    if not d: print('NG',cid,file=sys.stderr); continue
    meta=next(walk(d,'channelMetadataRenderer'),{})
    sm=re.search(r'チャンネル登録者数 ([^、"]+)、([\d,]+) 本の動画',h)
    vids=[]
    for v in walk(d,'lockupViewModel'):
        md=v.get('metadata',{}).get('lockupMetadataViewModel',{})
        parts=[p.get('text',{}).get('content','') for rr in md.get('metadata',{}).get('contentMetadataViewModel',{}).get('metadataRows',[]) for p in rr.get('metadataParts',[])]
        views=next((num(p) for p in parts if re.match(r'^[\d.]+\s*(万|億)?(回視聴)?$',p)),None)
        age=next((p for p in parts if '前' in p),'')
        # duration
        dur=''
        for b in walk(v,'thumbnailBadgeViewModel'):
            dur=b.get('text',dur)
        vids.append({'id':v.get('contentId'),'title':md.get('title',{}).get('content',''),'views':views,'age':age,'dur':dur})
    vids=[v for v in vids if v['id']][:30]
    vs=sorted(x['views'] for x in vids[:10] if x['views'])
    med=vs[len(vs)//2] if vs else 0
    best=max(vids,key=lambda x:x['views'] or 0) if vids else None
    out.append({'cid':cid,'name':meta.get('title'),'desc':meta.get('description',''),'subs':sm.group(1) if sm else '?','nvid':sm.group(2) if sm else '?','med10':med,'best':best,'latest':vids[0] if vids else None,'handle':meta.get('vanityChannelUrl','')})
    time.sleep(1)
json.dump(out,open(sys.argv[2] if len(sys.argv)>2 else 'voice.json','w'),ensure_ascii=False,indent=1)
print(len(out))
