import csv,urllib.request as u,urllib.parse as p,json,time,datetime
queries=['ocean data assimilation','forecast verification observation uncertainty','partial identification measurement error','robust statistics Gaussian testing convex hypotheses','sequential hypothesis testing Gaussian adaptive experiments','best arm identification correlated observations','correlated observation errors','persistent measurement uncertainty','optimal experimental design discrimination','oceanographic metrology thermometer calibration','adaptive Gaussian sensing likelihood ratio Brownian information time','Yellow Sea cold water mass tidal fronts']
with open('search.csv','w') as f:
 w=csv.writer(f);w.writerow(['query','rank','title','doi','date_utc'])
 for q in queries:
  for j in range(3):
   try:
    data=json.load(u.urlopen('https://api.crossref.org/works?query.title='+p.quote(q)+'&rows=8',timeout=12))
    for i,x in enumerate(data['message']['items']):w.writerow([q,i+1,x.get('title',[''])[0],x['DOI'],datetime.date.today()])
    f.flush();break
   except Exception as e:print(q,e);time.sleep(1)
