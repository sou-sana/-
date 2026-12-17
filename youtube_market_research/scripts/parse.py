import re,glob,json,html
out={}
for f in sorted(glob.glob('pages/p*.html')):
    h=open(f).read()
    for m in re.finditer(r'<li class="project_list[^"]*"[^>]*>\s*<a href="/project/detail/(\d+)">(.*?)</li>',h,re.S):
        pid,b=m.group(1),m.group(2)
        if pid in out: continue
        t=lambda r: (lambda x: html.unescape(re.sub(r'<[^>]+>','',x.group(1))).strip() if x else '')(re.search(r,b,re.S))
        stats=re.findall(r'<span>(売上/月|利益/月)</span>.*?project_list_stat_body">(.*?)</div>\s*</div>',b,re.S)
        sd={}
        for k,v in stats:
            vals=re.findall(r'[\d,]{2,}|不明',re.sub(r'&#0165;|<[^>]+>',' ',v))
            sd[k]=vals
        r={'id':pid,'date':t(r'calendar-alt[^<]*</i><span>([^<]*)'),
           'views':t(r'fa-eye mr-1"></i>\s*<span>([^<]*)'),
           'title':t(r'<h3>(.*?)</h3>'),
           'price':t(r'project_list_price_item[^"]*">([^<]*)'),
           'sales':sd.get('売上/月'),'profit':sd.get('利益/月'),
           'subs':t(r'stat_icon_follower.*?project_list_stat_value">([^<]*)'),
           'tags':[html.unescape(x).strip() for x in re.findall(r'project_list_tag_item">([^<]*)',b)],
           'summary':t(r'project_list_summary_list">.*?<p[^>]*>(.*?)</p>'),
           'neg':t(r'request-count">.*?<span class="bold[^"]*">([^<]*)'),
           'fav':t(r':favorites-count="(\d+)"'),
           'status':'成約' if '成約済' in b else ''}
        out[pid]=r
json.dump(list(out.values()),open('list.json','w'),ensure_ascii=False,indent=1)
print(len(out))
