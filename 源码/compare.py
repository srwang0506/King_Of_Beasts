from pathlib import Path
import numpy as np,json,csv
s=json.load(open('../show.json'))
alt={1:2,2:4,7:10,11:14,16:20,17:22,29:32,36:40}
rows=[];z=0
for k,v in alt.items():
 p=Path('ingest/hz')/('%02d'%k)
 m=json.load(p.with_suffix('.json').open())
 image=np.memmap(p.with_suffix('.rgb'),dtype='u1',mode='r',shape=(m['frames'],54,96,3));z+=len(image)
 for t in range(m['length']):
    a=image[round(t*m['fps']):round((t+1)*m['fps'])]
    if not len(a):continue
    L=a[:,15:30,28:62].mean((0,1,2));U=a[:,10:16,36:64].mean((0,1,2));B=a[:,30:44,28:62].mean((0,1,2))
    rgb=lambda col:'#%02X%02X%02X'%tuple(col.round().astype(int))
    rows.append([v,s[v-1]['title'],m['part'],t,len(a),rgb(U),rgb(L),rgb(B),m['src']+'&t='+str(t)])
 del image
with open('副机位测色.csv','w',encoding='utf-8-sig') as fp:
 w=csv.writer(fp)
 w.writerow(['洛阳段号','节目','杭州对应片段','该视频内秒','覆盖帧数','高位区域均色','中部均色','低位区域均色','杭州机位来源'])
 w.writerows(rows)
print(z,sum(q[4] for q in rows))
assert z==sum(q[4] for q in rows)

