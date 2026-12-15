"""Validate paragraph claims against source spans and report coverage by rhetorical role."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re


def normalize(s):
    return re.sub(r'\s+',' ',s).strip()


def audit(data):
    sources = data['sources']
    prior = {key for key,s in sources.items() if s['kind']=='prior'}
    current = {key for key,s in sources.items() if s['kind']=='current'}
    output, failures, counts = [], [], Counter()
    seen_ids = set()
    for claim in data['claims']:
        cid, role = claim['id'], claim['role']
        if cid in seen_ids:
            raise ValueError(f'Repeated claim ID: {cid}')
        seen_ids.add(cid)
        evidence, problems = [], []
        for ref in claim.get('evidence',[]):
            key, quote = ref.get('source'), normalize(ref.get('quote',''))
            item = sources.get(key)
            if not item or not quote or quote not in normalize(item['text']) or not item.get('locator'):
                problems.append('unlocated_evidence')
                continue
            evidence.append({'source':key,'quote':ref['quote'],'locator':item['locator'],
                             'material':item.get('material',key)})
        seen = {ev['source'] for ev in evidence}
        if not seen:
            problems.append('missing_evidence')
        if role in ('prior_work','comparison','gap') and not prior.intersection(seen):
            problems.append('prior_work_evidence_required')
        if role == 'comparison':
            works = {sources[key].get('work_id',key) for key in prior.intersection(seen)}
            if len(works) < 2 or not claim.get('comparison_axis', '').strip():
                problems.append('missing_comparison_axis_or_comparator')
        if role == 'gap' and not claim.get('scope','').strip():
            problems.append('missing_gap_scope')
        if role == 'contribution' and not current.intersection(seen):
            problems.append('current_work_evidence_required')
        if role not in {'context','prior_work','comparison','gap','contribution'}:
            problems.append('invalid_role')
        row = dict(claim,evidence=evidence,state='review' if problems else 'located')
        output.append(row)
        if problems:
            failures.append({'id':cid,'codes':problems})
        else:
            counts[role] += 1
    missing = [role for role in data.get('required_roles',[]) if counts[role]==0]
    failures.extend({'role':role,'codes':['required_role_missing']} for role in missing)
    return {'claims':output,'uncertainty':failures,'coverage':dict(counts),
            'status':'partial' if failures or not output else 'ok'}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('ledger',type=Path)
    p.add_argument('out',type=Path)
    a = p.parse_args()
    result = audit(json.loads(a.ledger.read_text(encoding='utf-8-sig')))
    a.out.parent.mkdir(parents=True,exist_ok=True)
    a.out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    print(json.dumps({'status':result['status'],'coverage':result['coverage'],
                      'uncertainty':result['uncertainty'][:10]},ensure_ascii=False))


if __name__ == '__main__':
    main()
