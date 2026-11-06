/* Render locally assembled, self-contained HTML. Uses a fresh browser profile. */
const fs=require('fs'), path=require('path'), crypto=require('crypto');
const {chromium}=require('playwright');
const root=path.resolve(__dirname,'../..');
const out=path.join(__dirname,'pdf');fs.mkdirSync(out,{recursive:true});
const sha=p=>crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
(async()=>{
 const browser=await chromium.launch({headless:true,executablePath:process.env.AUDIT_CHROME||'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'});
 const records=[];
 for(const name of ['manuscript_en','supplement_en']){
  const page=await browser.newPage({viewport:{width:1100,height:900}});
  const input=path.join(root,'data/processed/submission',name+'.html');
  await page.goto('file://'+input);await page.emulateMedia({media:'print'});
  await page.addStyleTag({content:`
   @page{size:A4;margin:18mm 16mm 19mm}
   body{color:#17222d;background:white;font:10pt/1.4 Georgia,'Times New Roman',serif}
   main{padding:0;max-width:none;width:auto;margin:0}
   h1{font-size:18pt;line-height:1.22;margin:0 0 16pt}
   h2{font-size:13pt;margin:20pt 0 8pt;border-bottom:1px solid #b9c6cf;padding:0 0 4pt;break-after:avoid}
   h3{font-size:11pt;margin:14pt 0 6pt;break-after:avoid}
   h4{font-size:10pt;margin:10pt 0 5pt;break-after:avoid}
   p{margin:0 0 8pt;orphans:3;widows:3;overflow-wrap:anywhere}
   figure{margin:10pt 0 6pt;break-inside:avoid;break-after:avoid}
   img{width:100%;height:auto;max-height:188mm;object-fit:contain}
   .table{overflow:visible;margin:7pt 0 12pt;break-inside:auto}
   table{font:7.5pt/1.22 Arial,sans-serif;width:100%;table-layout:fixed;border-collapse:collapse;break-inside:auto}
   thead{display:table-header-group}tr{break-inside:avoid}
   th,td{white-space:normal;overflow-wrap:anywhere;padding:4pt 3pt;vertical-align:top;border-bottom:0.4pt solid #d6dde2}
   th{font-weight:600;background:#eef3f7}
   code{font:8pt/1.2 Menlo,monospace;overflow-wrap:anywhere;padding:0;background:none}
   a{color:#245a7b;text-decoration:none}
   li{margin-bottom:4pt}
  `});
  await page.evaluate(()=>{
   for(const t of document.querySelectorAll('table')){
    const n=t.rows[0].cells.length;
    if(n>10){t.style.fontSize='6.5pt';t.style.lineHeight='1.2';}
    for(const row of t.rows)for(const c of row.cells){if(/^-?\d+(\.\d+)?([eE][+-]?\d+)?%?$/.test(c.textContent.trim())){c.style.overflowWrap='normal';c.style.wordBreak='normal';}}
   }
   for(const p of document.querySelectorAll('p'))if(/^Table\s+S?\d+\./.test(p.textContent)){p.style.breakAfter='avoid';}
  });
  const layout=await page.evaluate(()=>({figures:document.images.length,tables:document.querySelectorAll('table').length,
   brokenImages:[...document.images].filter(i=>!i.complete||i.naturalWidth===0).map(i=>i.alt),
   tableColumns:[...document.querySelectorAll('table')].map(t=>t.rows[0].cells.length),
   overflow:[...document.querySelectorAll('td,th')].filter(c=>c.scrollWidth>c.clientWidth+2).map(c=>c.textContent)}));
  if(layout.brokenImages.length||layout.overflow.length)throw new Error(JSON.stringify(layout));
  const output=path.join(out,name+'.pdf');
  await page.pdf({path:output,format:'A4',printBackground:true,preferCSSPageSize:true,displayHeaderFooter:true,
   headerTemplate:'<span></span>',footerTemplate:'<div style="font-size:8px;width:100%;text-align:center;color:#667;margin:0 16mm">Research draft • Evidence audit 6 November 2026 • <span class="pageNumber"></span> / <span class="totalPages"></span></div>'});
  records.push({name,source_html:path.relative(root,input),source_html_sha256:sha(input),source_md_sha256:sha(path.join(root,'paper/submission',name+'.md')),
   pdf:path.relative(root,output),pdf_sha256:sha(output),layout});
  await page.close();
 }
 await browser.close();
 fs.writeFileSync(path.join(out,'pdf_manifest.json'),JSON.stringify({audit_date:'2026-11-06',renderer:'fresh headless Chrome via Playwright',records},null,2)+'\n');
 console.log(JSON.stringify(records.map(r=>({name:r.name,pdf:r.pdf,layout:r.layout}))));
})().catch(e=>{console.error(e);process.exit(1)});
