"""Parse a NEET-SS cumulative/grand mock docx (150 MCQs in SECTION A/B/C, answer key, detailed explanations).

Format (Cumulative Mock Day 25, 23 Oct 2026):
  "Q1. stem" + caption "Day 20  |  Cardiology  |  Basic-but-easily-confused" + "A. …" options + "Answer: □ A …" line
  ANSWER KEY: "1: D     2: D …"
  DETAILED EXPLANATIONS: "Q1 — D. <option text>", "Rationale: …", "Why not A? <option> — <reason>",
  "EXAM PEARL: …", "WHY THIS QUESTION MATTERS: …", "Reference family: …"
Day 35 checkpoint (2 Nov 2026): "TIMED SECTION A  •  Q1–Q50"; key "PART II  •  COMPLETE ANSWER KEY" as
  "001 B   |   002 B …"; "PART III  •  EXPLANATIONS AND DISCRIMINATORS": "Q1  •  B. <option text>", "Why best: …",
  "Why A is less appropriate: <option>. This is a plausible alternative …" (placeholder), "Exam pearl: …".
Wrong-option reasons that are placeholders ("…requires independent source audit") are dropped.
Days 62–65 cumulative tests (V2 rebuilt edition, 2 Dec 2026): "Part A — 150 four-option examiner questions" with
"Q001 [D53-Q092]  [topic] stem" + "A. …" lines (sections by number: Q1–50, 51–100, 101–150; the subject comes from the
source day, SUBJECTS), "Part B — provisional answer key" grid "001:C    002:A …", "Part C — examiner reasoning …" with
heading "Q001 • D53-Q092 • key C", "Best answer: C — <option>. core", "A — not best: <option>. reason", "C — correct: …",
"Exam pearl: …".
"""
import re
import docx_parse as dp

PLACEHOLDER = ('exact distractor rationale requires independent source audit', 'less appropriate than the keyed option',
               'This is a plausible alternative in a related setting')


SUBJECTS = {31: 'Nephrology', 59: 'Nephrology', 35: 'Hepatology', 37: 'Haematology', 38: 'Haematology', 39: 'Oncology',
            40: 'Oncology', 48: 'Respiratory', 49: 'Respiratory', 52: 'Neonatology', 53: 'Neonatology',
            54: 'Growth, nutrition, genetics & IEM', 56: 'Cardiology', 57: 'Neurology', 58: 'Neurology'}


def parse_v2(doc, title, pre, parts):
    """Days 62–65 V2 cumulative tests (see the module docstring)."""
    qs, problems, by, key, e = [], [], {}, {}, None
    for h, els in parts:
        kind = 'A' if re.match(r'^Part A — \d+ four-option', h) else 'B' if re.match(r'^Part B — ', h) else \
            'C' if re.match(r'^Part C — ', h) else None
        if not kind:
            continue
        for el in els:
            if el.tag != dp.W + 'p':
                continue
            t = dp.text(el)
            if kind == 'A':
                m = re.match(r'^Q(\d+) \[((?:NEW-)?D(\d+)-Q\d+)\]\s+(?:\[([^\]]*)\]\s+)?(\S.+)$', t)
                if m:
                    n, day = int(m[1]), int(m[3])
                    if day not in SUBJECTS:
                        problems.append(f'Q{n}: no subject for source Day {day}')
                    e = by[n] = {'num': n, 'section': (n - 1) // 50, 'question': m[5].strip(), 'options': [], 'day': day,
                                 'topic': SUBJECTS.get(day, ''), 'level': '', 'why_not': {}, 'core': '', 'pearl': ''}
                    qs.append(e)
                    continue
                m = re.match(r'^([A-D])\.\s+(.+)$', t)
                if m and e is not None:
                    if 'ABCD'.index(m[1]) != len(e['options']):
                        problems.append(f"Q{e['num']}: option order")
                    e['options'].append(m[2].strip())
                elif t.strip():
                    problems.append(f'Part A: unrecognised line {t[:60]}')
            elif kind == 'B':
                for n, a in re.findall(r'\b(\d{3}):([A-D])\b', t):
                    key[int(n)] = a
            else:
                m = re.match(r'^Q(\d+) • \S+ • key ([A-D])$', t)
                if m:
                    e = by.get(int(m[1]))
                    if e is None:
                        problems.append(f'explanation for unknown Q{m[1]}')
                    else:
                        e['ans'] = m[2]
                    continue
                if e is None:
                    continue
                m = re.match(r'^Best answer: ([A-D]) — (.+)$', t)
                if m:
                    opt = e['options'][int('ABCD'.index(m[1]))] if len(e['options']) == 4 else ''
                    if m[1] != e.get('ans') or not m[2].startswith(opt + '.'):
                        problems.append(f"Q{e['num']}: best-answer line does not match key/option")
                    e['core'] = m[2][len(opt) + 1:].strip()
                    continue
                m = re.match(r'^([A-D]) — (correct|not best): (.+)$', t)
                if m:
                    opt = e['options'][int('ABCD'.index(m[1]))] if len(e['options']) == 4 else ''
                    if (m[2] == 'correct') != (m[1] == e.get('ans')) or not m[3].startswith(opt + '.'):
                        problems.append(f"Q{e['num']}: option line {m[1]} does not match key/option")
                    if m[2] == 'not best':
                        e['why_not'][m[1]] = m[3][len(opt) + 1:].strip()
                    continue
                m = re.match(r'^Exam pearl: (.+)$', t)
                if m:
                    e['pearl'] = m[1].strip()
    for q in qs:
        n = q['num']
        if len(q['options']) != 4 or not q.get('ans') or not q['core']:
            problems.append(f'Q{n}: incomplete (options {len(q["options"])}, key {q.get("ans")}, explanation {bool(q["core"])})')
            continue
        if key.get(n) != q['ans']:
            problems.append(f'Q{n}: key grid {key.get(n)} != explanation {q["ans"]}')
        if set(q['why_not']) != set('ABCD') - {q['ans']}:
            problems.append(f'Q{n}: wrong-option reasons {sorted(q["why_not"])}')
        q['answer'] = 'ABCD'.index(q.pop('ans'))
        q['why_not'] = {'ABCD'.index(k): v for k, v in q['why_not'].items()}
    if [q['num'] for q in qs] != list(range(1, len(qs) + 1)):
        problems.append('question numbering not contiguous')
    return {'title': title, 'pre': pre, 'parts': parts, 'doc': doc}, qs, problems


def parse(path):
    doc = dp.Doc(path)
    title, pre, parts = dp.split_h1(doc)
    if any(re.match(r'^Part A — \d+ four-option examiner questions$', h) for h, _ in parts):
        return parse_v2(doc, title, pre, parts)
    qs, problems, cur, sec = [], [], None, -1
    key, ex = {}, {}
    for h, els in parts:
        ms = re.match(r'^(?:TIMED )?SECTION ([ABC])\b', h)
        if ms:
            sec = 'ABC'.index(ms[1])
            for el in els:
                if el.tag != dp.W + 'p':
                    continue
                t = dp.text(el)
                m = re.match(r'^Q(\d+)\.\s*(.+)$', t)
                if m:
                    cur = {'num': int(m[1]), 'section': sec, 'question': m[2].strip(), 'options': []}
                    qs.append(cur)
                    continue
                m = re.match(r'^Day\s*(\d+)\s*\|\s*([^|]+?)\s*\|\s*(.+)$', t)
                if m and cur is not None and not cur['options']:
                    cur.update(day=int(m[1]), topic=m[2].strip(), level=m[3].strip())
                    continue
                m = re.match(r'^([A-D])\.\s+(.+)$', t)
                if m and cur is not None:
                    if 'ABCD'.index(m[1]) != len(cur['options']):
                        problems.append(f"Q{cur['num']}: option order")
                    cur['options'].append(m[2].strip())
                    continue
                if t and cur is not None and not cur['options'] and not t.startswith('Answer:'):
                    cur['question'] += ' ' + t
        elif re.search(r'ANSWER KEY', h):
            for el in els:
                if el.tag == dp.W + 'p':
                    for n, a in re.findall(r'\b(\d+)\s*:\s*([A-D])\b', dp.text(el)) + re.findall(r'\b(\d{3})\s+([A-D])\b', dp.text(el)):
                        key[int(n)] = a
        elif re.match(r'^DETAILED EXPLANATIONS', h) or re.search(r'EXPLANATIONS AND DISCRIMINATORS', h):
            e = None
            for el in els:
                if el.tag != dp.W + 'p':
                    continue
                t = dp.text(el)
                m = re.match(r'^Q(\d+)\s*[—–•-]\s*([A-D])\.\s*(.+)$', t)
                if m:
                    e = {'ans': m[2], 'text': m[3].strip(), 'why_not': {}, 'core': '', 'pearl': ''}
                    ex[int(m[1])] = e
                    continue
                if e is None:
                    continue
                m = re.match(r'^(?:Rationale|Why best):\s*(.+)$', t)
                if m:
                    e['core'] = m[1].strip()
                    continue
                m = re.match(r'^Why not ([A-D])\?\s*(.+)$', t) or re.match(r'^Why ([A-D]) is less appropriate:\s*(.+)$', t)
                if m:
                    reason = m[2].split(' — ', 1)[1].strip() if ' — ' in m[2] else m[2].strip() if 'less appropriate' in t else ''
                    if reason and not any(p in reason for p in PLACEHOLDER):
                        e['why_not'][m[1]] = reason
                    continue
                m = re.match(r'^EXAM PEARL:\s*(.+)$', t, re.I)
                if m:
                    e['pearl'] = m[1].strip()
    Q = {q['num']: q for q in qs}
    for q in qs:
        n, e = q['num'], ex.get(q['num'])
        if len(q['options']) != 4:
            problems.append(f'Q{n}: {len(q["options"])} options')
        if not e:
            problems.append(f'Q{n}: no explanation')
            continue
        if key.get(n) != e['ans']:
            problems.append(f'Q{n}: key {key.get(n)} != explanation {e["ans"]}')
        a = 'ABCD'.index(e['ans'])
        if q['options'] and q['options'][a].rstrip('.') != e['text'].rstrip('.'):
            problems.append(f'Q{n}: explanation header text does not match option {e["ans"]}')
        q.update(answer=a, core=e['core'], pearl=e['pearl'],
                 why_not={'ABCD'.index(k): v for k, v in e['why_not'].items()})
    if [q['num'] for q in qs] != list(range(1, len(qs) + 1)):
        problems.append('question numbering not contiguous')
    return {'title': title, 'pre': pre, 'parts': parts, 'doc': doc}, qs, problems
