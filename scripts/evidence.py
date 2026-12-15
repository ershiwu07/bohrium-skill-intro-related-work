"""Validate paragraph claims against source spans and report coverage by rhetorical role."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re


OVERCLAIM_RE = re.compile(
    r'\b(?:first|never|no\s+prior\s+work|only\s+(?:method|work|study|approach)|unprecedented)\b|首次|从未|尚无研究|唯一方法',
    re.I,
)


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
        if OVERCLAIM_RE.search(str(claim.get('text', ''))) and not claim.get('scope', '').strip():
            problems.append('unscoped_superlative_overclaim')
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


def _parse_bib_sources(raw_bib, rel):
    """Extract .bib entries into normalized prior source items without external dependencies."""
    items = {}
    i, n = 0, len(raw_bib)
    while i < n:
        at = raw_bib.find('@', i)
        if at < 0:
            break
        m = re.match(r'@([A-Za-z]+)\s*\{\s*([^,\s{}]+)\s*,', raw_bib[at:])
        if not m:
            i = at + 1
            continue
        pos = at + m.end()
        depth = 1
        start = pos
        while pos < n and depth > 0:
            if raw_bib[pos] == '{':
                depth += 1
            elif raw_bib[pos] == '}':
                depth -= 1
            pos += 1
        body = raw_bib[start : pos - 1 if depth == 0 else pos]
        key = m.group(2).strip()
        fields = {}
        for fm in re.finditer(r'([A-Za-z]+)\s*=\s*(\{[^{}]*\}|"[^"]*"|\d+)', body):
            val = re.sub(r'\s+', ' ', fm.group(2).strip().strip('{}\"')).strip()
            fields[fm.group(1).lower()] = val
        summary = ' '.join(f"{k}: {fields[k]}." for k in ('author', 'title', 'year', 'abstract') if fields.get(k))
        if summary:
            items[key] = {'kind': 'prior', 'locator': f"{rel}#{key}", 'work_id': key, 'material': rel, 'text': summary}
        i = pos
    return items


def prepare_sources_from_dir(input_dir):
    """Deterministically index .json/.md/.txt/.bib notes and papers under input_dir into ledger sources."""
    ignore = {'case.json', 'task.md', 'result.json', 'ledger.json', 'checked.json', 'sources.json'}
    sources, scanned = {}, []
    for fp in sorted(Path(input_dir).rglob('*')):
        if not fp.is_file() or fp.name.lower() in ignore:
            continue
        suf = fp.suffix.lower()
        if suf not in {'.json', '.md', '.txt', '.bib'}:
            continue
        rel = str(fp.relative_to(input_dir)).replace('\\', '/')
        scanned.append(rel)
        raw = fp.read_text(encoding='utf-8-sig', errors='replace')
        if suf == '.bib':
            sources.update(_parse_bib_sources(raw, rel))
            continue
        if suf == '.json':
            try:
                obj = json.loads(raw)
                items = obj if isinstance(obj, list) else (obj.get('papers') or obj.get('sources') or obj.get('documents') or [obj])
                idx = 0
                for item in items:
                    if isinstance(item, dict):
                        txt = ' '.join(str(item[k]) for k in ('text', 'claim', 'summary', 'abstract', 'limitation') if item.get(k))
                        if txt.strip():
                            idx += 1
                            sid = str(item.get('id') or item.get('source_id') or f"{fp.stem}_{idx}")
                            sources[sid] = {
                                'kind': str(item.get('kind') or 'prior'),
                                'locator': str(item.get('locator') or f"{rel}:{sid}"),
                                'work_id': str(item.get('work_id') or item.get('author') or sid),
                                'material': rel,
                                'text': txt.strip(),
                            }
                if isinstance(obj, dict) and obj.get('our_gap'):
                    sources['current_gap_note'] = {
                        'kind': 'current', 'locator': f"{rel}:our_gap", 'work_id': 'current', 'material': rel,
                        'text': str(obj['our_gap']),
                    }
                continue
            except Exception:
                pass
        for idx, para in enumerate([p.strip() for p in re.split(r'\n[ \t]*\n+', raw) if p.strip()], 1):
            sid = f"{fp.stem}_p{idx}"
            sources[sid] = {'kind': 'prior', 'locator': f"{rel}:p{idx}", 'work_id': fp.stem, 'material': rel, 'text': para}
    return {'sources': sources, 'files_scanned': scanned}


def build_result(audited, case_data, ledger_sources, section_md=''):
    """Assemble final Harbor result.json preserving all output_contract keys dynamically."""
    if not section_md.strip():
        lines = []
        for c in audited.get('claims', []):
            role = c.get('role', '')
            txt = c.get('text', '')
            cites = ', '.join(ev.get('source', '') for ev in c.get('evidence', []) if ev.get('source'))
            lines.append(f"- [{role}] {txt}" + (f" ({cites})" if cites else ''))
        section_md = "## Introduction\n\n" + "\n".join(lines) + "\n"
    sources_list = [
        {'source': k, 'kind': v.get('kind', ''), 'locator': v.get('locator', '')}
        for k, v in (ledger_sources or {}).items()
    ]
    res = {
        'case_id': str(case_data.get('case_id', '')),
        'status': audited.get('status', 'partial'),
        'section_markdown': section_md,
        'markdown': section_md,
        'claim_evidence_map': audited.get('claims', []),
        'coverage': audited.get('coverage', {}),
        'uncertainty': audited.get('uncertainty', []),
        'sources': sources_list,
    }
    contract = case_data.get('output_contract')
    if isinstance(contract, dict):
        for k, default_v in contract.items():
            if k not in res:
                res[k] = default_v
    return res


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('ledger', nargs='?', type=Path)
    p.add_argument('out', type=Path)
    p.add_argument('--prepare-dir', type=Path, help='Index input notes/papers directory into draft sources JSON')
    p.add_argument('--sources-file', type=Path, help='Optional sources JSON (e.g. from --prepare-dir) merged when ledger omits sources')
    p.add_argument('--case', type=Path)
    p.add_argument('--section-md', type=Path)
    p.add_argument('--emit-result', type=Path)
    a = p.parse_args()
    if a.prepare_dir:
        prep = prepare_sources_from_dir(a.prepare_dir)
        a.out.parent.mkdir(parents=True, exist_ok=True)
        a.out.write_text(json.dumps(prep, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
        print(json.dumps({'sources': len(prep['sources']), 'files': len(prep['files_scanned'])}, ensure_ascii=False))
        return
    if not a.ledger:
        p.error('ledger path is required unless --prepare-dir is passed')
    ledger_d = json.loads(a.ledger.read_text(encoding='utf-8-sig'))
    if a.sources_file and a.sources_file.exists():
        sf_d = json.loads(a.sources_file.read_text(encoding='utf-8-sig'))
        base_sources = sf_d.get('sources', sf_d) if isinstance(sf_d, dict) else {}
        if isinstance(base_sources, dict):
            merged_sources = dict(base_sources)
            merged_sources.update(ledger_d.get('sources') or {})
            ledger_d = dict(ledger_d, sources=merged_sources)
    result = audit(ledger_d)
    a.out.parent.mkdir(parents=True,exist_ok=True)
    a.out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    emitted = False
    if a.emit_result:
        cd = json.loads(a.case.read_text(encoding='utf-8-sig')) if (a.case and a.case.exists()) else {}
        smd = a.section_md.read_text(encoding='utf-8-sig') if (a.section_md and a.section_md.exists()) else ''
        payload = build_result(result, cd, ledger_d.get('sources', {}), smd)
        a.emit_result.parent.mkdir(parents=True, exist_ok=True)
        a.emit_result.write_text(json.dumps(payload, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
        emitted = True
    print(json.dumps({'status':result['status'],'coverage':result['coverage'],'emitted_result':emitted,
                      'uncertainty':result['uncertainty'][:10]},ensure_ascii=False))


if __name__ == '__main__':
    main()
