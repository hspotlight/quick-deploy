import json,re,urllib.parse
cells=json.load(open('cells.json'))
res=json.load(open('resolved.json')); scr=json.load(open('scraped.json'))
times={c['row']:c['value'][:5] for c in cells if c['col']==1 and re.match(r'\d\d:\d\d',c['value'])}
day_names={c['col']:c['value'].strip() for c in cells if c['row']==1 and c['col']>1}
date_disp=["22 พ.ย.","23 พ.ย.","24 พ.ย.","25 พ.ย.","26 พ.ย.","27 พ.ย.","28 พ.ย."]  # displayed values from sheet row 2
name2link={}
for c in cells:
    if c['link']: name2link.setdefault(c['value'].strip(),c['link'])
def coords(url):
    m=re.findall(r'!3d(-?[\d.]+)!4d(-?[\d.]+)',url)
    return [float(m[-1][0]),float(m[-1][1])] if m else None
def kind(t):
    tl=t.lower()
    if re.match(r'^(out|drive|back|walk|to )',tl): return 'travel'
    return 'activity'
def tomin(s): h,m=s.split(':'); return int(h)*60+int(m)
days=[]
notes=[]
for i,col in enumerate(range(2,9)):
    items=[]
    for c in sorted([c for c in cells if c['col']==col and c['row']>2],key=lambda x:x['row']):
        text=c['value'].strip(); t=times[c['row']]
        m=re.match(r'^(\d{1,2}:\d\d)\s+(.*)$',text)
        if m: t=m.group(1).zfill(5); text=m.group(2).strip()
        if items and items[-1]['text']==text and not c['link']:
            items[-1]['rows'].append(c['row']); items[-1]['repeat']=True; continue
        it=dict(time=t,text=text,rows=[c['row']],cell=c['cell'])
        link=c['link']; inferred=False
        if not link and text in name2link: link=name2link[text]; inferred=True
        if link:
            it['kind']='place'; it['link']=link; it['linkFromOtherCell']=inferred
            it['gmapsName']=scr[link].get('h1')
            it['coords']=coords(res[link]); it['img']='assets/'+link.rsplit('/',1)[1]+'.jpg'
        else:
            it['kind']=kind(text)
            if text.lower()=='rikuto':
                it['kind']='place'; it['link']='https://www.google.com/maps/search/?api=1&query='+urllib.parse.quote(text+' Chiang Mai')
                it['coords']=None; it['img']=None; it['linkFromOtherCell']=False
                notes.append(f'{day_names[col]} {t} rikuto: no link in sheet, Nominatim found nothing -> no pin, no image')
            if text=='Night Bazaar':
                it['kind']='place'; it['link']='https://www.google.com/maps/search/?api=1&query='+urllib.parse.quote('Night Bazaar Chiang Mai')
                it['coords']=[18.7867043,99.0007492]; it['coordSource']='Nominatim (OSM)'
                it['img']='assets/night-bazaar-commons.jpg'; it['imgCredit']='Wikimedia Commons: CHIANG MAI NIGHT BAZAAR THAILAND FEB 2012 (6869571256).jpg'
                it['linkFromOtherCell']=False
        items.append(it)
    for j,it in enumerate(items):
        st=tomin(it['time'])
        if it.get('repeat'): en=tomin(times[it['rows'][-1]])+30
        elif j+1<len(items): en=tomin(items[j+1]['time'])
        else: en=st+30
        if en<=st: en=st+15
        it['start']=st; it['end']=en
        if it.get('repeat'): it['endLabel']='%02d:%02d'%(en//60,en%60)
    days.append(dict(idx=i+1,dow=day_names[col],date=date_disp[i],items=items))
json.dump(dict(title='yipeng trip - 22 - 28 Nov',sheetUrl='https://docs.google.com/spreadsheets/d/1FoFcDzb90dFxXOFXzoJ7bhpbqY4C0OQFCg5xcyhwu-w/edit',days=days),open('data.json','w'),ensure_ascii=False,indent=1)
for d in days:
    print(d['idx'],d['dow'],d['date'],len(d['items']),'items',sum(1 for x in d['items'] if x['kind']=='place'),'places')
    for x in d['items']: print('   ',x['time'],x['kind'][:3],x['text'][:50],x.get('coords'),'(link from other cell)' if x.get('linkFromOtherCell') else '')
print(notes)
