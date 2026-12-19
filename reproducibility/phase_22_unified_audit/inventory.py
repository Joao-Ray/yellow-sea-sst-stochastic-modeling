from pathlib import Path as P
import csv,re,subprocess,hashlib,os
a=P(__file__).resolve().parent
os.chdir(a.parents[1])
H='3e14555547ad5cc449e2f1510fb9c5f16a4a2e92'
def git(*x):return subprocess.check_output(['git',*x]).decode().splitlines()
def save(name,header,rows):
 with open(a/(name+'.csv'),'w') as f:
  w=csv.writer(f,lineterminator='\n');w.writerow(header.split());w.writerows(rows)
refs=[v.split() for v in git('for-each-ref','--format=%(objectname) %(refname:short)','refs/remotes/origin') if 'phase-22' not in v and 'origin/' in v and not v.endswith('/HEAD')]
save('HISTORICAL_BRANCH_MAP','sha branch outside21',[(h,b,*git('rev-list','--count',H+'..'+h)) for h,b in refs])
save('COMMIT_PROVENANCE','sha parents date subject',[x.split('|',3) for x in git('log','--format=%H|%P|%aI|%s',*[h for h,b in refs])])
files={i.split('\t')[1]:i.split()[2] for i in git('-c','core.quotePath=false','ls-tree','-r',H)}
q=next(P('reproducibility').glob('phase_21*'))
stages=list(csv.reader(open(q/'PHASE_01_20_EVIDENCE_MATRIX.csv')))
stages.append([21,'research/phase-21-unified-manuscript',H,'joint tie and transfer','Gaussian oracle','329 days per area','no pilot','conditional','article',q/'scripts/check.py',q/'source_data'])
save('STAGES','stage branch commit question mathematics result correction scope destination code data evidence_target review',[x+['B C B B B B C D B D C NA C C C B C C C C B+C'.split()[int(x[0])-1],'see audit, partial'] for x in stages[1:]])
claims=[];theory=[];rows=[];failure=[]
for f,h in files.items():
 p=P(f);s=p.suffix.lower()
 row=[f,h,hashlib.sha256(p.read_bytes()).hexdigest(),p.stat().st_size]
 rows.append(row)
 if re.search('fail|invalid|negative_result',f,re.I):failure.append(row)
 if p.name=='CLAIM_EVIDENCE_MATRIX.csv' and q not in p.parents:
  for i,x in enumerate(list(csv.reader(open(p,errors='replace')))[1:],2):claims.append([f,h,i,' | '.join(x),'archived only'])
 if s in ['.md','.tex']:
  for i,l in enumerate(p.read_text(errors='replace').splitlines(),1):
   if re.search(r'(?i)\\begin\{(lemma|theorem|proposition|corollary)|^.{0,22}(theorem|lemma|proposition|定理|引理)|^\\paragraph\{',l):theory.append([f,h,i,l[:250],'candidate, see review'])
save('MASTER_CLAIM_EVIDENCE_MATRIX','path blob record inherited_claim status',claims)
save('MATHEMATICAL_THEOREM_REGISTRY','path blob line statement status',theory)
for key,pat in [('DATA_PROVENANCE_MATRIX','.*'),('FIGURE_PROVENANCE_MATRIX',r'\.(png|svg|pdf|jpg)$'),('EXPERIMENT_REPRODUCIBILITY_MATRIX',r'\.(py|sh|ipynb|R)$')]:
 save(key,'path blob sha256 bytes',[x for x in rows if re.search(pat,x[0])])
save('FAILED_EXPERIMENT_REGISTER','path blob sha256 bytes',failure)
for i,x in enumerate(list(csv.reader(open(q/'CLAIM_EVIDENCE_MATRIX.csv')))[-4:]):
 f=str(q/x[0]);claims.append([f,files[f],'all',x[1],['B','B','D','C numeric check'][i]])
save('MASTER_CLAIM_EVIDENCE_MATRIX','path blob record inherited_claim status',claims)
for h,b in refs:
 if git('rev-list','--count',H+'..'+h)!=['0']:
  save('SIDE_'+h[:7],'branch tip blob path',[[b,h,x.split()[2],x.split('\t')[1]] for x in git('ls-tree','-r',h)])
