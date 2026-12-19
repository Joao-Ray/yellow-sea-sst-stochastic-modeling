import pandas as pd
a=pd.read_csv('results/skills.csv')
rows=[]
for key,g in a[a.model!='climate'].groupby(['region','season','model']):
 g=g.sort_values('h')
 for z in [.4,.5,.6]:
  fail=g[g.ACC<z];first=fail.h.min()
  rows.append([*key,z,first,g[g.h<first].h.max() if len(fail) else 30,len(fail)==0,any((g.h>first)&(g.ACC>=z))])
pd.DataFrame(rows,columns='region season model ACC_cut first_below last_pass_before_drop censored recross'.split()).to_csv('results/horizon.csv',index=False)
