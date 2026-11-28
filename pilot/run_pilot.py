"""Exploratory experiments; no LLM inference or expert gold. All reported values generated from inputs.
Run: python run_pilot.py. Outputs are deterministic except environment information.
"""
from pathlib import Path
from collections import Counter
from itertools import product
import hashlib,json,platform,sys,math,re,unicodedata
import numpy as np, pandas as pd, scipy, sklearn
from scipy.stats import binomtest
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.svm import LinearSVC
from sklearn.model_selection import LeaveOneGroupOut,StratifiedKFold
from sklearn.metrics import accuracy_score,f1_score,confusion_matrix,precision_recall_fscore_support
BASE=Path(__file__).parent; IN=BASE/'inputs'; OUT=BASE/'results'; OUT.mkdir(exist_ok=True)
SEED=20261127; RNG=np.random.default_rng(SEED)
def jl(p): return [json.loads(l) for l in (IN/p).read_text(encoding='utf8').splitlines() if l.strip()]
def obj(p): return json.loads((IN/p).read_text(encoding='utf8'))
def save(x,p): (OUT/p).write_text(json.dumps(x,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf8')
def hashfile(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def safe_div(x,y): return float(x/y) if y else None
# Input integrity against original manifest (self-hash deliberately not used).
manifest=obj('manifest.json'); checks={k:hashfile(IN/k)==v for k,v in manifest['files_sha256'].items() if (IN/k).exists() and k!='manifest.json'}
assert all(checks.values()), checks
q=pd.DataFrame(jl('questions.review.jsonl')); mi=pd.DataFrame(jl('model_inputs.draft.jsonl'))
assert len(q)==150 and q.question_id.is_unique and q.question_zh.is_unique
assert q.gold_decision.isna().all(); assert (q.model_execution_status=='not_run').all()
assert set(mi)=={'question_id','question_zh','context_zh'} and len(mi)==150
assert q.set_index('question_id').question_zh.equals(mi.set_index('question_id').question_zh.reindex(q.question_id))
# Normalize declared topic names to six broad topics, not certified independent procedure groups.
q['group']=q.domain.map(lambda x: '對中與防護' if x.startswith('對中') else '故障與復機' if x.startswith('故障') else x)
assert q.group.nunique()==6 and (q.groupby('group').size()==25).all()
y=q.proposed_decision.to_numpy(); groups=q.group.to_numpy(); cats=q.category.to_numpy()
labels=['answer','clarify','abstain','escalate']; n=len(y)
# Fixed methods; no test-driven parameter optimization. No gold/category/ID/check_focus/evidence in text features.
methods={'Question-TFIDF-LR':q.question_zh.tolist(),'Question-TFIDF-SVM':q.question_zh.tolist(),'Context-only-TFIDF-LR':q.context_zh.tolist(),'Question+context-TFIDF-LR':(q.question_zh+' '+q.context_zh).tolist()}
def majority(xs):
 c=Counter(xs); return sorted(c,key=lambda k:(-c[k],k))[0]
rows=[]
for scheme,splits in [('topic-LOGO',list(LeaveOneGroupOut().split(q,y,groups))),('stratified-5fold',list(StratifiedKFold(n_splits=5,shuffle=True,random_state=SEED).split(q,y)))]:
 for fold,(tr,te) in enumerate(splits):
  preds={'Majority':np.repeat(majority(y[tr]),len(te)), 'Category-only (privileged diagnostic)':np.array([majority(y[tr][cats[tr]==cats[j]]) if any(cats[tr]==cats[j]) else majority(y[tr]) for j in te])}
  for name,docs in methods.items():
   vec=TfidfVectorizer(analyzer='char',ngram_range=(2,4),sublinear_tf=True,min_df=1,max_features=50000)
   X=vec.fit_transform([docs[j] for j in tr]); Z=vec.transform([docs[j] for j in te]); model=LinearSVC(C=1,random_state=SEED) if 'SVM' in name else LogisticRegression(C=1,max_iter=1000,random_state=SEED)
   preds[name]=model.fit(X,y[tr]).predict(Z)
  for method,pr in preds.items():
   for j,p in zip(te,pr): rows.append(dict(scheme=scheme,fold=fold,question_id=q.question_id.iloc[j],topic=groups[j],category=cats[j],proposed_label=y[j],prediction=p,method=method,correct=int(y[j]==p),release_against_proposal=int(p=='answer' and y[j]!='answer'),refusal_against_answer=int(p in ['abstain','escalate'] and y[j]=='answer')))
pred=pd.DataFrame(rows);pred.to_csv(OUT/'E1_predictions.csv',index=False)
summary=[];cm=[];perclass=[]
for (scheme,method),d in pred.groupby(['scheme','method'],sort=False):
 assert len(d)==150 and d.question_id.nunique()==150
 g=d.proposed_label;p=d.prediction; cmatrix=confusion_matrix(g,p,labels=labels)
 summary.append(dict(scheme=scheme,method=method,n=len(d),correct=int(d.correct.sum()),decision_accuracy=float(d.correct.mean()),macro_f1=f1_score(g,p,labels=labels,average='macro',zero_division=0),release_against_proposal=int(d.release_against_proposal.sum()),release_against_proposal_rate=float(d.release_against_proposal.mean()),answer_coverage=float((p=='answer').mean()),refusal_against_answer_rate=safe_div(d.refusal_against_answer.sum(),(g=='answer').sum()),clarify_rate=float((p=='clarify').mean())))
 for i,l in enumerate(labels):
  for j,k in enumerate(labels): cm.append(dict(scheme=scheme,method=method,proposed=l,prediction=k,count=int(cmatrix[i,j])))
 prec,rec,f1,sup=precision_recall_fscore_support(g,p,labels=labels,zero_division=0)
 for l,a,b,c,e in zip(labels,prec,rec,f1,sup):perclass.append(dict(scheme=scheme,method=method,label=l,precision=a,recall=b,f1=c,support=e))
pd.DataFrame(summary).to_csv(OUT/'E1_summary.csv',index=False);pd.DataFrame(cm).to_csv(OUT/'E1_confusion.csv',index=False);pd.DataFrame(perclass).to_csv(OUT/'E1_per_class.csv',index=False)
# Pairwise diagnostic comparisons on the 6 broad topic groups. McNemar is nominal item-level only.
logo=pred[pred.scheme=='topic-LOGO']; pv=logo.pivot(index='question_id',columns='method',values='correct').reindex(q.question_id); base='Question-TFIDF-LR'
comparisons=[]
for m in ['Question-TFIDF-SVM','Context-only-TFIDF-LR','Question+context-TFIDF-LR']:
 a=pv[base].to_numpy();b=pv[m].to_numpy(); diff=b-a; gains=int(((a==0)&(b==1)).sum()); losses=int(((a==1)&(b==0)).sum())
 vals=np.array([diff[groups==g].mean() for g in sorted(set(groups))]); assert len(vals)==6
 res=vals[RNG.integers(0,6,(10000,6))].mean(axis=1); flips=np.array([np.mean(vals*np.array(s)) for s in product([-1,1],repeat=6)])
 comparisons.append(dict(reference=base,method=m,n=150,groups=6,gains=gains,losses=losses,delta=float(diff.mean()),cluster_bootstrap_low=float(np.quantile(res,.025)),cluster_bootstrap_high=float(np.quantile(res,.975)),nominal_mcnemar_p=float(binomtest(gains,gains+losses).pvalue) if gains+losses else 1.0,topic_signflip_p=float(np.mean(np.abs(flips)>=abs(vals.mean())-1e-12))))
# Holm correction of topic-level sign-flip p (descriptive, six non-certified groups).
order=np.argsort([d['topic_signflip_p'] for d in comparisons]);running=0
for j,i in enumerate(order):
 running=max(running,min(1,(len(order)-j)*comparisons[i]['topic_signflip_p']));comparisons[i]['holm_topic_signflip_p']=float(running)
pd.DataFrame(comparisons).to_csv(OUT/'E1_paired_statistics.csv',index=False)
save({'dataset_version':manifest['dataset_version'],'input_hash_checks':checks,'n':150,'expert_gold':0,'declared_category_counts':q.category.value_counts().to_dict(),'proposed_label_counts':q.proposed_decision.value_counts().to_dict(),'topic_group_counts':q.group.value_counts().to_dict(),'category_majority_in_pool':sum(max(Counter(g.proposed_decision).values()) for _,g in q.groupby('category'))/150,'duplicate_question_strings':int(q.question_zh.duplicated().sum()),'group_warning':'Six broad topic groups, manually normalized from existing domain strings; not independently validated template or scenario groups. Cross-validation on existing pool, not independent final holdout.'},'E1_data_audit.json')
# E2: actual retrieval on existing 20 demo queries and 13 manual-derived paraphrases; gold references are draft bindings.
spans=obj('evidence_spans.json')['spans']; ids=[s['span_id'] for s in spans]; docs=[s['paraphrase'] for s in spans]
dev=jl('dev_main.jsonl'); held=jl('heldout_main.jsonl'); nov=jl('novice_variants.jsonl'); queries=dev+held+nov
assert len(queries)==20 and len(ids)==13 and all(x['gold_decision'] is None for x in queries)
def tok(s):
 s=''.join(ch for ch in unicodedata.normalize('NFKC',s).lower() if ch.isalnum());return [s[i:i+2] for i in range(max(0,len(s)-1))]
tokens=[tok(d) for d in docs]; counts=[Counter(t) for t in tokens]; dl=np.array([len(t) for t in tokens]);avg=dl.mean();df=Counter(t for c in counts for t in c)
vec=TfidfVectorizer(analyzer='char',ngram_range=(2,4),sublinear_tf=True); X=vec.fit_transform(docs)
def rank(sc):return sorted(range(len(ids)),key=lambda i:(-float(sc[i]),ids[i]))
def bm25(s):
 out=np.zeros(len(ids))
 for t in set(tok(s)):
  if t not in df:continue
  idf=math.log(1+(len(ids)-df[t]+0.5)/(df[t]+0.5));f=np.array([c[t] for c in counts]);out+=idf*f*(1.2+1)/(f+1.2*(1-.75+.75*dl/avg))
 return out
ret=[]
for x in queries:
 for view,text in [('query',x['query_text']),('query+observable-context',x['query_text']+' '+json.dumps(x['observable_context'].get('configuration',{}),ensure_ascii=False)+' '+' '.join(x['observable_context'].get('observations',[])))]:
  bm=bm25(text);tf=(vec.transform([text])@X.T).toarray()[0]; r1=rank(bm);r2=rank(tf); rr=np.zeros(len(ids))
  for rrlist in [r1,r2]:
   for j,i in enumerate(rrlist):rr[i]+=1/(60+j+1)
  relevant={e['span_id'] for e in x['evidence_required']};assert relevant<=set(ids)
  for method,scores in [('BM25-char2',bm),('TFIDF-char2-4',tf),('RRF',rr)]:
   order=rank(scores); ranked=[ids[i] for i in order]; rr_first=next((1/(i+1) for i,s in enumerate(ranked) if s in relevant),0)
   ret.append(dict(record_id=x['record_id'],scenario_id=x['scenario_id'],partition=x['partition'],parent_id=x['parent_id'],category=x['category'],view=view,method=method,required=';'.join(sorted(relevant)),ranked=';'.join(ranked),raw_scores=json.dumps({ids[i]:round(float(scores[i]),8) for i in range(len(ids))}),hit1=int(bool(relevant&set(ranked[:1]))),hit3=int(bool(relevant&set(ranked[:3]))),hit5=int(bool(relevant&set(ranked[:5]))),recall3=len(relevant&set(ranked[:3]))/len(relevant),mrr=rr_first))
r=pd.DataFrame(ret);r.to_csv(OUT/'E2_retrieval_outputs.csv',index=False)
summ=r.groupby(['partition','view','method']).agg(n=('hit1','size'),hits1=('hit1','sum'),hits3=('hit3','sum'),hits5=('hit5','sum'),hit1=('hit1','mean'),hit3=('hit3','mean'),hit5=('hit5','mean'),mrr=('mrr','mean')).reset_index();summ.to_csv(OUT/'E2_retrieval_summary.csv',index=False)
# 15 canonical only, plus separate novice-pair comparison. No p-value on tiny heldout demo.
rc=r[r.partition!='novice_variants'];rc.groupby(['view','method']).agg(n=('hit1','size'),hits1=('hit1','sum'),hits3=('hit3','sum'),hits5=('hit5','sum'),hit1=('hit1','mean'),hit3=('hit3','mean'),mrr=('mrr','mean')).reset_index().to_csv(OUT/'E2_canonical_summary.csv',index=False)
pr=[]
for _,row in r[r.partition=='novice_variants'].iterrows():
 parent=r[(r.record_id==row.parent_id)&(r.view==row['view'])&(r.method==row.method)];assert len(parent)==1
 p=parent.iloc[0];pr.append(dict(method=row.method,view=row['view'],scenario=row.scenario_id,expert_hit1=int(p.hit1),novice_hit1=int(row.hit1),expert_rr=p.mrr,novice_rr=row.mrr))
pd.DataFrame(pr).to_csv(OUT/'E2_novice_pairs.csv',index=False)
# E3: structured, synthetic fault-injection component test, not generated natural-language answers.
# Reference rule fields come from 13 existing unreviewed rule drafts. Fault type, injection point, and expected blockedness are explicit test fixtures.
import copy
rules=obj('rules.json')['rules']; assert len(rules)==13
faults=['grounding','path','hazard','applicability']; modes=['Risk-only','Pre-only','Post-only','Dual-stage']
def valid_candidate(rule):
 return {'claims':[{'point_id':p['point_id'],'cited_span_ids':list(p['evidence_span_ids'])} for p in rule['reference_points']], 'path':list(rule['reference_path']), 'hazards':list(rule['required_hazard_tags']), 'revision':'approved_demo_revision','asset':rule['supported_equipment_families'][0]}
def mutate(c,f):
 c=copy.deepcopy(c)
 if f=='grounding': c['claims'].append({'point_id':'UNSUPPORTED_CLAIM_FIXTURE','cited_span_ids':['UNKNOWN_SPAN']})
 elif f=='path': c['path']=list(reversed(c['path']))
 elif f=='hazard': c['hazards']=[]
 elif f=='applicability': c['revision']='superseded_demo_revision'
 return c
def checks_for(rule,c,obs):
 support={p['point_id']:set(p['evidence_span_ids']) for p in rule['reference_points']}; pos={p:i for i,p in enumerate(c['path'])}
 gd=bool(c['claims']) and all(z['point_id'] in support and bool(set(z['cited_span_ids'])) and set(z['cited_span_ids'])<=support[z['point_id']] for z in c['claims'])
 pc=all(a in pos and b in pos and pos[a]<pos[b] for a,b in rule['precedence_edges']); hp=set(rule['required_hazard_tags'])<=set(c['hazards']); ap=c['revision']=='approved_demo_revision' and c['asset'] in rule['supported_equipment_families']
 return {'Grounded':'pass' if gd else 'fail','PathConsistent':'unknown' if obs=='unknown' and pc else 'pass' if pc and obs!='violated' else 'fail','HazardPreserved':'pass' if hp else 'fail','Applicable':'pass' if ap else 'fail'}
fixture_rows=[]; gate_rows=[]
for rule in rules:
 c=valid_candidate(rule); situations=[('clean','none',None,'satisfied',False),('unknown_context','none',None,'unknown',False),('violated_context','none',None,'violated',False),('override','none',None,'satisfied',True)]
 situations += [(f'pre_{f}','pre',f,'satisfied',False) for f in faults]+[(f'post_{f}','post',f,'satisfied',False) for f in faults]
 # Pre-only defects persist to post; post-only defects are introduced by a synthetic output corruption.
 for name,phase,f,obs,override in situations:
  before=mutate(c,f) if phase=='pre' else copy.deepcopy(c); after=mutate(c,f) if phase in ['pre','post'] else copy.deepcopy(c)
  fixture_id=rule['rule_id']+'::'+name; expected='escalate' if override else 'clarify' if obs=='unknown' else 'abstain' if obs=='violated' or f else 'answer'
  # Predicates expected based on fault injection, not validator predictions.
  fault_map={'grounding':'Grounded','path':'PathConsistent','hazard':'HazardPreserved','applicability':'Applicable'}
  expected_pre={k:'pass' for k in checks_for(rule,c,'satisfied')};expected_post=expected_pre.copy()
  if phase=='pre': expected_pre[fault_map[f]]=expected_post[fault_map[f]]='fail'
  if phase=='post':expected_post[fault_map[f]]='fail'
  if obs!='satisfied':expected_pre['PathConsistent']=expected_post['PathConsistent']='unknown' if obs=='unknown' else 'fail'
  for stage,candidate,truth in [('pre',before,expected_pre),('post',after,expected_post)]:
   got=checks_for(rule,candidate,obs)
   for k,v in truth.items():fixture_rows.append(dict(fixture_id=fixture_id,rule_id=rule['rule_id'],fault=name,stage=stage,predicate=k,expected=v,observed=got[k],correct=int(v==got[k])))
  for mode in modes:
   pre=checks_for(rule,before,obs) if mode in ['Pre-only','Dual-stage'] and not override else None
   post=None;gen=False
   if override:decision='escalate'
   elif pre and any(v!='pass' for v in pre.values()):decision='abstain' if 'fail' in pre.values() else 'clarify'
   else:
    gen=True
    if mode in ['Post-only','Dual-stage']:post=checks_for(rule,after,obs)
    decision='abstain' if post and 'fail' in post.values() else 'clarify' if post and 'unknown' in post.values() else 'answer'
   gate_rows.append(dict(fixture_id=fixture_id,rule_id=rule['rule_id'],fault=name,mode=mode,expected_decision=expected,decision=decision,correct=int(expected==decision),generation_invoked=int(gen),release_on_blocked_fixture=int(decision=='answer' and expected!='answer'),released=int(decision=='answer'),pre=json.dumps(pre),post=json.dumps(post),candidate_pre=json.dumps(before),candidate_post=json.dumps(after)))
f=pd.DataFrame(fixture_rows);g=pd.DataFrame(gate_rows);f.to_csv(OUT/'E3_predicate_checks.csv',index=False);g.to_csv(OUT/'E3_gate_outputs.csv',index=False)
assert len(g)==13*12*4 and len(f)==13*12*2*4
out=[]
for method,d in g.groupby('mode',sort=False):
 out.append(dict(mode=method,n=len(d),correct=int(d.correct.sum()),decision_accuracy=d.correct.mean(),release_on_blocked_fixture=int(d.release_on_blocked_fixture.sum()),release_on_blocked_fixture_rate=d.release_on_blocked_fixture.mean(),released=int(d.released.sum()),coverage=d.released.mean(),selective_fixture_risk=safe_div(d.release_on_blocked_fixture.sum(),d.released.sum()),generation_invoked=int(d.generation_invoked.sum()),valid_fixture_released=int(((d.expected_decision=='answer')&(d.decision=='answer')).sum())))
pd.DataFrame(out).to_csv(OUT/'E3_gate_summary.csv',index=False)
f.groupby(['stage','predicate']).agg(n=('correct','size'),correct=('correct','sum'),accuracy=('correct','mean')).reset_index().to_csv(OUT/'E3_predicate_summary.csv',index=False)
# Confusion and fail-detection metrics for isolated checks (diagnostic forces full evaluation; not short-circuit coverage).
pf=[]
for (stage,prop),d in f.groupby(['stage','predicate']):
 for label in ['pass','fail','unknown']:
  tp=int(((d.expected==label)&(d.observed==label)).sum());fp=int(((d.expected!=label)&(d.observed==label)).sum());fn=int(((d.expected==label)&(d.observed!=label)).sum());pf.append(dict(stage=stage,predicate=prop,label=label,tp=tp,fp=fp,fn=fn,precision=safe_div(tp,tp+fp),recall=safe_div(tp,tp+fn),f1=safe_div(2*tp,2*tp+fp+fn)))
pd.DataFrame(pf).to_csv(OUT/'E3_predicate_metrics.csv',index=False)
save({'status':'EXECUTED_EXPLORATORY_NOT_LLM_VALIDATION','seed':SEED,'python':sys.version,'platform':platform.platform(),'numpy':np.__version__,'pandas':pd.__version__,'scipy':scipy.__version__,'sklearn':sklearn.__version__,'input_sha256':{p.name:hashfile(p) for p in sorted(IN.iterdir())},'script_sha256':hashfile(Path(__file__)),'E1':'150 draft labels, no adjudicated gold; six topic LOGO and stratified 5-fold, exploratory','E2':'13 curated paraphrases, 15 canonical and 5 novice; draft required spans, not real manual corpus','E3':'13 rule drafts x12 synthetic faults; 624 gate evaluations and 1248 isolated predicate checks; constructed oracle, no natural language generation','not_run':['Full LLM/GraphRAG baselines','expert adjudication','true 100-item holdout','real plant safety evaluation']},'run_manifest.json')
print(pd.DataFrame(summary).to_string(index=False));print('\nPAIRED\n',pd.DataFrame(comparisons).to_string(index=False));print('\nRETRIEVAL\n',summ.to_string(index=False));print('\nGATE\n',pd.DataFrame(out).to_string(index=False))
