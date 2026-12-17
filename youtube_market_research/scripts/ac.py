import json,re,sys,time,urllib.parse,subprocess
def ac(q):
    u='https://www.google.com/complete/search?client=youtube&ds=yt&hl=ja&gl=jp&q='+urllib.parse.quote(q)
    t=subprocess.run(['curl','-sS','-A','Mozilla/5.0',u],capture_output=True,text=True).stdout
    m=re.search(r'\((.*)\)\s*$',t.strip(),re.S)
    try: return [x[0] for x in json.loads(m.group(1))[1]]
    except Exception: return []
pre=['50代 ','60代 ','70代 ','定年後 ','老後 ','還暦 ','シニア ','60代 女性 ','60代 男性 ','一人暮らし 60代 ']
kana='あいうえおかきくけこさしすせそたちつてとなにぬねのはひふへほまみむめもやゆよらりるれろわ'
out={}
for p in pre:
    s=set(ac(p))
    for k in kana: s|=set(ac(p+k)); time.sleep(0.15)
    out[p]=sorted(s)
    print(p,len(s),file=sys.stderr)
json.dump(out,open('life/ac.json','w'),ensure_ascii=False,indent=0)
