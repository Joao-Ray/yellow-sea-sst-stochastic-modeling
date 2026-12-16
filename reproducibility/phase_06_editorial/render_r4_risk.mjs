import {readFileSync,writeFileSync} from "node:fs";

function renderRisk(csv){
const rows=csv.trim().split(/\r?\n/).slice(1).map(l=>l.split(","));
const pick=(s,e,m)=>{const a=rows.find(r=>r[0]===s&&+r[1]===e&&r[2]===m);if(!a)throw Error([s,e,m].join("/"));return a;};
const names=["constant-width","HAC59","fixed-b146"], labs=["Constant width","HAC (59 lags)","Fixed-b (146 lags)"];
const col=["#263341","#0072B2","#A44700"];
const scenarios=["in-model","stronger persistence","common shift +0.15"];
const groups=["Matched generator","Stronger persistence","Shared bias +0.15"];
const x=(origin,v)=>origin+v*9.1;
const T=(x,y,s,a="")=>'<text x="'+x+'" y="'+y+'" '+a+'>'+s+'</text>';
const line=(x1,y1,x2,y2,c,w,extra="")=>'<line x1="'+x1+'" y1="'+y1+'" x2="'+x2+'" y2="'+y2+'" stroke="'+c+'" stroke-width="'+w+'" '+extra+'/>';
const shape=(k,X,Y)=> k===0?'<circle cx="'+X+'" cy="'+Y+'" r="3" fill="'+col[k]+'"/>':k===1?'<rect x="'+(X-2.8)+'" y="'+(Y-2.8)+'" width="5.6" height="5.6" fill="'+col[k]+'"/>':'<path d="M'+X+' '+(Y-3.5)+' l3.5 3.5 -3.5 3.5 -3.5 -3.5Z" fill="'+col[k]+'"/>';
let g=T(18,23,"a",'font-size="10.7" font-weight="700"')+T(37,23,"False declarations under a true tie",'font-size="9.3" font-weight="600"');
g+=T(372,23,"b",'font-size="10.7" font-weight="700"')+T(391,23,"Correct declarations when one forecast is better",'font-size="9.3" font-weight="600"');
for(const [origin,end] of [[135,171],[492,171]]){
 for(const i of [0,5,10,15,20]){
 const X=x(origin,i);
 g+=line(X,38,X,end,"#E1E7EC",".6")+T(X,186,i,'text-anchor="middle"');
 }
 g+=line(origin,171,x(origin,20),171,"#485865",".75");
}
g+=line(x(135,5),38,x(135,5),171,"#59636E","1.05",'stroke-dasharray="3 3"');
g+=T(x(135,5)+4,44,"5% target",'font-size="7.5"');
for(let j=0;j<3;j++){
 const Y=64+j*42;
 g+=T(127,Y+3,groups[j],'text-anchor="end"');
 for(let k=0;k<3;k++){
 const row=pick(scenarios[j],0,names[k]),[rate,lo,hi]=[6,7,8].map(i=>100*Number(row[i]));
 const yy=Y-8+8*k;
 g+=line(x(135,lo),yy,x(135,hi),yy,col[k],1.2)+shape(k,x(135,rate),yy);
 }
}
for(let k=0;k<3;k++){
 const row=pick("in-model",.3,names[k]),n=Number(row[3]),p=Number(row[5]),z=1.959963984540054;
 const center=(p+z*z/(2*n))/(1+z*z/n),half=z*Math.sqrt(p*(1-p)/n+z*z/(4*n*n))/(1+z*z/n);
 const y=68+33*k;
 g+=T(484,y+3,labs[k],'text-anchor="end"');
 g+=line(x(492,100*(center-half)),y,x(492,100*(center+half)),y,col[k],1.3)+shape(k,x(492,100*p),y);
}
g+=T(225,206,"Test paths making a false declaration (%)",'text-anchor="middle"')+T(583,206,"Test paths making a correct declaration (%)",'text-anchor="middle"');
for(let k=0;k<3;k++){const X=165+126*k;g+=shape(k,X,227)+T(X+8,230,labs[k]);}
g+=T(104,248,"Synthetic experiment; 10,000 independent test paths per scenario. Bars are 95% Wilson intervals.");
return '<svg xmlns="http://www.w3.org/2000/svg" width="183mm" height="70mm" viewBox="0 0 692 265" role="img" aria-labelledby="title description"><title id="title">Known-truth risk and power</title><desc id="description">False declarations exceed five percent for all methods under stronger persistence or shared bias. In the matched scenario neither studentized method increases correct declarations relative to constant width.</desc><rect width="692" height="265" fill="white"/><g fill="#203547" font-family="Liberation Sans, Arial, sans-serif" font-size="8.7">'+g+'</g></svg>\n';
}

writeFileSync(process.argv[3]??"Figure_R4_Risk.svg",renderRisk(readFileSync(process.argv[2]??"R3_RISK_POWER.csv","utf8")));
