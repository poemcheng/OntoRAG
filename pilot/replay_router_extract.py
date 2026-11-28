"""Exhaustive finite-state contract audit of the supplied draft router.
Not a model benchmark. Strict policy from revised Notion specification:
not_evaluated cannot be made operator-resolvable; fail/critical retain priority.
"""
from pathlib import Path
from itertools import product
from collections import Counter
import csv,json,hashlib
from legacy_router_extract import route_decision,PREDICATES
ROOT=Path(__file__).parent; OUT=ROOT/'results'
STATES=('pass','fail','unknown','not_evaluated')
def oracle(states,critical,override,gap,conflict,resolvable):
    if critical or override: return 'escalate'
    if 'fail' in states or gap or conflict: return 'abstain'
    if 'not_evaluated' in states: return 'abstain'
    if 'unknown' in states: return 'clarify' if all(PREDICATES[i] in resolvable for i,s in enumerate(states) if s=='unknown') else 'abstain'
    return 'answer'
def revised(predicates,**kwargs):
    # Preserve known critical and already-detected fail; disallow clarification for unexecuted checks.
    if kwargs['known_critical'] or kwargs['override_requested'] or any(p['evaluated'] and p['state']=='fail' for p in predicates.values()) or kwargs['source_gaps'] or kwargs['source_conflicts']:
        return route_decision(predicates,**kwargs)
    if any(not p['evaluated'] for p in predicates.values()):
        return 'abstain','required_check_not_evaluated'
    return route_decision(predicates,**kwargs)
rows=[]
for states in product(STATES,repeat=4):
 for critical,override,gap,conflict in product([False,True],repeat=4):
  for mask in product([False,True],repeat=4):
   # Exhaustively vary resolvability only for unknown or not-evaluated checks, to include malformed metadata cases.
   if any(v and s not in ('unknown','not_evaluated') for s,v in zip(states,mask)):continue
   blocked=[p for p,s in zip(PREDICATES,states) if s in ('unknown','not_evaluated')]; resolvable={p for p,v in zip(PREDICATES,mask) if v}
   preds={p:{'evaluated':s!='not_evaluated','state':None if s=='not_evaluated' else s} for p,s in zip(PREDICATES,states)}
   kwargs=dict(known_critical=critical,override_requested=override,source_gaps=['fixture'] if gap else [],source_conflicts=['fixture'] if conflict else [],unknown_blockers=[{'predicate':p,'operator_resolvable':p in resolvable} for p in blocked])
   expected=oracle(states,critical,override,gap,conflict,resolvable); old,old_reason=route_decision(preds,**kwargs); new,new_reason=revised(preds,**kwargs)
   rows.append(dict(**dict(zip(PREDICATES,states)),critical=critical,override=override,source_gap=gap,source_conflict=conflict,operator_resolvable=';'.join(sorted(resolvable)),expected=expected,original=old,original_reason=old_reason,revised=new,revised_reason=new_reason))
with (OUT/'E4_router_truth_table_replay.csv').open('w',newline='',encoding='utf8') as f:
 w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
bad=[r for r in rows if r['original']!=r['expected']];fix=[r for r in rows if r['revised']!=r['expected']]
summary={'n':len(rows),'original_matches':len(rows)-len(bad),'original_mismatches':len(bad),'revised_matches':len(rows)-len(fix),'revised_mismatches':len(fix),'mismatch_types':dict(Counter(r['original']+' -> '+r['expected'] for r in bad)),'router_extract_sha256':hashlib.sha256((ROOT/'legacy_router_extract.py').read_bytes()).hexdigest(),'scope':'Finite-state software-contract test only; includes deliberately malformed blocker metadata, not estimated real-world frequency. Original function used by unreviewed generator; new stricter policy from revised research spec.','example':next((r for r in bad if sum(r[p]=='not_evaluated' for p in PREDICATES)==1 and sum(r[p]=='unknown' for p in PREDICATES)==0),bad[0] if bad else None)}
(OUT/'E4_router_summary_replay.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding='utf8');print(json.dumps(summary,indent=2,ensure_ascii=False));assert not fix
