import json, numpy as np, soundfile as sf, re, sys
d = json.load(open('vo/timing.json'))
def gaps(s, sr, thr=0.012, mind=0.07):
    hop = int(sr*0.01); e = np.array([np.sqrt((s[i:i+hop]**2).mean()) for i in range(0, len(s)-hop, hop)])
    q = e < thr; out=[]; i=0
    while i < len(q):
        if q[i]:
            j=i
            while j<len(q) and q[j]: j+=1
            if (j-i)*0.01 >= mind and i>0 and j<len(q): out.append((round(i*0.01,2), round(j*0.01,2)))
            i=j
        else: i+=1
    return out
for i in map(int, sys.argv[1:]):
    p = d['paras'][i]; s, sr = sf.read(p['wav'])
    print(i, p['start'], p['dur'], p['text'])
    print('   gaps(local):', gaps(s, sr))
    print('   puncts:', re.findall(r'[,.:?]', p['text']))
