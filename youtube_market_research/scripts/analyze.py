import json,re,statistics as st,csv
d=json.load(open('list.json'))
G=[('切り抜き',r'切り抜き'),('BGM・音楽',r'BGM|ジャズ|ユーロビート|シンセウェイブ|ボサノバ|ケルト'),
('朗読・スカッと・漫画ドラマ',r'朗読|スカッと|恋漫画|ドラマ|漫画（|AI漫画'),
('2ch系',r'2ch|２ch|2ちゃん|修羅場|ヒトコワ|人怖'),
('海外の反応・日本賞賛',r'海外の反応|日本賞賛|日本称賛|海外視点|海外バズ|海外ショート'),
('スマホ・年金・お金(シニア実用)',r'スマホ|年金|給付金|お金|金融|マネー|確率検証|生活防衛'),
('健康',r'健康|食事'),
('スポーツ',r'野球|サッカー|スポーツ|相撲|ゴルフ|MLB|阪神|競輪|Mリーグ'),
('歴史・軍事・地政学',r'歴史|日本軍|地政学|軍事|皇室|国際情勢|江戸|技術×経済'),
('住宅・3D図解',r'住宅・建築|3Dシミュレーション'),('ゲーム・アニメ',r'ゲーム|アニメ(?!ーション)|マンガ|GTA|パズドラ|フロム'),
('政治・時事',r'政治|時事|ニュース'),
('雑学・心理・科学',r'雑学|心理|科学|宇宙|数学|データ分析|脳トレ|クイズ|動物|教養'),
('占い・スピ',r'占い|スピ|開運|金運|心理テスト'),]
def genre(x):
    s=x['title']+x['summary'][:80]
    for g,r in G:
        if re.search(r,s): return g
    return 'その他'
for x in d:
    x['genre']=genre(x); s=x['title']+x['summary']
    x['stop']=bool(re.search(r'収益化(が)?停止中|収益化停止中|訳あり|警告あり|ストライク|再利用',s)) and '停止やガイドライン違反はありません' not in s
    x['short']=bool(re.search(r'ショート',x['title'])) 
    x['outsource']='全て外注運営（引継ぎ可能）' in x['tags']
    x['ai']=bool(re.search(r'AI|Claude|ChatGPT|自動化|Codex|Suno',s))
    x['mult']=round(x['price_n']/x['profit_n'],1) if x['profit_n'] else None
    x['senior']=bool(re.search(r'シニア|中高年|55歳|65歳|45歳|50代|40代以上|年配',s))
by={}
for x in d: by.setdefault(x['genre'],[]).append(x)
print('genre|件数|利益10万+件|最高月利益|中央値価格|停止/訳あり|AI言及')
for g,l in sorted(by.items(),key=lambda kv:-len(kv[1])):
    p=[x['profit_n'] for x in l if x['profit_n']]
    print(g,len(l),sum(1 for v in p if v>=100000),max(p) if p else '-',int(st.median([x['price_n'] for x in l])),sum(x['stop'] for x in l),sum(x['ai'] for x in l))
top=sorted([x for x in d if x['profit_n']],key=lambda x:-x['profit_n'])
print('\nTOP30 by 直近月利益:')
for x in top[:30]: print(x['profit_n'],x['subs_n'],x['price_n'],x['mult'],x['genre'],'外注' if x['outsource'] else '','senior' if x['senior'] else '',x['title'][:60])
# profit per sub (efficiency) with subs < 20000 and profit>=100k
print('\n小規模高収益(登録<2万,利益>=10万):')
for x in top:
    if x['profit_n']>=100000 and x['subs_n'] and x['subs_n']<20000: print(x['profit_n'],x['subs_n'],x['genre'],x['title'][:60])
hi=[x for x in d if (x['profit_n'] or 0)>=100000]
print('\n利益10万+ :',len(hi),'うちシニア/中高年',sum(x['senior'] for x in hi),'うちAI',sum(x['ai'] for x in hi),'うち外注',sum(x['outsource'] for x in hi),'うちショート題',sum(x['short'] for x in hi))
print('全体: シニア',sum(x['senior'] for x in d),'ショート題',sum(x['short'] for x in d),'停止/訳あり',sum(x['stop'] for x in d))
ms=[x['mult'] for x in d if x['mult'] and x['profit_n']>=50000]; print('倍率中央値(利益5万+)',st.median(ms))
with open('rakko_youtube_2026-12-16.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['id','掲載日','ジャンル','タイトル','価格','直近月利益','平均月利益','登録者','シニア','AI','全外注','停止/訳あり','交渉数','URL'])
    for x in d: w.writerow([x['id'],x['date'],x['genre'],x['title'],x['price_n'],x['profit_n'],x['profit_avg'],x['subs_n'],int(x['senior']),int(x['ai']),int(x['outsource']),int(x['stop']),x['neg'],'https://rakkoma.com/project/detail/'+x['id']])
json.dump(d,open('list2.json','w'),ensure_ascii=False)
