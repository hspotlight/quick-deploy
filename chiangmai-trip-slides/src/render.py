import json,sys
data=json.load(open('data.json'))
only=sys.argv[1] if len(sys.argv)>1 else None
if only: data['days']=[d for d in data['days'] if str(d['idx']) in only.split(',')]
for d in data['days']:
    for it in d['items']:
        for k in ('rows','cell','repeat'): it.pop(k,None)
t=open('template.html').read()
js=json.dumps(data,ensure_ascii=False).replace('</','<\\/')
out=t.replace('__DATA__',js).replace('__TITLE__',data['title'])
open(sys.argv[2] if len(sys.argv)>2 else '../index.html','w').write(out)
print('ok',len(out))
