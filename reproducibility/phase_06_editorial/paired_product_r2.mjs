import { readFileSync,writeFileSync } from 'node:fs';

function analyse(csv) {
const groups=new Map();
for (const line of csv.trim().split(/\r?\n/)){
 const [region,mode,age,support,date,a,b,n]=line.split(",");
 if(age!=="0"||support!=="paired")continue;
 const key=region+"/"+mode;
 if(!groups.has(key))groups.set(key,[]);
 groups.get(key).push([date,Number(a),Number(b),Number(n)]);
}
const regions=["Kuroshio","Mediterranean"], modes=["direct","scaled","local"];
let state=2167271303;
function integer(n){state=(Math.imul(state,1664525)+1013904223)>>>0;return Math.floor((state/4294967296)*n);}
function ci(a){
 a.sort((x,y)=>x-y);
 function q(p){const v=(a.length-1)*p,k=Math.floor(v);return a[k]+(v-k)*(a[k+1]-a[k]);}
 return [q(.025),q(.975)];
}
const result=[];
for(const region of regions)for(const mode of modes){
 const g=groups.get(region+"/"+mode)?.sort((a,b)=>a[0].localeCompare(b[0]));
 if(g?.length!==1096||g.some(([d,a,b,n],i)=>d!==new Date(Date.UTC(2023,0,1+i)).toISOString().slice(0,10)||![a,b].every(Number.isFinite)||n!==36))throw Error("Invalid matched support: "+region+"/"+mode);
 const streams=[g.map(x=>x[1]),g.map(x=>x[2]),g.map(x=>x[2]-x[1])];
 const totals=streams.map(s=>s.reduce((x,y)=>x+y,0)/g.length);
 const prefix=streams.map(s=>[...s,...s].reduce((a,x)=>(a.push(a.at(-1)+x),a),[0]));
 for(const length of [30,60,90]){
   state=2167271303+length;
   const samples=[[],[],[]];
   for(let j=0;j<4999;j++){
     const vals=[0,0,0];
     for(let k=0;k<g.length;k+=length){
       const start=integer(g.length),width=Math.min(length,g.length-k);
       for(let p=0;p<3;p++)vals[p]+=prefix[p][start+width]-prefix[p][start];
     }
     for(let p=0;p<3;p++)samples[p].push(vals[p]/g.length);
   }
   result.push([region,mode,length,...totals.flatMap((m,k)=>[m,...ci(samples[k])])]);
 }
}
return result;
}

function figure(rows){
 const r=rows.find(x=>x[0]==="Mediterranean"&&x[1]==="scaled"&&x[2]===60);
 const x=v=>280+(v+.35)/.7*391;
 const T=(x,y,t,opts="")=>'<text x="'+x+'" y="'+y+'" '+opts+'>'+t+'</text>';
 let inner='';
 for(const v of [-.3,-.2,-.1,0,.1,.2,.3]){
   const X=x(v);
   inner+='<line x1="'+X+'" y1="49" x2="'+X+'" y2="179" stroke="'+(v===0?"#556471":"#E4E9ED")+'" stroke-width="'+(v===0?1.05:.65)+'" '+(v===0?'stroke-dasharray="3 3"':"")+'/>';
   inner+=T(X,197,(v>0?"+":"")+v.toFixed(1),'text-anchor="middle"');
 }
 for(const [label,start,y,c,shape] of [["OISST",3,74,"#0072B2",0],["OSTIA",6,104,"#A33E00",1],["OSTIA minus OISST",9,153,"#203547",1]]){
   const [mean,lo,hi]=r.slice(start,start+3);
   inner+=T(264,y+3,label,'text-anchor="end"');
   inner+='<line x1="'+x(lo)+'" y1="'+y+'" x2="'+x(hi)+'" y2="'+y+'" stroke="'+c+'" stroke-width="1.7"/>';
   for(const v of [lo,hi])inner+='<path d="M'+x(v)+' '+(y-3.1)+' v6.2" stroke="'+c+'" stroke-width="1"/>';
   const X=x(mean);
   inner+=shape?'<path d="M'+X+' '+(y-3.6)+' l3.6 3.6 -3.6 3.6 -3.6 -3.6Z" fill="'+c+'"/>':'<circle cx="'+X+'" cy="'+y+'" r="3.15" fill="'+c+'"/>';
 }
 inner+=T(26,24,"a",'font-size="10.7" font-weight="700"')+T(46,24,"Forecast ranking on the same Mediterranean tile",'font-size="9.3" font-weight="600"');
 inner+=T(26,149,"b",'font-size="10.7" font-weight="700"')+T(46,149,"Paired change",'font-size="9.3" font-weight="600"');
 inner+=T(475,218,"Mean MSE contrast or change (°C²)",'text-anchor="middle"');
 inner+=T(46,243,"36 common cells and 1,096 dates. Points and pointwise 95% circular-block intervals (60 days).");
 return '<svg xmlns="http://www.w3.org/2000/svg" width="183mm" height="70mm" viewBox="0 0 692 265" role="img" aria-labelledby="title desc"><title id="title">Matched Mediterranean product comparison</title><desc id="desc">The product-specific intervals both include zero. The paired change from OISST to OSTIA is negative and its interval does not include zero.</desc><rect width="692" height="265" fill="white"/><g fill="#203547" font-family="Liberation Sans, Arial, sans-serif" font-size="8.7">'+inner+'</g></svg>\n';
}

const [input,outDir="."]=process.argv.slice(2);
if(!input) throw Error("Usage: node paired_product_r2.mjs region_daily.csv [outdir]");
const rows=analyse(readFileSync(input,"utf8"));
const header="region,mode,block_days,oisst,oisst_lo,oisst_hi,ostia,ostia_lo,ostia_hi,ostia_minus_oisst,paired_lo,paired_hi";
writeFileSync(outDir+"/PAIRED_PRODUCT_R2.csv", header+"\n"+rows.map(r=>r.map(x=>typeof x==="number"&&!Number.isInteger(x)?x.toFixed(10):x).join(",")).join("\n")+"\n");
writeFileSync(outDir+"/Figure_R2_Mediterranean.svg",figure(rows));
