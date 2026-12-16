import {writeFileSync} from "node:fs";
// Complete-support Gaussian specialization of the released Phase 6 design.

function experiment(){
const N=730,nCal=6000,nTest=10000,alpha=.05;
const methods=["constant-width","HAC59","fixed-b146"];
function rng(seed){let s=seed>>>0;return ()=>{s=(Math.imul(s,1664525)+1013904223)>>>0;return (s+.5)/4294967296;};}
function gauss(U){let spare;return ()=>{if(spare!==undefined){const t=spare;spare=undefined;return t;}const r=Math.sqrt(-2*Math.log(U())),p=2*Math.PI*U();spare=r*Math.sin(p);return r*Math.cos(p);};}
function scale(km){let s=0;for(let i=0;i<6;i++)for(let j=0;j<6;j++)s+=Math.exp(-Math.abs(i-j)*40/km);return Math.sqrt(s/36);}
function stats(y,L,m){let z=0,total=0;for(let t=0;t<N+L-1;t++){if(t<N)z+=y[t]-m;if(t>=L)z-=y[t-L]-m;total+=z*z;}return Math.sqrt(total/L)/N;}
function slow(y,L,m){let v=y.reduce((s,a)=>s+(a-m)**2,0);for(let l=1;l<L;l++)for(let t=l;t<N;t++)v+=2*(1-l/L)*(y[t]-m)*(y[t-l]-m);return Math.sqrt(v)/N;}
const fixture=Array.from({length:N},(_,i)=>Math.sin(i*.27)+.2*Math.cos(i*.79));
const fm=fixture.reduce((s,a)=>s+a,0)/N;
for(const L of [60,147])if(Math.abs(stats(fixture,L,fm)-slow(fixture,L,fm))>1e-10)throw Error("Bartlett identity");
function paths(n,seed,ar,km){
 const Z=gauss(rng(seed)), sd=scale(km), hsd=sd/Math.sqrt(30);
 const esd=sd*Math.sqrt(.875*(1-ar*ar));
 const ret=[], ring=new Float64Array(30), y=new Float64Array(N);
 for(let i=0;i<n;i++){
 let e=0,h=0,avg=0;
 for(let j=0;j<365;j++)e=ar*e+esd*Z();
 for(let j=0;j<30;j++){ring[j]=Z();h+=ring[j];}
 for(let t=0;t<N;t++){
    const j=t%30,v=Z(); h+=v-ring[j];ring[j]=v;
    e=ar*e+esd*Z(); y[t]=hsd*h+e;avg+=y[t];
 }
 const m=avg/N;
 ret.push([m,stats(y,60,m),stats(y,147,m)]);
 }
 return ret;
}
const cal=paths(nCal,74319,.97,180);
const critical=methods.map((_,k)=>cal.map(v=>Math.abs(v[0])/(k?v[k]:1)).sort((a,b)=>a-b)[Math.ceil((nCal+1)*(1-alpha))-1]);
function wilson(x,n){let p=x/n,z=1.959963984540054,c=(p+z*z/(2*n))/(1+z*z/n),h=z*Math.sqrt(p*(1-p)/n+z*z/(4*n*n))/(1+z*z/n);return [Math.max(0,c-h),Math.min(1,c+h)];}
const rows=[],diffs=[];
for(const [scenario,seed,ar,bias] of [["in-model",95313,.97,0],["stronger persistence",22477,.99,0],["common shift +0.15",74003,.97,.15]]){
 const test=paths(nTest,seed,ar,180);
 for(const D of [-.3,-.1,0,.1,.3]){
 const decisions=methods.map((method,k)=>{
   const list=test.map(v=>{const m=D+bias+v[0],lim=critical[k]*(k?v[k]:1);return m>lim?1:m< -lim?-1:0;});
   const signal=Math.sign(D),right=list.filter(v=>v!==0&&v===signal).length,wrong=list.filter(v=>v!==0&&v!==signal).length,abstain=nTest-right-wrong;
   rows.push([scenario,D,method,nTest,critical[k],right/nTest,wrong/nTest,...wilson(wrong,nTest),abstain/nTest]);
   return list;
  });
  if(D===0)continue;
  for(let k=1;k<3;k++){
   let up=0,down=0;
   for(let i=0;i<nTest;i++){const a=+(decisions[k][i]===Math.sign(D)),b=+(decisions[0][i]===Math.sign(D));if(a>b)up++;if(a<b)down++;}
   const delta=(up-down)/nTest,m=1.959963984540054*Math.sqrt(((up+down)/nTest-delta*delta)/nTest);
   diffs.push([scenario,D,methods[k],up,down,delta,delta-m,delta+m]);
  }
 }
}
return {rows,diffs,critical};
}

const x=experiment();
const d=process.argv[2]??".";
for(const [name,header,rows] of [["R3_RISK_POWER.csv","scenario,true_contrast,method,paths,calibrated_cutoff,correct,wrong,wrong_lo,wrong_hi,abstain",x.rows],["R3_PAIRED_POWER.csv","scenario,true_contrast,method,only_method_correct,only_constant_correct,delta_correct,delta_lo,delta_hi",x.diffs]]) writeFileSync(d+"/"+name,header+"\n"+rows.map(x=>x.join(",")).join("\n")+"\n");
