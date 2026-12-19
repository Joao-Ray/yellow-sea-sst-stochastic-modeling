from bounds import *
rng=np.random.default_rng(220726)
N=20000
rows=[]
for case in 'iid weak strong negative varying student missing fault reference law_miss depth_miss budget'.split():
 for theta,bias in [(.1,.2),(1.1,0),(-1.1,.2)]:
  r=dict(iid=0,strong=.10,weak=.005,law_miss=.08).get(case,.01)
  assumed=.01
  z=lambda:rng.standard_normal(N)
  shared=z();U=.5*z()
  def tape(n,channel):
   noise=rng.standard_normal((n,N))
   if case=='student':noise=rng.standard_t(3,(n,N))/np.sqrt(3)
   load=np.sqrt(r)*np.ones((n,1))
   if case=='varying':load*=np.cos(np.arange(n)[:,None]/4)
   if case=='negative' and channel=='C':load*=-1
   x=noise*np.sqrt(1-load**2)+load*shared
   if case=='missing':x[rng.random(x.shape)<.01]=np.nan
   if case=='fault':x[9:,:N//10]=np.nan
   if case=='reference' and channel=='C':x+=.35
   if case=='depth_miss' and channel!='C':x+=.2
   return x
  O=theta+bias+U+tape(35,'O');C=bias+U+tape(35,'C');J=theta+np.sqrt(2)*tape(35,'D')
  for budget in [35,70,87.5]:
   def record(method,d,c,cover,ci,cap):
    tie=abs(theta)<=.1
    values=[(d!=0) if tie else (d==-np.sign(theta)),(d==np.sign(theta))&~np.full(N,tie),d==0,c,cover,ci]
    rows.append([case,theta,r,budget,method,cap,c.max(),*sum(([x.mean(),x.std(ddof=1)/np.sqrt(N)] for x in values),[])])
   d=np.zeros(N);paid=np.full(N,3.);u=48/35*(O[:3].mean(0)-.1)
   K=min(27,int((budget-3)/2.5))
   ci=np.ones(N,bool)
   for k in range(K+1):
    if k:
     active=(d==0)&np.isfinite(u)
     paid[active]+=2.5;u+=J[k-1]/2
     valid=active&np.isfinite(u)
     ci[valid]=abs(J[:k].mean(0)[valid]-theta)<=norm.ppf(1-.025/K)*np.sqrt(2*(assumed+(1-assumed)/k))
    hit=(d==0)&(abs(u)>=(1.5675 if k==27 else 2.7675)+.6*(48/35+k/2))
    d[hit]=np.sign(u[hit])
   # Invert the sign decision to a confidence set on the three decision regions.
   record('19 legacy',d,paid,(d==0)|((d==np.sign(theta))&(abs(theta)>.1)),ci,3+2.5*K)
   for name,n,x,m,s in [('20 OC',min(35,int(budget/2)),O-C,.1,2),('21 J',int(budget/2.5),J,0,2.5),('22 J',int(budget/2.5),J,0,2.5)]:
    v=np.sqrt(2*(1-assumed)/n+(4 if m else 2)*assumed)
    cut=critical(v) if name=='22 J' else .1+m+norm.ppf(.975)*v
    y=x[:n].mean(0)
    d=(y>cut).astype(int)-(y< -cut).astype(int)
    record(name,d,np.full(N,n*s),(d==0)|((d==np.sign(theta))&(abs(theta)>.1)),~np.isfinite(y)|(abs(y-theta)<=m+norm.ppf(.975)*v),n*s)
df=pd.DataFrame(rows,columns='case theta true_loading_fraction budget method hard_cap sample_max wrong se_wrong correct se_correct abstain se_abstain cost se_cost region_coverage se_coverage ci_coverage se_ci'.split())
assert np.allclose(df.wrong+df.correct+df.abstain,1) and (df.sample_max<=df.budget).all()
df.to_csv('stress.csv',index=False)
