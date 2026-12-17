import sys,re,json,subprocess
sys.path.insert(0,'.')
from ytsearch import get,initdata,walk,txt
res=[]
for cid in sys.argv[1:]:
    h=get(f'https://www.youtube.com/channel/{cid}/videos?hl=ja&gl=JP')
    d=initdata(h)
    if not d: print('NG',cid,file=sys.stderr); continue
    name=next(walk(d,'channelMetadataRenderer'),{}).get('title')
    sm=re.search(r'チャンネル登録者数 ([^、"]+)、([\d,]+) 本の動画',h)
    subs,nv=(sm.group(1),sm.group(2)) if sm else ('?','?')
    meta=' | '.join(t.get('content','') for t in walk(d,'text') if isinstance(t,dict) and 'content' in t)[:300]
    vids=[]
    for v in walk(d,'videoRenderer'):
        vids.append((txt(v.get('title')),txt(v.get('viewCountText')),txt(v.get('publishedTimeText')),txt(v.get('lengthText'))))
    for v in walk(d,'lockupViewModel'):
        md=v.get('metadata',{}).get('lockupMetadataViewModel',{})
        t=md.get('title',{}).get('content','')
        rows=[p.get('text',{}).get('content','') for r in md.get('metadata',{}).get('contentMetadataViewModel',{}).get('metadataRows',[]) for p in r.get('metadataParts',[])]
        vids.append((t,)+tuple(rows)+(v.get('contentId',''),))
    res.append({'cid':cid,'name':name,'subs':subs,'nvid':nv,'meta':meta,'vids':vids[:30]})
print(json.dumps(res,ensure_ascii=False))
