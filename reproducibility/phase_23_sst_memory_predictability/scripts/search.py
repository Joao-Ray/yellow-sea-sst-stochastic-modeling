import urllib.request as u, urllib.parse as p,json,csv,time
queries=['Yellow Sea Bohai SST prediction','sea surface temperature anomaly persistence ocean memory','Yellow Sea cold water mass stratification','stochastic climate models ocean mixed layer','黄渤海 海表温度 预测','Yellow Sea sea surface temperature seasonal variation','Yellow Sea ocean forecast']
with open('literature/LITERATURE_MATRIX.csv','w') as f:
 w=csv.writer(f);w.writerow('query authors year title journal DOI level'.split())
 for i,q in enumerate(queries):
  for j in range(3):
   try:
    url='https://api.crossref.org/works?query.bibliographic='+p.quote(q)+'&rows=10'+('&filter=issn:1672-5182' if i>=5 else '')
    for a in json.load(u.urlopen(url,timeout=18))['message']['items']:
     w.writerow([q,' | '.join(b.get('family','')+' '+b.get('given','') for b in a.get('author',[])),a.get('published',a['created'])['date-parts'][0][0],a.get('title',[''])[0],a.get('container-title',[''])[0],a['DOI'],'metadata'])
    f.flush();break
   except Exception as e:print(q,e);time.sleep(3)
