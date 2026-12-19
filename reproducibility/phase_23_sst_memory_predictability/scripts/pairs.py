from base import *
d=pd.read_csv(root/'pred/daily.csv.gz',parse_dates=['date'])
z=d.query("region=='Basin' and h==7 and model in ['AP','AR7']").copy()
z['e2']=(z.obs-z.forecast)**2
r=z.groupby([z.date.dt.year,'model']).e2.mean().unstack()**.5
r['gain']=100*(1-r.AR7/r.AP);print(r.round(3));r.to_csv('results/paired.csv')
print((r.gain>0).sum())
