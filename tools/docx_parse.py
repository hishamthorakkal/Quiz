"""Parse a NEET-SS day docx into portal pages + quiz questions.

Reads the docx XML directly (no third-party packages). Every Word block is kept:
headings, paragraphs (bold/italic/sub/superscript), bullet/numbered lists, tables,
one-cell "callout" boxes and WHAT/WHY/HOW grids. MCQs come from Sections A-C.
"""
import html, re, zipfile
from xml.etree import ElementTree as ET

W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
BLIP = '{http://schemas.openxmlformats.org/drawingml/2006/main}blip'
EMBED = '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed'
DOCPR = '{http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing}docPr'


def esc(s):
    return html.escape(s, quote=False)


class Doc:
    def __init__(self, path):
        z = zipfile.ZipFile(path)
        self.styles = {}
        if 'word/styles.xml' in z.namelist():
            for s in ET.fromstring(z.read('word/styles.xml')).iter(W + 'style'):
                n = s.find(W + 'name')
                self.styles[s.get(W + 'styleId')] = n.get(W + 'val') if n is not None else ''
        self.body = list(ET.fromstring(z.read('word/document.xml')).find(W + 'body'))
        self.zip, self.rels = z, {}
        if 'word/_rels/document.xml.rels' in z.namelist():
            for r in ET.fromstring(z.read('word/_rels/document.xml.rels')):
                self.rels[r.get('Id')] = r.get('Target')

    def images(self, el):
        """Embedded pictures in an element -> [(zip path, alt text)] (only images actually placed in the document)."""
        out, alt = [], ''
        for d in el.iter():
            if d.tag == DOCPR:
                alt = d.get('descr') or d.get('title') or ''
            if d.tag == BLIP and d.get(EMBED) in self.rels:
                out.append(('word/' + self.rels[d.get(EMBED)].lstrip('/').replace('word/', '', 1), alt))
        return out

    def style(self, p):
        ps = p.find(W + 'pPr/' + W + 'pStyle')
        return self.styles.get(ps.get(W + 'val'), ps.get(W + 'val')).lower() if ps is not None else ''


def _on(rp, tag):
    e = rp.find(W + tag) if rp is not None else None
    return e is not None and e.get(W + 'val') not in ('0', 'false')


def text(p):
    return ''.join(t.text or '' for t in p.iter(W + 't')).strip()


def rich(p):
    """Paragraph -> HTML with bold/italic/sub/sup preserved."""
    out = []
    for r in p.iter(W + 'r'):
        t = ''.join((x.text or '') if x.tag == W + 't' else ('\n' if x.tag == W + 'br' else '\t' if x.tag == W + 'tab' else '')
                    for x in r if x.tag in (W + 't', W + 'br', W + 'tab'))
        if not t:
            continue
        s = esc(t).replace('\n', '<br>')
        rp = r.find(W + 'rPr')
        va = rp.find(W + 'vertAlign') if rp is not None else None
        if va is not None and va.get(W + 'val') in ('subscript', 'superscript'):
            s = f"<{'sub' if va.get(W + 'val') == 'subscript' else 'sup'}>{s}</{'sub' if va.get(W + 'val') == 'subscript' else 'sup'}>"
        if _on(rp, 'i'):
            s = f'<em>{s}</em>'
        if _on(rp, 'b'):
            s = f'<strong>{s}</strong>'
        out.append(s)
    h = ''.join(out).strip()
    return re.sub(r'</strong>(\s*)<strong>', r'\1', h)


def is_list(doc, p):
    st = doc.style(p)
    return 'list' in st or p.find(W + 'pPr/' + W + 'numPr') is not None, ('number' in st)


def cell_paras(tc):
    return [p for p in tc.iter(W + 'p') if text(p)]


def shade(tc):
    s = tc.find(W + 'tcPr/' + W + 'shd')
    return (s.get(W + 'fill') or '').upper() if s is not None else ''


GRID_LABELS = ('WHAT', 'WHY', 'HOW', 'RECOGNIZE', 'WHAT NEXT')


def table_block(tbl):
    rows = [tr.findall(W + 'tc') for tr in tbl.findall(W + 'tr')]
    if not rows:
        return None
    ncol = max(len(r) for r in rows)
    # one-cell callout box: label row + body row(s)
    if ncol == 1 and len(rows) >= 2:
        label = text(rows[0][0])
        title = ''
        if '|' in label:
            label, title = [x.strip() for x in label.split('|', 1)]
        body = []
        for r in rows[1:]:
            body += [rich(p) for p in cell_paras(r[0])]
        return {'t': 'callout', 'label': label, 'title': title, 'html': body, 'fill': shade(rows[0][0])}
    if ncol == 1 and len(rows) == 1:
        return {'t': 'callout', 'label': '', 'title': '', 'html': [rich(p) for p in cell_paras(rows[0][0])], 'fill': shade(rows[0][0])}
    # WHAT / WHY / HOW / RECOGNIZE / WHAT NEXT grid (header row form, or label-inside-cell form)
    head = [text(c).upper() for c in rows[0]]
    if len(rows) == 2 and tuple(head) == GRID_LABELS:
        return {'t': 'grid', 'items': [{'label': GRID_LABELS[i], 'html': '<br>'.join(rich(p) for p in cell_paras(c))} for i, c in enumerate(rows[1])]}
    if len(rows) == 1 and all(text(c).upper().startswith(GRID_LABELS[i]) for i, c in enumerate(rows[0])) and len(rows[0]) == 5:
        items = []
        for i, c in enumerate(rows[0]):
            h = '<br>'.join(rich(p) for p in cell_paras(c))
            h = re.sub(r'^<strong>' + re.escape(GRID_LABELS[i]) + r'\s*(<br>\s*)*</strong>\s*(<br>\s*)*', '', h, flags=re.I)
            items.append({'label': GRID_LABELS[i], 'html': h})
        return {'t': 'grid', 'items': items}
    cell = lambda c: '<br>'.join(rich(p) for p in cell_paras(c))
    return {'t': 'table', 'head': [cell(c) for c in rows[0]], 'rows': [[cell(c) for c in r] for r in rows[1:]]}


def blocks_from(doc, elements):
    """Convert a run of body elements (no heading-1s) into blocks grouped under heading-2 sections."""
    sections = [{'title': '', 'blocks': []}]
    lst = None
    for el in elements:
        if el.tag == W + 'p':
            t = text(el)
            for src, alt in doc.images(el):     # pictures (e.g. EEG/aEEG visual stations) become image blocks
                lst = None
                sections[-1]['blocks'].append({'t': 'img', 'src': src, 'alt': alt})
            if not t:
                continue
            st = doc.style(el)
            if st.startswith('heading 2') or st.startswith('heading 3') or st == 'h1x':
                sections.append({'title': t, 'blocks': []})
                lst = None
                continue
            listy, numbered = is_list(doc, el)
            m = re.match(r'^[PR]?(\d+)\.\s+(.+)$', t) if not listy else None   # "1. …", "P1. …" or "R1. …" (recall prompts)
            if listy or m:
                numbered = numbered or bool(m)
                item = rich(el)
                if m:
                    item = re.sub(r'^(<strong>)?[PR]?\d+\.\s+', r'\1', item)
                if lst is None or lst['ordered'] != numbered:
                    lst = {'t': 'list', 'ordered': numbered, 'items': []}
                    sections[-1]['blocks'].append(lst)
                lst['items'].append(item)
                continue
            lst = None
            sections[-1]['blocks'].append({'t': 'p', 'html': rich(el)})
        elif el.tag == W + 'tbl':
            lst = None
            b = table_block(el)
            if b:
                sections[-1]['blocks'].append(b)
    return [s for s in sections if s['title'] or s['blocks']]


SPLIT_H2 = None     # set by build_day.py from extras "split_h2"


def split_h1(doc):
    """Return (title, preface_elements, [(h1_text, elements)])."""
    title, pre, parts, cur = '', [], [], None
    for el in doc.body:
        if el.tag == W + 'p':
            st = doc.style(el)
            if SPLIT_H2 and st.startswith('heading 2') and SPLIT_H2.search(text(el)):
                cur = (text(el), [])
                parts.append(cur)
                continue
            if st == 'title' and not title:
                title = ' '.join(x.text or '' for x in el.iter(W + 't') if True)
                title = re.sub(r'\s+', ' ', ''.join((x.text or '') if x.tag == W + 't' else ' ' for x in el.iter() if x.tag in (W + 't', W + 'br'))).strip()
                continue
            if st.startswith('heading 1') or st == 'part' or (st == 'title' and re.match(r'^SECTION [A-Z]\b', text(el))):
                # some packs style their part headings "part"; Day 18 five-hour edition styles "SECTION N — …" as Title
                cur = (text(el), [])
                parts.append(cur)
                continue
        (cur[1] if cur else pre).append(el)
    return title, pre, parts


# ---------------------------------------------------------------- MCQs
def set_sizes(n):
    """Quiz-set sizes for n questions (learning mode, contiguous order).

    Default 5 sets of 15. Up to 75 questions: sets of at most 15. 76-100: always 5 sets (15-20 each).
    Over 100: as many sets as needed so none exceeds 20. Sizes differ by at most 1 (larger sets first).
    """
    if n <= 0:
        return []
    k = -(-n // 15) if n <= 75 else 5 if n <= 100 else -(-n // 20)
    base, extra = divmod(n, k)
    return [base + 1 if i < extra else base for i in range(k)]


def split_sets(items):
    out, i = [], 0
    for s in set_sizes(len(items)):
        out.append(items[i:i + s])
        i += s
    return out


def compose_explanation(q):
    """Core reasoning + 'Why not the others' with the CURRENT option letters (works after shuffling)."""
    expl = q['core']
    if q['why_not']:
        expl += (' Why not the others (added — not from source): ' if q.get('why_not_added') else ' Why not the others: ') + '; '.join(f"{'ABCD'[i]}. {q['options'][i]} — {v}" for i, v in sorted(q['why_not'].items()))
    return expl


def shuffle_options(qs, seed):
    """Shuffle each question's options once (deterministic per seed).

    Correct answers end up evenly spread over A-D, never more than 3 identical letters in a row,
    and never in a repeating 4-letter cycle. why_not reasons follow their option.
    """
    import random
    rng = random.Random(seed)
    n = len(qs)
    while True:
        targets = [i % 4 for i in range(n)]
        rng.shuffle(targets)
        runs = max(len(m.group(0)) for m in re.finditer(r'(.)\1*', ''.join(map(str, targets)))) if n else 0
        cyclic = n >= 8 and all(targets[i] == targets[i % 4] for i in range(n))
        if runs <= 3 and not cyclic:
            break
    for q, t in zip(qs, targets):
        old = list(range(4))
        others = [i for i in old if i != q['answer']]
        rng.shuffle(others)
        order = others[:t] + [q['answer']] + others[t:]          # order[new_index] = old_index
        q['srcAnswer'] = 'ABCD'[q['answer']]
        q['srcOptions'] = list(q['options'])          # document order (extras keyed by source letter); not written to the quiz data
        correct_text = q['options'][q['answer']]
        q['options'] = [q['options'][i] for i in order]
        q['why_not'] = {order.index(i): v for i, v in q['why_not'].items()}
        q['answer'] = t
        assert q['options'][t] == correct_text
        q['explanation'] = compose_explanation(q)
    return qs


# ----
BOILERPLATE = ('represents a different diagnosis or intervention', 'Not the single best answer for this exact decision point',
               'would require a different clinical or data pattern', 'This stage does not match the severity pattern in the stem',
               'This numerical choice results from a unit, decimal, frequency or fluid-allocation error',
               'This option proposes “', 'This prioritizes “', 'This delays or de-escalates care despite',
               'Although superficially plausible, this choice conflicts', 'This would fit a different clinical setting',
               'Distractor revised to be closer to the tested concept',
               'Does not best fit the required localization', 'Less appropriate in the specified vignette',   # Day 25 placeholders
               'Supported by decisive stem findings',
               'full adversarial second-best review pending')                                                  # Day 35 placeholder
RETEST = re.compile(r'^EXTRA NOTEBOOK RETEST\b', re.I)
RETEST_LABEL = re.compile(r'^EXTRA NOTEBOOK RETEST\s*[—–-]\s*NOT PART OF (?:THE )?(?:BASE )?\d+(?: MCQS)?\s*[.:]?\s*(?:[—–-]\s*)?', re.I)


def parse_calc(sections):
    """CALCULATION DRILL sections ("1. Feed volume" + Data/question, Formula/substitution/final answer, Trap)
    -> [{num, title, question, working, trap, answer, unit}]. The answer is the last "= <number> <unit>" of the working."""
    out = []
    titles = {}
    for s in sections:
        for b in s['blocks']:
            if b['t'] == 'table' and len(b['head']) >= 3 and re.search(r'problem', re.sub(r'<[^>]+>', '', b['head'][1]), re.I):
                for r in b['rows']:
                    plain = [html.unescape(re.sub(r'<[^>]+>', '', c)).strip() for c in r]
                    bold = re.findall(r'<strong>(.*?)</strong>', r[2]) or [plain[2]]
                    n = re.match(r'^\s*D?(-?[0-9]+(?:\.[0-9]+)?)\s*(%|[A-Za-zµ/]+(?:/[A-Za-z]+)*)?', html.unescape(re.sub(r'<[^>]+>', '', bold[-1])))
                    out.append({'num': len(out) + 1, 'title': f'Problem {plain[0]}', 'question': plain[1], 'working': plain[2],
                                'trap': plain[3] if len(plain) > 3 else '', 'answer': float(n[1]) if n else 0.0,
                                'unit': (n[2] or '') if n else '', 'tol': None})
    if out:
        return out
    for s in sections:
        for b in s['blocks']:
            t = html.unescape(re.sub(r'<[^>]+>', '', b.get('html', ''))) if b['t'] == 'p' and isinstance(b.get('html'), str) else ''
            m = re.match(r'^Drill (\d+)\.\s*(.+?)\s*[—–-]\s*Data/question:', t)
            if m:
                titles[int(m[1])] = m[2].strip()
    for s in sections:
        for b in s['blocks']:
            items = b.get('items', []) if b['t'] == 'list' else [b['html']] if b['t'] == 'p' and isinstance(b.get('html'), str) else []
            for i, it in enumerate(items):
                t = html.unescape(re.sub(r'<[^>]+>', '', it))
                dn = re.match(r'^Drill (\d+)\.\s*', t)
                if dn:
                    t = re.sub(r'^Drill \d+\.\s*Data:', 'Data/question:', t)
                k = re.match(r'^Data/question:\s*(.+?)\s*Formula:\s*(.+?)\s*Substitution:\s*(.+?)\s*Final answer:\s*(.+?)\s*Trap:\s*(.+)$', t)
                if not k:
                    continue
                q, formula, sub, final, trap = (x.strip() for x in k.groups())
                n = re.match(r'^\s*(-?[0-9]+(?:\.[0-9]+)?)\s*(?:±\s*([0-9.]+))?\s*(%|[A-Za-zµ/]+(?:/[A-Za-z]+)*)?\s*(?:±\s*([0-9.]+))?', final)
                if not n:
                    raise SystemExit(f'Calculation Drill {i + 1}: no numeric final answer in "{final}"')
                out.append({'num': len(out) + 1, 'title': (titles.get(int(dn[1])) if dn else None) or re.sub(r'\?$', '', q.rsplit(':', 1)[-1]).strip() or f'Problem {len(out) + 1}',
                            'question': q, 'working': f'Formula: {formula} Substitution: {sub} Final answer: {final}',
                            'trap': trap, 'answer': float(n[1]), 'unit': (n[3] or '').strip(), 'tol': float(n[2] or n[4]) if (n[2] or n[4]) else None})
        m = re.match(r'^(\d+)\.\s*(.+)$', s['title']) or re.match(r'^Drill (\d+)()\s*$', s['title'])
        if not m:
            continue
        g = {}
        for b in s['blocks']:
            t = html.unescape(re.sub(r'<[^>]+>', '', b.get('html', '') if isinstance(b.get('html'), str) else ''))
            k = re.match(r'^(Data & question|Formula, substitution, units & arithmetic|Final answer|Common trap)\s*:\s*(.+)$', t, re.I)
            if k:
                g[k[1].lower()] = k[2].strip()
        if g.get('data & question') and g.get('final answer'):
            n = re.match(r'^\s*(-?[0-9]+(?:\.[0-9]+)?)\s*(%|[A-Za-zµ/]+(?:/[A-Za-z]+)*)?', g['final answer'])
            out.append({'num': int(m[1]), 'title': m[2].strip() or f'Drill {m[1]}', 'question': g['data & question'],
                        'working': f"{g.get('formula, substitution, units & arithmetic', '')} Final answer: {g['final answer']}".strip(),
                        'trap': g.get('common trap', ''), 'answer': float(n[1]) if n else 0.0, 'unit': (n[2] or '') if n else '', 'tol': None})
            continue
        f = {}
        for b in s['blocks']:
            t = html.unescape(re.sub(r'<[^>]+>', '', b.get('html', '') if isinstance(b.get('html'), str) else ''))
            k = re.match(r'^(Data/question|Formula/substitution/final answer|Trap)\s*:\s*(.+)$', t, re.I)
            if k:
                f[k[1].lower()] = k[2].strip()
        work = f.get('formula/substitution/final answer', '')
        nums = re.findall(r'=\s*([0-9]+(?:\.[0-9]+)?)\s*((?:mg|g|mL|kcal|mmol|mEq|µg|mcg|kg|L|min|h|%)[A-Za-z/]*)', work)
        if not f.get('data/question') or not nums:
            raise SystemExit(f'Calculation Drill {m[1]}: could not read the question or a numeric answer')
        out.append({'num': int(m[1]), 'title': m[2].strip(), 'question': f['data/question'], 'working': work,
                    'trap': f.get('trap', ''), 'answer': float(nums[-1][0]), 'unit': nums[-1][1]})
    return out

LEVELS = {'basic', 'clinical', 'conceptual', 'high', 'integrated', 'applied', 'advanced', 'recall', 'application', 'analysis', 'retest'}


def strip_option(q, letter, s, fixed, label):
    """Drop a repeated option text (and an optional label such as "Reason:") from the start of an explanation line."""
    s = s.strip()
    opt = q['options'][int('ABCD'.index(letter))] if len(q['options']) == 4 else ''
    if opt and s.startswith(opt):
        s = s[len(opt):].lstrip('.:— ').strip()
    elif opt:
        fixed.append(f"Q{q['num']}: explanation wording differs from option {letter}")
    if label:
        s = re.sub(r'^(?:' + label + r')\s*', '', s)
    return s


def v14_reasons(q, s, problems):
    """V14 rebuilt editions: "A: KEY | B: reason | C: reason | D: reason" (the keyed letter says KEY or is absent)."""
    for seg in re.split(r'\s*\|\s*(?=[A-D]: )', s.strip()):
        ms = re.match(r'^([A-D]):\s*(.+)$', seg.strip())
        if not ms:
            continue
        if ms[1] == q['ans']:
            if ms[2].strip() != 'KEY':
                problems.append(f"Q{q['num']}: reason given for the keyed option {ms[1]}")
            continue
        if ms[2].strip() == 'KEY':
            problems.append(f"Q{q['num']}: audit marks {ms[1]} as KEY, key {q['ans']}")
            continue
        q['why_not'][ms[1]] = ms[2].strip()


def parse_inline_v5(doc, parts):
    """Days 36–41 (Nov 2026 "Examiner REVIEW EDITION" family). Returns (qs, problems, stats) or None.

    Questions: "Q001  [D33-Q57]  stem" (Day 36, booklet ID), "Q001 [Basic] stem" (Days 37–39; a tag that is not a
    difficulty level — "[ALL]", "[Wilms]" — names the topic and is dropped), "D40-Q01 [Topic] stem" / "D41-P01 [Topic] stem";
    notebook retests "RT01  [ERR-D17-Q44]  stem" (numbered after the base questions). Keys and reasons:
      "Key: A — core" / "Key: A | core" (37/38), "Provisional key: A. core | Other options: …" (39), "Provisional key: B. core"
      + "A audit: reason" (40), "Provisional key: A — core" (41); Day 36 keeps them in a separate part:
      "Q001  D33-Q57  |  Clinical  |  KEY A", "Stem: …", "A (correct): …" / "B (not best): …", and
      "RT01 [ERR-D17-Q44] — KEY B. core".
    Generic distractor lines ("Distractor audit:", "Option audit:", "Distractor review:", "Other options: …") are dropped.
    """
    paras = [(h, el) for h, els in parts for el in els if el.tag == W + 'p']
    keyrx = re.compile(r'^(?:Key:\s*[A-D]\s*[—–|-]|(?i:provisional (?:key|answer)):?\s*[A-D]\s*[.:—–-]|Answer:\s*[A-D]\s*[—–]|D\d+-Q\d+:\s*[A-D]\s*[—–]|Q\d+\s+D\d+-[QR]\d+\s*\|.*\|\s*KEY [A-D]\s*$'
                       r'|D\d+-Q\d+\s*\|\s*Provisional key [A-D]:|D\d+-Q\d+\s+\|\s+Answer [A-D]:|Best answer:\s*[A-D]\s*[—–])')   # Days 44–52 variants; Day 56 "D56-Q001 | Provisional key D: …"; Day 58 "D58-Q001  |  Answer D: …"; Days 59–65 "Best answer: C — …"
    if not any(keyrx.match(text(el)) for _, el in paras):
        return None
    qs, by, problems, fixed = [], {}, [], []
    cur, tgt, part = None, None, None
    nbase = 0
    table_key = {}
    for h, el in paras:
        t = text(el)
        if h is not part:
            part, cur, tgt = h, None, None
        m = (re.match(r'^Q(\d+)\s+\[(D\d+-[QR]\d+)\]\s+(\S.+)$', t) or re.match(r'^Q(\d+)\s+\[([^\]]+)\]\s+(\S.+)$', t)
             or re.match(r'^D\d+R?-[QP](\d+)\s+\[([^\]]+)\]\s+(\S.+)$', t))     # Day 55 "D55R-Q001 [Topic] stem"
        rt = (re.match(r'^RT(\d+)\s+\[ERR-D(\d+)-Q(\d+)\]\s+(?![—–-]\s*KEY\b)(\S.+)$', t)
              or re.match(r'^D\d+R-R(\d+)\s+\[ERR-D(\d+)-Q(\d+)\]\s+(\S.+)$', t))           # Day 55 "D55R-R01 [ERR-D17-Q44] stem"
        # Day 52: heading "RET-D52-01 | source ERR-D5-Q34 | DOPE / equipment failure", stem in the next paragraph
        r52 = re.match(r'^RET-D\d+-(\d+)\s*\|\s*source\s+(?:ERR|CALC)-D(\d+)-([QC])(\d+)\s*\|\s*(.+)$', t)
        if r52:
            src = f"Day {r52[2]} {'Q' if r52[3] == 'Q' else 'C'}{r52[4]} — {r52[5].strip()}"
            rt = [None, r52[1], None, None, '']
            rt_src = src
        else:
            rt_src = rt and f'Day {rt[2]} Q{rt[3]}'
        if m or rt:
            if m:
                tag, q_ = m[2].strip(), m[3].strip()      # Day 44 "[PID | High-difficulty]": a level may follow the topic after "|"
                mt = re.match(r'^(?:NEW-)?D\d+-[QR]\d+$', tag) and re.match(r'^\[([^\]]*)\]\s+(\S.+)$', q_)
                if mt:                  # Days 60–61 "Q001 [D35-Q075]  [KD | Discriminator] stem": topic/level tag after the source ID
                    tag, q_ = mt[1].strip(), mt[2]
                lev = next(('High' if x.lower() == 'high-difficulty' else x for x in (p_.strip() for p_ in re.split(r'[|;]', tag))   # Day 58 "[CP; High-difficulty]"
                            if x.lower() in LEVELS or x.lower() == 'high-difficulty'), '')
                cur = {'num': int(m[1]), 'level': lev, 'question': q_, 'options': [], 'ans': None, 'core': '', 'why_not': {}, 'pearl': ''}
                nbase = max(nbase, cur['num'])
            else:
                cur = {'num': nbase + int(rt[1]), 'level': '', 'question': rt[4].strip(), 'options': [], 'ans': None, 'core': '',
                       'why_not': {}, 'pearl': '', 'retest_from': rt_src, 'rt': int(rt[1])}
            if cur['num'] in by:
                problems.append(f"Q{cur['num']}: numbered twice")
            by[cur['num']] = cur
            qs.append(cur)
            tgt = cur
            continue
        if cur is not None and not cur['question'] and not cur['options'] and not re.match(r'^[A-D]\.\s', t):
            cur['question'] = t.strip()          # Day 52 retest: stem paragraph under the heading
            continue
        mo = cur is not None and len(cur['options']) < 4 and re.match(r'^([A-D])\.\s+(.+)$', t)
        if mo:
            if 'ABCD'[len(cur['options'])] != mo[1]:
                problems.append(f"Q{cur['num']}: option {mo[1]} out of order")
            cur['options'].append(mo[2].strip())
            continue
        # Day 56 key table "D56-Q001 D  D56-Q002 B  …" (cross-checked below) and explanation list
        # "D56-Q001 | Provisional key D: <option>. Clinical reasoning (V14 rebuilt): core" + "A not selected — <option>. reason" lines
        if re.match(r'^(?:D\d+-Q\d+ [A-D]\s+)+D\d+-Q\d+ [A-D]$', t) or re.match(r'^(?:Q\d+ [A-D]\s+)+Q\d+ [A-D]$', t):   # Day 57 "Q001 A  Q002 C …"
            for n_, a_ in re.findall(r'(?:D\d+-)?Q(\d+) ([A-D])', t):
                table_key[int(n_)] = a_
            continue
        if re.match(r'^(?:\d{3}:[A-D]\s+)*\d{3}:[A-D]$', t):     # Days 59–65 key grid "001:C    002:D …"
            for n_, a_ in re.findall(r'(\d{3}):([A-D])', t):
                table_key[int(n_)] = a_
            continue
        mk = re.match(r'^Q(\d+)\s+•\s+\S+\s+•\s+key ([A-D])$', t)
        if mk:     # Days 59–65 V2 explanation heading "Q001 • D31-Q069 • key D"; "Best answer:", "B — not best: …", "Exam pearl:" follow
            tgt = by.get(int(mk[1]))
            if not tgt:
                problems.append(f'explanation for unknown Q{mk[1]}')
                continue
            tgt['ans'] = mk[2]
            continue
        mk = re.match(r'^D\d+-Q(\d+)\s*\|\s*Provisional key ([A-D]):\s*(.+)$', t)
        if mk:
            q_ = by.get(int(mk[1]))
            if not q_:
                problems.append(f'explanation for unknown Q{mk[1]}')
                continue
            q_['ans'] = mk[2]
            head, *nots = re.split(r'(?=[A-D] not selected — )', mk[3])
            q_['core'] = strip_option(q_, mk[2], head, fixed, r'Clinical reasoning(?: \([^)]*\))?:')
            for seg in nots:
                ms = re.match(r'^([A-D]) not selected — (.+)$', seg.strip())
                if ms and ms[1] != mk[2]:
                    q_['why_not'][ms[1]] = strip_option(q_, ms[1], ms[2], fixed, '')
            continue
        # Day 36 key part: "Q001  D33-Q57  |  Clinical  |  KEY A" / "RT01 [ERR-D17-Q44] — KEY B. core"
        mk = re.match(r'^Q(\d+)\s+D\d+-[QR]\d+\s*\|\s*([^|]+?)\s*\|\s*KEY ([A-D])\s*$', t)
        if mk:
            tgt = by.get(int(mk[1]))
            if not tgt:
                problems.append(f'key for unknown Q{mk[1]}')
                continue
            tgt['ans'] = mk[3]
            lev = mk[2].strip()
            tgt['level'] = tgt['level'] or ('High' if lev.lower() == 'high-difficulty' else lev if lev.lower() in LEVELS else '')
            continue
        mk = re.match(r'^D\d+-Q(\d+):\s*([A-D])\s*[—–]\s*(.+)$', t)
        if mk:     # Day 52 key part: "D52-Q001: C — Moderate preterm. Moderate preterm is 32+0 through 33+6 weeks."
            tgt = by.get(int(mk[1]))
            if not tgt:
                problems.append(f'key for unknown Q{mk[1]}')
                continue
            tgt['ans'] = mk[2]
            opt = tgt['options'][int('ABCD'.index(mk[2]))] if len(tgt['options']) == 4 else ''
            rest = mk[3].strip()
            if opt and rest.startswith(opt):
                rest = rest[len(opt):].lstrip('. ').strip()
            elif opt:
                fixed.append(f"Q{tgt['num']}: key-part option wording differs from option {mk[2]}")
            tgt['core'] = rest
            continue
        mk = re.match(r'^D\d+-Q(\d+)\s+\|\s+Answer ([A-D]):\s*(.+)$', t)
        if mk:     # Day 58 V2: "D58-Q001  |  Answer D: <option>" + "Correct reasoning:", "B — <option>: reason", "Exam pearl:"
            tgt = by.get(int(mk[1]))
            if not tgt:
                problems.append(f'key for unknown Q{mk[1]}')
                continue
            tgt['ans'] = mk[2]
            if strip_option(tgt, mk[2], mk[3], fixed, ''):
                fixed.append(f"Q{tgt['num']}: explanation heading differs from option {mk[2]}")
            continue
        mk = re.match(r'^RT(\d+)\s*\[ERR-D\d+-Q\d+\]\s*[—–-]\s*KEY ([A-D])\.\s*(.+)$', t)
        if mk:
            tgt = next((q for q in qs if q.get('rt') == int(mk[1])), None)
            if not tgt:
                problems.append(f'key for unknown RT{mk[1]}')
                continue
            tgt['ans'], tgt['core'] = mk[2], mk[3].strip()
            continue
        mc = re.search(r'distractor critiques', h or '', re.I) and re.match(r'^D\d+-Q(\d+)\s*[—–]\s*(.+)$', t)
        if mc:     # Day 43 "D43-Q08 — A reason; B reason; D reason" (keyed letter's remark, e.g. "so D is correct", skipped)
            q_ = by.get(int(mc[1]))
            if not q_:
                problems.append(f'critique for unknown Q{mc[1]}')
                continue
            for seg in re.split(r'(?:;|\.)\s+(?=[A-D]\s)', mc[2]):
                mj = re.match(r'^([A-D])\s+(.+?)\s+and\s+([A-D])\s+(.+)$', seg.strip())
                if mj and mj[1] != q_['ans'] and mj[3] != q_['ans']:   # "B TSH and D renin are not indicators of …" — one remark for both
                    r_ = f'{mj[2]} and {mj[4]}'.rstrip('.;') + '.'
                    q_['why_not'][mj[1]] = q_['why_not'][mj[3]] = r_[0].upper() + r_[1:]
                    continue
                ms = re.match(r'^([A-D])\s+(.+)$', seg.strip())
                if not ms or ms[1] == q_['ans']:
                    continue
                r_ = re.sub(r'\.?\s*[^.;]*\bso [A-D] is correct\.?$', '', ms[2]).strip().rstrip('.;') + '.'
                q_['why_not'][ms[1]] = r_[0].upper() + r_[1:]
            continue
        if tgt is None:
            continue
        if re.match(r'^Stem:\s*', t):
            if re.sub(r'\s+', ' ', t[5:].strip()) != re.sub(r'\s+', ' ', tgt['question']):
                fixed.append(f"Q{tgt['num']}: key-part stem differs from the question wording")
            continue
        mk = re.match(r'^([A-D]) \((correct|not best)\):\s*(.+)$', t)
        if mk:
            if mk[2] == 'correct':
                if mk[1] != tgt['ans']:
                    problems.append(f"Q{tgt['num']}: option marked correct {mk[1]} != KEY {tgt['ans']}")
                tgt['core'] = mk[3].strip()
            elif not any(b in mk[3] for b in BOILERPLATE):
                tgt['why_not'][mk[1]] = mk[3].strip()
            continue
        # "Provisional key: A." / "Provisional answer: A." / "Key: A —" / Day 44 "PROVISIONAL KEY D —" / Day 46 "Answer: D —" /
        # Day 49 "Provisional key D." (no colon) / Day 50 "Provisional answer C:"
        mk = (re.match(r'^(?i:provisional key|provisional answer|key):?\s*([A-D])\s*[.:—–|-]\s*(.+)$', t)
              or re.match(r'^Answer:\s*([A-D])\s*[—–]\s*(.+)$', t))
        if mk:     # Day 42 "Provisional answer: B. core. Four-option second-best audit … remain pending." (status tail dropped)
            tgt['ans'] = mk[1]
            core = re.split(r'\s*\|\s*(?:Other options|Source):', mk[2])[0].strip()   # Day 43 "| Source: … PENDING." dropped
            core = re.split(r'\s*(?:COMPETING OPTIONS\b|Second-best alternatives:)', core)[0].strip()   # Days 44, 50 audit tails
            core = re.sub(r'^Rationale:\s*', '', core)                                                  # Day 47
            tgt['core'] = re.sub(r'\s*Four-option second-best audit[^.]*pending\.?\s*$', '', core).strip()
            if tgt.get('rt'):    # Day 55 retest "Key D: core. Current retest status PENDING learner attempt."
                tgt['core'] = re.sub(r'\s*Current retest status[^.]*\.?$', '', tgt['core']).strip()
            # Days 53–55 V14 rebuilt editions: "<option>. Reason: core" (53), "<option>. Clinical rationale / option audit
            # (V14 rebuilt): core Distractors — B: reason | C: …" (54), "<option>: core Distractors (V14 rebuilt) — A: …" (55)
            v14 = re.match(r'^(.*?)\s+Distractors(?: \(V14 rebuilt\))? — ((?:[A-D]: .*))$', tgt['core'])
            opt = tgt['options'][int('ABCD'.index(mk[1]))] if len(tgt['options']) == 4 else ''
            if v14 or (opt and re.match(re.escape(opt) + r'\.\s+Reason:\s', tgt['core'])):
                body = v14[1] if v14 else tgt['core']
                tgt['core'] = strip_option(tgt, mk[1], body, fixed, r'Reason:|Clinical rationale / option audit \(V14 rebuilt\):')
                if v14:
                    v14_reasons(tgt, v14[2], problems)
            continue
        mk = re.match(r'^Best answer:\s*([A-D])\s*[—–]\s*(.+)$', t)
        if mk:          # Days 59–65 V2: "Best answer: C — <option>. core"
            if mk[1] != tgt.get('ans'):
                problems.append(f"Q{tgt['num']}: best answer {mk[1]} != heading key {tgt.get('ans')}")
            tgt['ans'] = mk[1]
            tgt['core'] = strip_option(tgt, mk[1], mk[2], fixed, '')
            continue
        mk = re.match(r'^([A-D]) — (correct|not best): (.+)$', t)
        if mk:          # Days 59–65 V2: "C — correct: <option>." / "A — not best: <option>. reason"
            if mk[2] == 'correct':
                if mk[1] != tgt.get('ans'):
                    problems.append(f"Q{tgt['num']}: option marked correct {mk[1]} != key {tgt.get('ans')}")
            elif mk[1] == tgt.get('ans'):
                problems.append(f"Q{tgt['num']}: a why-not reason is given for the keyed option {mk[1]}")
            else:
                tgt['why_not'][mk[1]] = strip_option(tgt, mk[1], mk[3], fixed, '')
            continue
        mk = re.match(r'^(?:Decisive|Correct) reasoning:\s*(.+)$', t)
        if mk:          # Days 57/58 V2: core reasoning under the "D57-Q001: C — <option>" / "D58-Q001  |  Answer D: <option>" heading
            tgt['core'] = mk[1].strip()
            continue
        mk = re.match(r'^([A-D]) is inferior:\s*“(.+?)”\s*[—–]\s*(.+)$', t) or re.match(r'^([A-D]) — (.+?): (.+)$', t)
        if mk and len(tgt['options']) == 4 and mk[2] == tgt['options']['ABCD'.index(mk[1])]:
            if mk[1] == tgt['ans']:      # Day 57 "B is inferior: “<option>” — reason"; Day 58 "B — <option>: reason"
                problems.append(f"Q{tgt['num']}: a why-not reason is given for the keyed option {mk[1]}")
            else:
                tgt['why_not'][mk[1]] = mk[3].strip()
            continue
        mk = re.match(r'^Exam pearl:\s*(.+)$', t)
        if mk and tgt.get('ans'):        # Days 57/58 V2 explanation pearl
            tgt['pearl'] = mk[1].strip()
            continue
        mk = re.match(r'^(?:Distractor audit|Focused option-by-option critique) \(V14 rebuilt[^)]*\):\s*(.+)$', t)
        if mk:          # Day 53 V14: "Distractor audit (V14 rebuilt): A: KEY | B: reason | C: reason | D: reason"
            v14_reasons(tgt, mk[1], problems)
            continue
        mk = re.match(r'^([A-D]) audit:\s*(.+)$', t)
        if mk:          # Day 40: one line per option; the keyed one starts "Correct:"
            if re.match(r'^Correct\b', mk[2]):
                if mk[1] != tgt['ans']:
                    problems.append(f"Q{tgt['num']}: audit marks {mk[1]} correct, key {tgt['ans']}")
            else:
                tgt['why_not'][mk[1]] = mk[2].strip()
            continue
        if re.match(r'^(Distractor audit|Option audit|Distractor review|Original source|Notebook status before)\b', t):
            continue
    for n_, a_ in table_key.items():     # Day 56 separate key table vs explanation list
        q_ = by.get(n_)
        if not q_:
            problems.append(f'key table: unknown Q{n_}')
        elif q_['ans'] != a_:
            problems.append(f"Q{n_}: key table {a_} != explanation key {q_['ans']}")
    out = []
    for q in sorted(qs, key=lambda q: q['num']):
        n = q['num']
        if len(q['options']) != 4:
            problems.append(f"Q{n}: {len(q['options'])} options")
            continue
        if not q['ans']:
            problems.append(f'Q{n}: no key')
            continue
        if not q['core']:
            problems.append(f'Q{n}: no explanation')
        a = 'ABCD'.index(q['ans'])
        if q['ans'] in q['why_not']:
            problems.append(f'Q{n}: a why-not reason is given for the keyed option')
        item = {'num': n, 'level': q['level'], 'question': q['question'], 'options': q['options'], 'answer': a, 'core': q['core'],
                'why_not': {'ABCD'.index(k): v for k, v in q['why_not'].items()}, 'pearl': q.get('pearl', '')}
        if 'rt' in q:
            item['retest'] = {'stage': 'R1', 'from': q['retest_from']}
        item['explanation'] = compose_explanation(item)
        out.append(item)
    nums = [q['num'] for q in out]
    if nums != list(range(1, len(nums) + 1)):
        problems.append('question numbering not contiguous')
    if len(set(q['question'] for q in out)) != len(out):
        problems.append('duplicate question stems')
    stats = {'mcq': len(qs), 'key': sum(1 for q in qs if q['ans']), 'explanations': sum(1 for q in qs if q['core']), 'built': len(out),
             'source_fixes': fixed, 'pearls_relabelled': [], 'why_not_kept': sum(1 for q in out if q['why_not'])}
    return out, problems, stats


def parse_mcqs(doc, parts, aliases=None):
    v5 = parse_inline_v5(doc, parts)
    if v5 is not None:
        return v5
    find = lambda pat: next((els for h, els in parts if re.match(pat, h, re.I)), None)
    # Questions: the first "SECTION A/B" part that really holds "1. [Level] …" / "Qn. …" lines (some documents
    # also name study-note parts "SECTION A — …"); explanations: SECTION C.
    has_q = lambda els: sum(1 for el in els if el.tag == W + 'p' and (re.match(r'^Q?\d+\.\s*(\[|\S)', text(el)) or re.match(r'^Q\d+\s+\[', text(el))
                                                        or re.match(r'^Q\d+\s*[—–-]\s*Spaced revision\b', text(el), re.I)
                                                        or re.match(r'^[QR]\d+\s{2,}[^|\s]', text(el))
                                                        or re.match(r'^[QR]\d+\s*\|', text(el))
                                                        or re.match(r'^RT\d+\s+\[Retest\]\s*$', text(el))
                                                        or re.match(r'^[BVR]\d{3}\s*\||^D\d+-(?:Q|RT)\d+\s{2,}', text(el)))) >= 5 and \
        any(el.tag == W + 'p' and re.match(r'^[A-D]\.\s', text(el)) for el in els)
    A = next((els for h, els in parts if re.match(r'^SECTION A', h, re.I) and has_q(els)), None)
    B, C = find(r'^SECTION B'), find(r'^SECTION C')
    named = next((els for h, els in parts if re.search(r'question booklet|\bmcqs?\b|questions\b|revision test', h, re.I)
                  and not re.search(r'explanation|(?<!best )answer(?!s withheld| before)', h, re.I) and has_q(els)), None)   # Day 30: "(single best answer)"
    if A is not None and B is not None and has_q(B) and not any(el.tag == W + 'tbl' for el in B):
        A, B = A + B, None             # Day 18: base MCQs in Section A, notebook retests in Section B
    if A is None and named is not None and (B is None or not has_q(B)):
        A, B = named, None
        for els in [els for h, els in parts if re.match(r'^\d+\.\s*Part [B-Z]\s*—', h, re.I) and not re.search(r'retest', h, re.I)
                    and els is not named and has_q(els)]:
            A = A + els        # Day 32: "11. Part B — 50 mixed nephrology revision MCQs" after Part A
        # Day 19: notebook retests ("R01  stem") in their own part after the base MCQs
        rp = next((els for h, els in parts if re.search(r'notebook (?:mcq )?retests|error-notebook retests', h, re.I) and not re.search(r'answer', h, re.I)
                   and els is not named), None)
        if rp is not None:
            A = A + rp
    elif A is not None:
        # Day 25: "SECTION A2 | Separate notebook retests" after "SECTION A | Question paper"
        rp = next((els for h, els in parts if re.match(r'^SECTION A2\b', h, re.I) and re.search(r'retest', h, re.I)), None)
        if rp is not None and rp is not A:
            A = A + rp
    expl = next((els for h, els in parts if re.search(r'explanation', h, re.I)), None)
    if expl is None:   # Day 19: "Full A/B/C/D rationale — every base MCQ" + "Notebook retest answers …"
        ex_parts = [els for h, els in parts if re.search(r'\brationales?\b|retest answers', h, re.I)]
        expl = [el for els in ex_parts for el in els] or None
    if expl is not None:
        rx = [els for h, els in parts if re.search(r'retest explanation|retest answer key', h, re.I) and els is not expl]   # Day 25: separate retest part
        C = expl + [el for els in rx for el in els] if rx else expl
    if A is None and B is not None and has_q(B) and not any(el.tag == W + 'tbl' for el in B) and \
            any(el.tag == W + 'p' and re.match(r'^Q\d+\.', text(el)) for el in B):
        A, B = B, None                 # questions are in Section B; answer key comes from Section C
    # Days 30/34: the key and option reasons are printed under each question ("ANSWER: B  |  …" / "KEY C  |  …");
    # the question part is then also the explanation part
    inline = any(el.tag == W + 'p' and re.match(r'^(ANSWER:?\s*[A-D]\s*[|:]|KEY [A-D]\s*\||Answer:\s*[A-D]\.\s)', text(el)) for el in A or [])   # Day 35 "Answer: C. <option>"
    if inline:
        C = A
    problems, qs, cur, fixed = [], [], None, []
    pending_retest = False
    rbase = 0          # Day 19: retest "R01" is numbered after the last base question (R01 -> Q76)
    ids = {}           # Day 32: booklet IDs "B001" / "V001" / "R001" -> running question number
    for el in A or []:
        if el.tag != W + 'p':
            continue
        if cur is not None:
            for src, _ in doc.images(el):          # picture placed with the question in the document
                cur['doc_img'] = src
        t = text(el)
        if inline:
            mi = re.match(r'^Q(\d+)\s{2,}\[([^\]]+)\]\s{2,}(\S.+)$', t)
            if mi:     # "Q01  [Basic]  stem" / Day 34 "Q001  [D34-R01]  stem" (booklet ID; R = notebook retest)
                bid = re.match(r'^D\d+-([QR])\d+$', mi[2])
                cur = {'num': int(mi[1]), 'level': '' if bid else mi[2].strip(), 'question': mi[3].strip(), 'options': [],
                       'retest': bool(bid) and bid[1] == 'R'}
                qs.append(cur)
                continue
            mi = re.match(r'^RT(\d+)\s+Original:\s*ERR-\S+\s*[—–-]\s*(Day\s*\d+\s*Q\d+\s*[—–-]\s*.+?)\s*\|\s*(.*)$', t)
            if mi:     # Day 30: "RT01  Original: ERR-D8-Q41 — Day 8 Q41 — name  |  R2 catch-up" (tracked, not shown), stem below
                rbase = max([rbase] + [q_['num'] for q_ in qs if not q_['retest']])
                st = re.search(r'\b(R\d)\b', mi[3])
                cur = {'num': int(mi[1]) + rbase, 'level': '', 'question': '', 'options': [], 'retest': True,
                       'retest_from': mi[2].strip(), 'stage': st[1] if st else 'R1'}
                qs.append(cur)
                continue
            mi = cur is not None and re.match(r'^Source:.*\bOriginal error:\s*ERR-D(\d+)-Q(\d+)', t)
            if mi:     # Day 34 retest caption "Source: NB  |  Original error: ERR-D15-Q61  |  Stage: …"
                cur['retest_from'] = f'Day {mi[1]} Q{mi[2]}'
                continue
            mi = cur is not None and re.match(r'^Source:.*\bDifficulty:\s*(.+)$', t)
            if mi:     # Day 34 caption "Source: CE  |  Domain: Celiac  |  Difficulty: Basic"
                cur['level'] = mi[1].strip()
                continue
            if cur is not None and len(cur['options']) == 4:
                continue       # key, option reasons, source/status lines: read in the explanation pass
        m32 = doc.style(el).startswith('heading') and re.match(r'^([BVR])(\d{3})\s*\|\s*([^|]+?)\s*\|\s*(.+)$', t)
        if m32:    # Day 32: "B001  |  Basic  |  CKD", "V001  |  Integrated revision  |  D29", "R001  |  Clinical  |  Notebook retest"
            if not any(k[0] == m32[1] for k in ids):
                ids['base', m32[1]] = len(qs)
            n_ = ids['base', m32[1]] + int(m32[2])
            ids[m32[1], int(m32[2])] = n_
            cur = {'num': n_, 'level': m32[3].strip(), 'question': '', 'options': [], 'retest': m32[1] == 'R'}
            qs.append(cur)
            continue
        m31 = re.match(r'^R(\d+)\s+\[Retest[^\]]*\]\s*•\s*ERR-D(\d+)-Q(\d+)\s*$', t)
        if m31:    # Day 31: "R01  [Retest | Error notebook]  •  ERR-D15-Q61", stem below
            rbase = max([rbase] + [q_['num'] for q_ in qs if not q_['retest']])
            cur = {'num': int(m31[1]) + rbase, 'level': '', 'question': '', 'options': [], 'retest': True,
                   'retest_from': f'Day {m31[2]} Q{m31[3]}'}
            qs.append(cur)
            continue
        m33 = re.match(r'^D\d+-(Q|RT)(\d+)\s{2,}(\S.+)$', t)
        if m33:    # Day 33: "D33-Q01  stem" / "D33-RT01  stem"
            if m33[1] == 'Q':
                rbase = max(rbase, int(m33[2]))
            cur = {'num': int(m33[2]) + (rbase if m33[1] == 'RT' else 0), 'level': '', 'question': m33[3].strip(), 'options': [],
                   'retest': m33[1] == 'RT'}
            qs.append(cur)
            continue
        msi = cur is not None and re.match(r'^Source identity:\s*ERR-D(\d+)-Q(\d+)', t)
        if msi:    # Day 33: retest identity under the options (tracked, not shown)
            cur['retest_from'] = f'Day {msi[1]} Q{msi[2]}'
            continue
        if RETEST.match(t) and not RETEST_LABEL.sub('', t).strip():
            # "EXTRA NOTEBOOK RETEST — NOT PART OF THE BASE 120" on its own line: after a stem (no options yet) it
            # belongs to that question; between questions it marks the next one
            if cur is not None and not cur['options']:
                cur['retest'] = True
            else:
                pending_retest = True
            continue
        if cur is not None and re.match(r'^Question-linked\b', t, re.I):
            cur['doc_caption'] = t                 # caption of that picture, not part of the stem
            continue
        m25 = not doc.style(el).startswith('heading') and (re.match(r'^Q(\d+) \[[^\]]+\] (\S.{20,})$', t) or re.match(r'^Q(\d+) ([A-Z][^\[|].{20,})$', t))
        m25 = m25 or re.match(r'^Q(\d+)\s+\[[^\]]+\]\s+(\S.{30,}\?)\s*$', t)   # Day 26: heading "Q01  [Clinical]  <stem ending in ?>"
        mnb = cur is not None and re.match(r'^Notebook:\s*(Day\s*\d+\s*Q\d+)\s*-\s*([^|]+?)\s*\|.*?\bStage\b[^|]*?\b(R\d)\b', t)
        if mnb:     # Day 28: retest identity under the stem (tracked, not shown)
            cur['retest'], cur['retest_from'], cur['stage'] = True, f'{mnb[1]} — {mnb[2]}', mnb[3]
            continue
        mrt = re.match(r'^RT(\d+)\s+\[Retest\]\s*$', t)
        if mrt:    # Day 29: heading "RT01  [Retest]", stem below (numbered after the base questions)
            rbase = max([rbase] + [q_['num'] for q_ in qs if not q_['retest']])
            cur = {'num': int(mrt[1]) + rbase, 'level': '', 'question': '', 'options': [], 'retest': True}
            qs.append(cur)
            continue
        mof = cur is not None and re.match(r'^Original failed item:\s*ERR-\S+\s*[—–-]\s*(Day\s*\d+\s*Q\d+\s*[—–-]\s*.+)$', t)
        if mof:    # Day 29: caption under the retest options (tracked, not shown)
            cur['retest'], cur['retest_from'] = True, mof[1].strip()
            continue
        if m25:    # Day 25: "Q01 [DMD] stem" (topic tag dropped) / "Q76 stem" on one paragraph (single spaces)
            rbase = max(rbase, int(m25[1]))
            cur = {'num': int(m25[1]), 'level': '', 'question': m25[2].strip(), 'options': [], 'retest': False}
            qs.append(cur)
            continue
        mh = doc.style(el).startswith('heading') and not re.search(r'\[', t) and re.match(r'^Q(\d+)\.\s*(.{1,60})$', t)
        if mh:     # Day 24: heading "Q1. Early asymmetry" (topic, not shown) with the stem in the next paragraph
            cur = {'num': int(mh[1]), 'level': '', 'question': '', 'options': [], 'retest': bool(re.search(r'retest', mh[2], re.I))}
            qs.append(cur)
            continue
        m = (re.match(r'^(\d+)\.\s*\[([^\]]+)\]\s*(.+)$', t) or re.match(r'^Q(\d+)\.\s*\[([^\]]+)\]\s*(.+)$', t)
             or re.match(r'^Q(\d+)\.\s*()(.+)$', t)
             or re.match(r'^Q(\d+)\s+\[([^\]]+)\]()\s*(?:\S.*)?$', t)    # Day 17: "Q01  [Level]  Topic" heading, stem below (Day 20: no topic)
             or re.match(r'^Q(\d+)\s*[—–-]\s*(Spaced revision)()\s*$', t, re.I))   # Day 18: "Q76 — Spaced revision" = notebook retest
        m19 = not m and (re.match(r'^([QR])(\d+)\s{2,}([^|\s].*)$', t) or re.match(r'^(R)T(\d+)\s{2,}([^|\s].*)$', t))   # Day 26: "RT01  stem"   # Day 19: "Q01  stem"; "R01  stem" = notebook retest
        m23 = not m and not m19 and (re.match(r'^([QR])(\d+)\s*\|\s*(.+)$', t) or re.match(r'^(R)T(\d+)\s*\|\s*(.+)$', t))   # Day 27: "RT01  |  NOTEBOOK  |  Retest"   # Day 23: "Q01  |  Basic  |  Topic" / "R01  |  ERR-… — Day 16 Q41 — name", stem below
        if m23:
            if m23[1] == 'Q':
                rbase = max(rbase, int(m23[2]))
            lev = next((f.strip() for f in m23[3].split('|') if re.match(r'^\s*(basic|recall|conceptual|clinical|application|high|integrated|core|moderate|advanced)', f, re.I)), '') if m23[1] == 'Q' else ''
            cur = {'num': int(m23[2]) + (rbase if m23[1] == 'R' else 0), 'level': lev, 'question': '', 'options': [], 'retest': m23[1] == 'R'}
            if m23[1] == 'R':          # the original-question label is tracked, never shown
                src = re.sub(r'^ERR-\S+\s*[—–-]\s*', '', m23[3]).strip()
                cur['retest_from'] = re.sub(r'\s*[—–-]\s*OVERDUE\s+R\d\s*$', '', src, flags=re.I)
            qs.append(cur)
            continue
        if m19:
            if m19[1] == 'Q':
                rbase = max(rbase, int(m19[2]))
            cur = {'num': int(m19[2]) + (rbase if m19[1] == 'R' else 0), 'level': '', 'question': m19[3].strip(), 'options': [],
                   'retest': m19[1] == 'R'}
            qs.append(cur)
            continue
        if m:
            stem, retest = m[3].strip(), False
            if RETEST.match(stem):     # "Qn. EXTRA NOTEBOOK RETEST — NOT PART OF THE BASE 75 [— stem]": label dropped
                stem, retest = RETEST_LABEL.sub('', stem).strip(), True
            lev = m[2].split('|')[0].strip()      # Day 31: "[Clinical | STEC-HUS]" (topic not shown)
            if re.search(r'retest|spaced revision', lev, re.I):
                retest, lev = True, ''
            elif re.match(r'^(base|extra[ -]gap[- ]fill|gap[- ]fill|extra)$', lev, re.I):
                lev = ''
            cur = {'num': int(m[1]), 'level': lev, 'question': stem, 'options': [], 'retest': retest or pending_retest}
            pending_retest = False
            qs.append(cur)
            continue
        m = re.match(r'^([A-D])\.\s+(.+)$', t)
        if m and cur:
            if 'ABCD'.index(m[1]) == len(cur['options']) + 1 and cur.get('unlabelled'):
                cur['options'].append(cur.pop('unlabelled'))
                fixed.append(f"Q{cur['num']}: option {'ABCD'[len(cur['options']) - 1]} had no letter label in the document")
            if 'ABCD'.index(m[1]) != len(cur['options']):
                problems.append(f"Q{cur['num']}: option order")
            cur['options'].append(m[2].strip())
        elif t and cur and 0 < len(cur['options']) < 4:
            cur['unlabelled'] = t
        elif t and cur and not cur['options']:
            cur['question'] = (cur['question'] + ' ' + t).strip()
    key, klev = {}, {}
    for el in B or []:
        if el.tag == W + 'tbl':
            for tr in el.findall(W + 'tr'):
                c = [text(tc) for tc in tr.findall(W + 'tc')]
                for i in range(0, len(c) - 1, 3 if len(c) == 3 else 2):
                    if c[i].isdigit():
                        key[int(c[i])] = c[i + 1].strip()
                        if len(c) == 3:
                            klev[int(c[i])] = c[2].strip()
    for el in C or []:
        if el.tag == W + 'p' and re.match(r'^Quick key\b', text(el), re.I):
            for n_, a_ in re.findall(r'\b(\d+)\s*([A-D])\b', text(el)):
                key[int(n_)] = a_
    for h, els in parts:
        if re.search(r'\b(ANSWER|EXAMINER) KEY\b', h, re.I) and not re.search(r'recall', h, re.I) and (not re.search(r'EXPLANATION', h, re.I) or re.match(r'^PART [IVX]+ \|', h)):
            for el in els:
                t_ = text(el) if el.tag == W + 'p' else ' '.join(text(p_) for p_ in el.iter(W + 'p'))
                for n_, a_ in re.findall(r'\bQ(\d+)\s+([A-D])\b', t_) + re.findall(r'\b(\d+)\s*:\s*([A-D])\b', t_):
                    key[int(n_)] = a_
                for l_, n_, a_ in re.findall(r'\b([QR])(\d+)\s*:\s*([A-D])\b', t_):    # Day 19: "Q01:C", "R01:B"
                    key[int(n_) + (rbase if l_ == 'R' else 0)] = a_
                for n_, a_ in re.findall(r'\bQ(\d+)\s+D\d+-[QR]\d+\s+([A-D])\b', t_):        # Day 35: "Q008 | D35-R01 | D | Retest" table
                    key[int(n_)] = a_
                for n_, a_ in re.findall(r'(?<![-\w])RT?(\d+)\s+([A-D])\b', t_):              # Day 23: "R01 D" (not a booklet ID "D35-R01")
                    key[int(n_) + rbase] = a_
                for n_, a_ in re.findall(r'(?:^|\|)\s*(\d+)\s+([A-D])\s*(?=\||$)', t_):     # Day 24: "1 C  |  2 A  |  …"
                    key[int(n_)] = a_
    Q = {q['num']: q for q in qs}
    ex, e, pearl_labels = {}, None, {}
    for el in C or []:
        if inline:
            if el.tag != W + 'p':
                continue
            t = text(el)
            mi = re.match(r'^Q(\d+)\s{2,}\[[^\]]+\]\s{2,}\S', t) or re.match(r'^(RT)(\d+)\s+Original:', t)
            if mi:
                n_ = int(mi[2]) + rbase if mi[1] == 'RT' else int(mi[1])
                q_ = Q.get(n_) or {}
                e = {'ans': None, 'lev': None, 'core': [], 'why_not': {}, 'marked': [], 'q': Q.get(n_), 'day29': True,
                     'retest': bool(q_.get('retest')), 'stage': q_.get('stage')}
                ex[n_] = e
                continue
            if not e:
                continue
            mi = re.match(r'^(?:ANSWER:?\s*([A-D])\s*[|:]|KEY\s+([A-D])\s*\|)', t)
            if mi:     # the reason after the key is repeated on the keyed option's line
                e['ans'] = mi[1] or mi[2]
                continue
            mi = re.match(r'^Answer:\s*([A-D])\.\s*(.+)$', t)
            if mi:     # Day 35: "Answer: C. <option text>" (checked against the option)
                e['ans'], e['restated'] = mi[1], (mi[1], mi[2].strip())
                continue
            mi = re.match(r'^Reason:\s*(.+)$', t)
            if mi:     # Day 35: core reason (repeated word for word on the "Option X — best:" line)
                e['core'].append(mi[1].strip())
                continue
            mi = re.match(r'^Option ([A-D])\s*[—–-]\s*(best|not best):\s*(.+)$', t)
            if mi:     # Day 35: "Option A — not best: …" (placeholder dropped) / "Option C — best: …"
                if mi[2] == 'best':
                    e['marked'].append(mi[1])
                    if mi[3].strip() not in e['core']:
                        e['correct_reason'] = mi[3].strip()
                else:
                    e['labelled'] = True
                    if not any(b in mi[3] for b in BOILERPLATE):
                        e['why_not'][mi[1]] = mi[3].strip()
                continue
            # Day 30 "A — Incorrect: reason" / retests "A: Correct — reason"; Day 34 "Option A: reason" (no label)
            mi = re.match(r'^([A-D])\s*[—:]\s*(Correct|Incorrect)\s*[:—]\s*(.+)$', t) or re.match(r'^Option ([A-D]):()\s*(.+)$', t)
            if mi:
                if mi[2] == 'Correct' or (not mi[2] and mi[1] == e['ans']):
                    e['marked'].append(mi[1])
                    e['correct_reason'] = mi[3].strip()
                else:
                    e['labelled'] = True
                    e['why_not'][mi[1]] = mi[3].strip()
            continue
        if el.tag == W + 'p':
            t = text(el)
            m = re.match(r'^Q(\d+)\.\s*Answer:?\s*([A-D])\s*[—-]\s*(.+)$', t)
            if m:
                e = {'ans': m[2], 'lev': m[3].strip(), 'core': [], 'why_not': {}, 'marked': [], 'q': Q.get(int(m[1]))}
                ex[int(m[1])] = e
                continue
            m = re.match(r'^Q(\d+)\s*[—–-]\s*([A-D])\s*\|', t) or re.match(r'^Q(\d+)\s*•\s*([A-D])\s*•', t) or re.match(r'^Q(\d+)\s*[—–]\s*([A-D])\s*[—–]\s', t) or re.match(r'^Q(\d+)\s*[—–]\s*([A-D])\s*[—–]\s', t) or re.match(r'^Q(\d+)\s*[—–-][^|]*\|\s*Best answer:\s*([A-D])\b', t)   # Day 22 "Q01 — CAE | Best answer: B | …"; Day 20 "Q01 — A | Topic"; Day 21 "Q001 • A • Topic"
            if m:
                e = {'ans': m[2], 'lev': None, 'core': [], 'why_not': {}, 'marked': [], 'q': Q.get(int(m[1]))}
                ex[int(m[1])] = e
                continue
            m = re.match(r'^Q(\d+)\s*[—–-]\s*([A-D])\.\s*(.+)$', t)
            if m:
                e = {'ans': m[2], 'lev': None, 'core': [], 'why_not': {}, 'marked': [], 'q': Q.get(int(m[1]))}
                ex[int(m[1])] = e
                if e['q'] and e['q']['options']['ABCD'.index(m[2])].rstrip('.') != m[3].strip().rstrip('.'):
                    problems.append(f"Q{m[1]}: header answer text does not match option {m[2]}")
                continue
            m = re.match(r'^Q(\d+)\s*[—–-][^|]*\|\s*Best:?\s+([A-D])\s*$', t) or re.match(r'^Q(\d+)\s+Correct:\s*([A-D])\s*\|', t)     # Day 25 "Q1 — DMD | Best B"; Day 26 "Q01  Correct: D  |  Clinical  |  …"
            if m:
                e = {'ans': m[2], 'lev': None, 'core': [], 'why_not': {}, 'marked': [], 'q': Q.get(int(m[1]))}
                ex[int(m[1])] = e
                continue
            m = re.match(r'^Q(\d+)\s*\|\s*[^|]*\|\s*Key\s+([A-D])\s*$', t)     # Day 28: "Q001 | S22 | Key C"
            if m:
                e = {'ans': m[2], 'lev': None, 'core': [], 'why_not': {}, 'marked': [], 'q': Q.get(int(m[1]))}
                ex[int(m[1])] = e
                continue
            m = re.match(r'^RT(\d+)\s*\|\s*(Day\s*\d+\s*Q\d+)\s*-\s*(.+?)\s*\|\s*Key\s+([A-D])\s*$', t)     # Day 28: "RT01 | Day 19 Q6 - name | Key A"
            if m:
                n_ = int(m[1]) + rbase
                e = {'ans': m[4], 'lev': None, 'core': [], 'why_not': {}, 'marked': [], 'q': Q.get(n_), 'retest': True, 'retest_from': f'{m[2]} — {m[3]}'}
                ex[n_] = e
                continue
            if e and e.get('q') and re.sub(r'\s+', ' ', t) == re.sub(r'\s+', ' ', e['q']['question']):   # Day 28: stem repeated under the header
                continue
            if e and re.match(r'^Status:\s', t):
                continue
            m = re.match(r'^Q(\d+)\s*\|\s*Correct:?\s*([A-D])\s*\|\s*(.+)$', t) or re.match(r'^(RT?)(\d{1,2})\s*\|\s*Correct:?\s*([A-D])\s*\|', t)
            if m:      # Day 29: "Q01  |  Correct: C  |  Basic" / "RT01  |  Correct: B  |  Retest"; Day 31 "Q01  |  Correct B  |  topic" / "R01  |  Correct A  |  …"
                rt_ = m[1] in ('R', 'RT')
                n_ = int(m[2]) + rbase if rt_ else int(m[1])
                e = {'ans': m[3] if rt_ else m[2], 'lev': None if rt_ else m[3].strip(), 'core': [], 'why_not': {}, 'marked': [], 'q': Q.get(n_), 'day29': True}
                if rt_:
                    e['retest'] = True
                ex[n_] = e
                continue
            m = re.match(r'^([BVR])(\d{3})\s*\|\s*Correct\s+([A-D])\s*\|\s*(.+)$', t)
            if m:      # Day 32: "B001  |  Correct A  |  New Day 32" / "R001  |  Correct D  |  ERR-D15-Q61"
                n_ = ids.get((m[1], int(m[2])))
                e = {'ans': m[3], 'lev': None, 'core': [], 'why_not': {}, 'marked': [], 'q': Q.get(n_), 'day29': True}
                mr_ = re.match(r'^ERR-D(\d+)-Q(\d+)$', m[4].strip())
                if m[1] == 'R':
                    e['retest'], e['retest_from'] = True, f'Day {mr_[1]} Q{mr_[2]}' if mr_ else ''
                ex[n_] = e
                continue
            m = re.match(r'^D\d+-(Q|RT)(\d+)\s*\|\s*([^|]+?)\s*\|\s*Answer\s+([A-D])\s*\|', t)
            if m:      # Day 33: "D33-Q01  |  Basic  |  Answer A  |  Definition" / "D33-RT01  |  Spaced retest  |  Answer D  |  …"
                n_ = int(m[2]) + (rbase if m[1] == 'RT' else 0)
                e = {'ans': m[4], 'lev': None, 'core': [], 'why_not': {}, 'marked': [], 'q': Q.get(n_), 'day29': True}
                if m[1] == 'RT':
                    e['retest'] = True
                elif e['q'] and not e['q']['level']:
                    e['q']['level'] = m[3].strip()
                ex[n_] = e
                continue
            if doc.style(el).startswith('heading') and re.match(r'^[A-C]\.\s+(New Day|Integrated revision|Notebook retests)', t):
                e = None       # Day 32: sub-headings of the explanation part
                continue
            if e and e.get('day29') and re.match(r'^(Source anchor\b|Original failed-question identity:|Stem:\s|Clinical source map:|Source tag\(s\):)', t):
                continue       # Day 29+: source pointers / retest identity / the stem repeated
            m = e and e.get('day29') and e['q'] and re.match(r'^([A-D])\s+—\s+(.+)$', t)
            if m:      # Day 29: "A — <option text>: reason" (no Correct/Incorrect label; the header letter is the key)
                opt = e['q']['options']['ABCD'.index(m[1])]
                if not m[2].startswith(opt + ':'):
                    problems.append(f"Q{e['q']['num']}: explanation line for {m[1]} does not match option text")
                    continue
                reason = m[2][len(opt) + 1:].strip()
                if m[1] == e['ans']:
                    e['marked'].append(m[1])
                    e['correct_reason'] = reason
                else:
                    e['labelled'] = True
                    if not any(b in reason for b in BOILERPLATE):
                        e['why_not'][m[1]] = reason
                continue
            m = re.match(r'^RT(\d+)\s*•\s*([A-D])\s*•', t)     # Day 27: "RT01  •  C  •  NOTEBOOK  •  Retest" (source from extras)
            if m:
                n_ = int(m[1]) + rbase
                e = {'ans': m[2], 'lev': None, 'core': [], 'why_not': {}, 'marked': [], 'q': Q.get(n_), 'retest': True}
                ex[n_] = e
                continue
            m = re.match(r'^RT(\d+)\s+([A-D])\s*\|\s*ERR-D(\d+)-Q(\d+)\s*\|\s*(?:repeat\s+)?(R\d)[^|]*\|\s*(.+)$', t)   # Day 26: "RT08  B  |  ERR-D18-Q33  |  R1 overdue  |  name"
            if m:
                n_ = int(m[1]) + rbase
                e = {'ans': m[2], 'lev': None, 'core': [], 'why_not': {}, 'marked': [], 'q': Q.get(n_), 'retest': True, 'stage': m[5],
                     'retest_from': f'Day {m[3]} Q{m[4]} — {m[6].strip()}'}
                ex[n_] = e
                continue
            m = re.match(r'^Q(\d+)\s*\|\s*ERR-\S+\s*[—–-]\s*(?:repeat\s+)?(R\d)\b', t)          # Day 25 retests: "Q76 | ERR-D16-Q41 — R1" (key on "Best A:")
            if m:
                e = {'ans': None, 'lev': None, 'core': [], 'why_not': {}, 'marked': [], 'q': Q.get(int(m[1])), 'retest': True, 'stage': m[2]}
                ex[int(m[1])] = e
                continue
            m = re.match(r'^R(\d+)\s*[—–-]\s*Correct:\s*([A-D])\b', t)      # Day 23: "R01 — Correct: D  |  topic"
            if m:
                n_ = int(m[1]) + rbase
                e = {'ans': m[2], 'lev': None, 'core': [], 'why_not': {}, 'marked': [], 'q': Q.get(n_), 'retest': True}
                ex[n_] = e
                continue
            m = (re.match(r'^Q(\d+)\s*[—–-]\s*Correct:?\s+([A-D])\b', t)      # Day 17: "Q1 — Correct C | Topic"; Day 23 "Q01 — Correct: C | Topic"
                 or re.match(r'^Q(\d+)\s*[—–-][^|]*\|\s*Correct:?\s*([A-D])\b\s*(?:\|\s*Original failed question:\s*(.+))?$', t))   # Day 18: "Q01 — Topic | Correct: D [| Original failed question: Day 10 Q8 — name]"
            if m:
                e = {'ans': m[2], 'lev': None, 'core': [], 'why_not': {}, 'marked': [], 'q': Q.get(int(m[1]))}
                if m.lastindex >= 3 and m[3]:
                    e['retest'], e['retest_from'] = True, m[3].strip()
                ex[int(m[1])] = e
                continue
            # Day 19: "Q01  |  TGA  |  Core  |  Best: C" and "R01 — R1 repeat repair — Best: B"
            m = re.match(r'^Q(\d+)\s*\|.*\|\s*Best:\s*([A-D])\s*$', t) or re.match(r'^R(\d+)\s*[—–-]\s*(?:(R\d)\b[^—–]*[—–-]\s*)?Best:\s*([A-D])\s*$', t)
            if m:
                rr = t.startswith('R')
                n_ = int(m[1]) + (rbase if rr else 0)
                e = {'ans': m[3] if rr else m[2], 'lev': None, 'core': [], 'why_not': {}, 'marked': [], 'q': Q.get(n_)}
                if rr:
                    e['retest'], e['stage'] = True, m[2]
                ex[n_] = e
                continue
            if re.match(r'^(Original failed question:\s*ERR-|Source mapping:)', t):   # Day 27: precedes the NEXT retest / audit note
                continue
            m = re.match(r'^ORIGINAL FAILED QUESTION(?:\s*/\s*NOTIFICATION|\s*\(post-answer\))?:\s*([^|]+)(.*)$', t, re.I)
            if m and e and m[2]:     # Day 20: "Day 15 — Q61 — name | ERR-D15-Q61 | Retest R1 | …"
                st = re.search(r'\bRetest\s+(R\d)\b', m[2]) or re.search(r'\|\s*(?:repeat\s+)?(R\d)\b', m[2])
                e['retest'], e['stage'] = True, st[1] if st else e.get('stage')
                e['retest_from'] = re.sub(r'^(Day\s*\d+)\s*[—–-]\s*(Q\d+)\b', r'\1 \2', m[1].strip())
                continue
            if m and e:
                e['retest_from'] = m[1].strip()
                continue
            m = re.match(r'^([A-D]):\s+(.+?)\s+—\s+(Correct|Not best)\s+—\s+(.+)$', t)   # Day 19: "A: <option> — Not best — reason"
            if m and e and e['q']:
                if m[2].rstrip('.') != e['q']['options']['ABCD'.index(m[1])].rstrip('.'):
                    problems.append(f"Q{e['q']['num']}: explanation line for {m[1]} does not match option text")
                    continue
                if m[3] == 'Correct':
                    e['marked'].append(m[1])
                    e['correct_reason'] = m[4].strip()
                else:
                    e['labelled'] = True
                    if not any(b in m[4] for b in BOILERPLATE):
                        e['why_not'][m[1]] = m[4].strip()
                continue
            m = re.match(r'^Q(\d+)\s+Answer\s+([A-D])\b\s*(.*)$', t)
            if m:
                tag = m[3].strip()
                e = {'ans': m[2], 'lev': None, 'core': [], 'why_not': {}, 'marked': [], 'q': Q.get(int(m[1]))}
                if re.search(r'retest', tag, re.I):
                    e['retest'] = True
                ex[int(m[1])] = e
                continue
            # Day 7+ format: "12. Correct answer: B — <option text>" (no level on the header line)
            m = re.match(r'^Q?(\d+)\.\s*Correct answer:?\s*([A-D])\s*[—-]\s*(.+)$', t)
            if m:
                e = {'ans': m[2], 'lev': None, 'core': [], 'why_not': {}, 'marked': [], 'q': Q.get(int(m[1]))}
                ex[int(m[1])] = e
                if e['q'] and e['q']['options'][ 'ABCD'.index(m[2])] != m[3].strip():
                    problems.append(f"Q{m[1]}: 'Correct answer' text does not match option {m[2]}")
                continue
            if e and (doc.style(el).startswith('heading') and re.match(r'^(Retest key|Calculation retest|Unscored calculation)', t) or re.match(r'^Calculation retest worked solution', t)):
                e = None                # Day 26: a following sub-heading is not part of the previous explanation
            if not e or not t:
                continue
            m = re.match(r'^([A-D])\.\s+(.+)$', t) if not e['core'] and not e['why_not'] and ' — ' not in t else None
            if m and e['q'] and 'restated' not in e:     # restatement of the keyed answer right after the header
                e['restated'] = (m[1], m[2].strip())
                continue
            m = re.match(r'^Source:\s*(Day\s*\d+)(?:\s*Q(\d+))?', t)
            if m:
                e['retest_from'] = m[1] + (f' Q{m[2]}' if m[2] else '')
                continue
            m = re.match(r'^([A-D])\.\s+(BEST|NOT BEST)\s+—\s+(.+)$', t) or re.match(r'^([A-D])\s+(CORRECT|Not best):\s+(.+)$', t)   # Day 21 "A. BEST — <option>. reason"; Day 24 "A Not best: <option>. reason"
            if m and m[2] in ('CORRECT', 'Not best'):
                m = re.match(r'^([A-D])\s+(CORRECT|Not best):\s+(.+)$', t)
                m = (m[1], 'BEST' if m[2] == 'CORRECT' else 'NOT BEST', re.sub(r'\s*EXPLANATION INCOMPLETE:.*$', '', m[3]))   # placeholder rebuttal dropped
                m = dict(zip((1, 2, 3), m))
            if m and e and e['q']:
                opt = e['q']['options']['ABCD'.index(m[1])]
                if not m[3].startswith(opt):
                    problems.append(f"Q{e['q']['num']}: explanation line for {m[1]} does not match option text")
                    continue
                reason = m[3][len(opt):].lstrip(' .:—–-').strip()
                if m[2] == 'BEST':
                    e['marked'].append(m[1])
                    e['correct_reason'] = reason
                else:
                    e['labelled'] = True
                    if reason and not any(b in reason for b in BOILERPLATE):
                        e['why_not'][m[1]] = reason
                continue
            if e and re.match(r'^Competing-option check:', t):   # Day 21: generated restatement of the stem, not an explanation
                continue
            m = re.match(r'^([A-D])\s*([×✗✓])\s*[—–]\s*(.+)$', t)     # Day 20: "A ✓ — reason" (no option text)
            if m and e and e['q']:
                reason = m[3].strip()
                opt = e['q']['options']['ABCD'.index(m[1])]
                if reason.startswith(opt + ':'):          # Day 22: "A × — <option text>: reason"
                    reason = reason[len(opt) + 1:].strip()
                if m[2] == '✓':
                    e['marked'].append(m[1])
                    e['correct_reason'] = reason
                else:
                    e['labelled'] = True
                    if not any(b in reason for b in BOILERPLATE):
                        e['why_not'][m[1]] = reason
                continue
            m = re.match(r'^Correction rule:\s*(.+)$', t)   # Day 22 retests: used as the pearl when there is none
            if m and e:
                e['rule'] = m[1].strip()
                continue
            m = re.match(r'^([A-D])\s*([×✗✓])\s*(.+)$', t)     # Day 18: "A × <option text>: reason" / "D ✓ <option text>: reason"
            if m and e['q']:
                opt, rest = e['q']['options']['ABCD'.index(m[1])], m[3].strip()
                if rest.startswith(opt + ' — '):          # Day 26: "A ×  <option> — reason"
                    rest = opt + ':' + rest[len(opt) + 2:]
                if not (rest.startswith(opt + ':') or rest.startswith(opt.rstrip('.') + '.')):   # Day 25 retests: "<option>. reason"
                    problems.append(f"Q{e['q']['num']}: explanation line for {m[1]} does not match option text")
                    continue
                rest = rest[len(opt.rstrip('.')) + 1:].strip() if rest.startswith(opt.rstrip('.') + '.') and not rest.startswith(opt + ':') else rest[len(opt) + 1:].strip()
                if m[2] == '✓':
                    e['marked'].append(m[1])
                    e['correct_reason'] = rest
                else:
                    e['labelled'] = True
                    if not any(b in rest for b in BOILERPLATE):
                        e['why_not'][m[1]] = rest
                continue
            if e and re.match(r'^Reference pointer\b', t):   # Day 23: source pointer, not part of the explanation
                continue
            m = re.match(r'^([A-D])\s*\((CORRECT|Incorrect|Wrong|Not best)\)\s*:\s*(.+)$', t, re.I)   # Day 17: "A (Incorrect): …"; Day 23 "A (Not best): <option>. reason"
            if m and e['q']:
                reason = m[3].strip()
                opt = e['q']['options']['ABCD'.index(m[1])].rstrip('.')
                if reason.startswith(opt + '.'):
                    reason = reason[len(opt) + 1:].strip()
                if m[2].lower() == 'correct':
                    e['marked'].append(m[1])
                    e['correct_reason'] = reason
                else:
                    e['labelled'] = True
                    if not any(b in reason for b in BOILERPLATE):
                        e['why_not'][m[1]] = reason
                continue
            m = re.match(r'^Option ([A-D])\s*[—–-]\s*(.+)$', t) or re.match(r'^([A-D]):\s+(.+)$', t)
            if m and e['q']:
                reason = m[2].strip()
                if re.match(r'^correct\b', reason, re.I):
                    e['marked'].append(m[1])
                    e['correct_reason'] = re.sub(r'^correct\b[.:!]?\s*', '', reason, flags=re.I)
                else:
                    e['labelled'] = e.get('labelled') or bool(re.match(r'^(Incorrect|Wrong)\b', reason, re.I))
                    reason = re.sub(r'^(Incorrect|Wrong)[.:]\s*', '', reason)
                    if not any(b in reason for b in BOILERPLATE):
                        e['why_not'][m[1]] = reason
                continue
            m = re.match(r'^([A-D])\.\s+(.+)$', t)
            if m and e['q']:
                opt = e['q']['options']['ABCD'.index(m[1])]
                rest = re.sub(r'\s+—\s+', ' — ', m[2])       # Day 28: "A. option  —  reason"
                alias = ((aliases or {}).get(str(e['q']['num'])) or {}).get(m[1])
                if alias and rest.startswith(alias + ' — '):   # explanation words the option differently (known, reviewed)
                    rest = opt + rest[len(alias):]
                if not rest.startswith(opt + ' — '):
                    # Day 27: the line paraphrases the option ("A. Monitoring without … — Incorrect: …"); accepted when the
                    # reason is explicitly labelled or the letter is the keyed one
                    pr_ = rest.split(' — ', 1)
                    if len(pr_) == 2 and (re.match(r'^(Incorrect|Wrong)\b', pr_[1], re.I) or m[1] == e['ans']):
                        rest = opt + ' — ' + pr_[1]
                        if m[1] == e['ans'] and not re.match(r'^(correct|incorrect|wrong)\b', pr_[1], re.I):
                            rest = opt + ' — Correct. ' + pr_[1]
                    else:
                        problems.append(f"Q{e['q']['num']}: explanation line for {m[1]} does not match option text")
                        continue
                reason = rest[len(opt) + 3:].strip()
                if e.get('day29'):
                    reason = re.sub(r'^Why not:\s*', '', reason)     # Day 31/32: "A. option — Why not: reason"
                if m[1] == e['ans'] and e.get('para_ok') is None and not re.match(r'^(correct|incorrect|wrong)\b', reason, re.I) and e.get('labelled'):
                    reason = 'Correct. ' + reason      # Day 27: keyed line carries no label while the others say "Incorrect:"
                if re.match(r'^correct\b', reason, re.I):
                    e['marked'].append(m[1])
                    e['correct_reason'] = re.sub(r'^correct\b[.:!]?\s*', '', reason, flags=re.I)
                else:
                    if re.match(r'^(Incorrect|Wrong)\b', reason, re.I):
                        e['labelled'] = True
                    reason = re.sub(r'^(Incorrect|Wrong)[.:]\s*', '', reason)
                    if not any(b in reason for b in BOILERPLATE):
                        e['why_not'][m[1]] = reason
                continue
            if RETEST.match(t):
                e['retest'] = True
                m = re.search(r'Source:\s*ERR-D(\d+)-Q(\d+)', t)
                if m and not e.get('retest_from'):
                    e['retest_from'] = f'Day {m[1]} Q{m[2]}'
                continue
            m = re.match(r'^(?:Notebook trace-back|Error-notebook source)[^:]*:\s*(.+)$', t)
            if m:
                body = re.sub(r'—\s*—', '—', re.sub(r'\bERR-D(\d+)-Q(\d+)\b:?', r'Day \1 Q\2 —', m[1]))
                st = re.search(r'\b(R\d)\b', body)
                e['retest_from'] = re.split(r'\s*[•;]\s*', body)[0].strip().rstrip(' —–-')
                e['stage'] = st[1] if st else None
                continue
            m = re.match(r'^(?:EXAM )?PEARL\s*[—:-]\s*(.+)$', t, re.I)
            if m:
                e['pearl'] = re.split(r'\s+Why this question matters:', m[1])[0].strip()   # Day 25 appends it on the same line
                continue
            if re.match(r'^Best [A-D]:', t):        # Day 25 retests: restatement of the keyed option (already on its ✓ line)
                if e.get('ans') is None:
                    e['ans'] = t[5]
                continue
            m = re.match(r'^Original identity:\s*(.+)$', t)    # Day 25 retests: "Day16 Q41 — name"
            if m:
                e['retest'], e['retest_from'] = True, re.sub(r'^Day\s*(\d+)\s*Q(\d+)', r'Day \1 Q\2', m[1].strip())
                continue
            m = re.match(r'^WHY THIS (?:QUESTION )?MATTERS\s*[:—-]\s*(.+)$', t, re.I)
            if m:
                e['why'] = re.sub(r'\s*Distinguish the nearest plausible competing option using [^.]*\.', '', m[1]).strip()
                continue
            m = re.match(r'^Closest[- ]distractor discriminator\s*:\s*(?:Closest distractor:\s*)?(.+)$', t, re.I)
            if m:
                e['disc'] = m[1].strip()
                continue
            e['core'].append(re.sub(r'^(Core reasoning|Reasoning|Rationale):\s*', '', t))
        elif el.tag == W + 'tbl' and e:
            b = table_block(el)
            if b and b['t'] == 'callout':
                body = ' '.join(re.sub(r'<[^>]+>', '', h) for h in b['html']).strip()
                body = html.unescape(body)
                if b['label'].upper().startswith('EXAM PEARL'):
                    m = re.match(r'^Q(\d+) pearl\s*[—-]\s*(.+)$', body)
                    if m:
                        pearl_labels[int(m[1])] = m[2].strip()
                        e.setdefault('pearl_in_block', m[2].strip())
                    else:
                        e['pearl'] = body
                elif b['label'].upper().startswith('WHY THIS'):
                    e['why'] = body
    out = []
    shifted = []
    unlabelled = []
    for q in qs:
        n, e = q['num'], ex.get(q['num'])
        if len(q['options']) != 4:
            problems.append(f'Q{n}: {len(q["options"])} options')
        if not e:
            problems.append(f'Q{n}: no explanation')
            continue
        if key and key.get(n) != e['ans'] and not (n not in key and e.get('retest')):   # Day 26: retest letters only in their headers
            problems.append(f'Q{n}: answer key {key.get(n)} != explanation {e["ans"]}')
        if e.get('restated'):
            rl, rt = e['restated']
            if rl != e['ans']:
                problems.append(f'Q{n}: restated answer letter {rl} != header answer {e["ans"]}')
            elif rt.rstrip('.') != q['options']['ABCD'.index(rl)].rstrip('.'):
                fixed.append(f'Q{n}: restated answer wording differs from option {rl}')
        if not e['marked'] and e.get('labelled'):
            problems.append(f'Q{n}: no option marked Correct in the explanation')
        if not e['marked'] and not e.get('labelled'):
            unlabelled.append(n)
            kr_ = e['why_not'].pop(e['ans'], None)       # keyed option's line explains why it is right
            if kr_ and not e.get('correct_reason'):
                e['correct_reason'] = kr_    # Day 27: used as the explanation when there is no core paragraph       # keyed option's line explains why it is right
        if not q['level']:
            q['level'] = '' if RETEST.match(e['lev'] or '') else (e['lev'] or '')
        if e['marked'] and e['marked'] != [e['ans']]:
            problems.append(f'Q{n}: option marked correct {e["marked"]} != {e["ans"]}')
        if klev and not (q['level'] == klev.get(n) == (e['lev'] or q['level'])):
            problems.append(f'Q{n}: level mismatch {q["level"]}/{klev.get(n)}/{e["lev"]}')
        # Pearls labelled "Qn pearl — ..." are matched by their label (some docs print them under the wrong question).
        pearl = pearl_labels.get(n) or e.get('pearl', '') or e.get('rule', '')
        if not pearl and e.get('why') and not re.match(r'^Differentiate a ', e['why']):   # Day 26: no pearl; the specific "Why this matters" line serves
            pearl = e['why']
        if n in pearl_labels and e.get('pearl_in_block') != pearl_labels[n]:
            shifted.append(n)
        core = ' '.join(e['core']).strip() or e.get('correct_reason', '')   # no core paragraph: use the keyed option's "Correct:" reason
        if e.get('day29') and pearl == core:
            pearl = ''           # Day 29: "Exam pearl:" repeats the keyed option's reason word for word
        # why_not is keyed by option INDEX so it survives option shuffling; compose_explanation() adds letters.
        why_not = {'ABCD'.index(k): v for k, v in e['why_not'].items()}
        if e.get('disc'):
            core = (core + ' Closest distractor: ' + e['disc']).strip()
        item = {'num': n, 'level': q['level'], 'question': q['question'], 'options': q['options'],
                'answer': 'ABCD'.index(e['ans']), 'core': core, 'why_not': why_not, 'pearl': pearl}
        # "Refer to Visual A. Refer to Visual Station 1. Visual A — purpose-built …; not a patient image." at the end
        # of a stem points at the picture: move it out of the question text (the picture itself is placed by the build)
        refs = re.findall(r'\s*(?:Refer to Visual(?: Station)? [A-Z0-9]+\.|Visual [A-Z] — [^.]*?not a (?:clinical )?patient [^.]*\.)', item['question'])
        if refs:
            item['question'] = re.sub(r'\s*(?:Refer to Visual(?: Station)? [A-Z0-9]+\.|Visual [A-Z] — [^.]*?not a (?:clinical )?patient [^.]*\.)', '', item['question']).strip()
            q.setdefault('doc_caption', 'Purpose-built educational schematic; not a patient image.')
        for k in ('doc_img', 'doc_caption'):
            if q.get(k):
                item[k] = q[k]
        if q.get('retest') or e.get('retest') or RETEST.match(e['lev'] or ''):
            # notebook retest: shown as a normal question, tracked internally (stage defaults to R1 = first retest)
            src = e.get('retest_from', '') or q.get('retest_from', '')
            if not src:   # older docs: "WHY THIS QUESTION MATTERS: Spaced repair of Day 5 — DOPE" / "retrieval of the Day 5 Q34 …"
                m = re.search(r'(?:repair|retrieval) of (?:the )?(Day\s*\d+(?:\s*Q\d+)?(?:\s*[—-]\s*[^.;]+)?)', e.get('why', ''))
                src = m[1].strip() if m else ''
            item['retest'] = {'stage': e.get('stage') or 'R1', 'from': src}
        item['explanation'] = compose_explanation(item)
        out.append(item)
    out.sort(key=lambda q: q['num'])      # Day 20 interleaves the retests (Q76 after Q08); sets run in number order
    nums = [q['num'] for q in out]
    if nums != list(range(1, len(nums) + 1)):
        problems.append('question numbering not contiguous')
    if len(set(q['question'] for q in out)) != len(out):
        problems.append('duplicate question stems')
    if unlabelled:
        fixed.append(f'{len(unlabelled)} explanations mark no option as Correct/Incorrect; the "Answer X" header is the key')
    stats = {'mcq': len(qs), 'key': len(key), 'explanations': len(ex), 'built': len(out), 'source_fixes': fixed,
             'pearls_relabelled': shifted, 'why_not_kept': sum(1 for e in ex.values() if e['why_not'])}
    return out, problems, stats
