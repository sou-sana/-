import sys,re,json,urllib.parse,subprocess
def get(url):
    return subprocess.run(['curl','-sS','-L','-A','Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120','-H','Accept-Language: ja-JP','-b','CONSENT=YES+1',url],capture_output=True,text=True).stdout
def initdata(h):
    m=re.search(r'var ytInitialData = (\{.*?\});\s*</script>',h,re.S)
    return json.loads(m.group(1)) if m else None
def walk(o,key):
    if isinstance(o,dict):
        for k,v in o.items():
            if k==key: yield v
            yield from walk(v,key)
    elif isinstance(o,list):
        for v in o: yield from walk(v,key)
def txt(x):
    if not x: return ''
    if 'simpleText' in x: return x['simpleText']
    return ''.join(r.get('text','') for r in x.get('runs',[]))
if __name__=="__main__":
  out=[]
  for q in sys.argv[1:]:
      h=get('https://www.youtube.com/results?search_query='+urllib.parse.quote(q)+'&hl=ja&gl=JP')
      d=initdata(h)
      if not d: print('NO DATA',q,len(h),file=sys.stderr); continue
      for v in walk(d,'videoRenderer'):
          ch=v.get('ownerText',{}).get('runs',[{}])[0]
          out.append({'q':q,'title':txt(v.get('title')),'views':txt(v.get('viewCountText')),'pub':txt(v.get('publishedTimeText')),'len':txt(v.get('lengthText')),
            'ch':ch.get('text'),'chid':ch.get('navigationEndpoint',{}).get('browseEndpoint',{}).get('browseId')})
  json.dump(out,open(sys.stdout.fileno(),'w'),ensure_ascii=False)
  