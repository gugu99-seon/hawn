from pathlib import Path
from collections import OrderedDict, Counter
from urllib.parse import quote
import re
import hashlib
import json
import sys

sys.stdout.reconfigure(encoding='utf-8')
root = Path('3기획/2디자인 분석').resolve()
own = root / '2027트렌드조사.md'
archive = root / '2027트렌드조사_원본' / own.name
target = root / '2027_웹디자인_시각디자인_트렌드_최종기록.md'
paths = [own, *sorted((root / '2027트렌드조사_팀원').glob('*.md'))]
assert own.exists() and len(paths) == 8
raw = [p.read_bytes() for p in paths]
texts = [b.decode('utf-8-sig') for b in raw]
units = []
headings = []

def clean(s):
    return re.sub(r'[*`]', '', s).strip()

def flush(sid, trail, body):
    text = '\n'.join(body).strip()
    if text:
        units.append({'source': sid, 'trail': trail[:], 'text': text, 'title': trail[-1] if trail else '冒頭'})

# Markdownの見出しと表をレコード化。本文の文言は変更しない。
for sid, text in enumerate(texts):
    trail, body, fenced = [], [], False
    for line in text.splitlines():
        if line.lstrip().startswith('```'):
            fenced = not fenced
        match = None if fenced else re.match(r'^(#{1,6})\s+(.+)$', line)
        if match:
            flush(sid, trail, body)
            body = []
            level, title = len(match[1]), match[2]
            headings.append(title)
            trail = trail[:level - 1]
            while len(trail) < level - 1:
                trail.append('')
            trail.append(title)
        else:
            body.append(line)
    flush(sid, trail, body)

records = []
table_values = []
for unit in units:
    lines = unit['text'].splitlines()
    buffer = []
    i = 0
    while i < len(lines):
        if not lines[i].startswith('|'):
            buffer.append(lines[i]); i += 1; continue
        if '\n'.join(buffer).strip():
            records.append({**unit, 'text': '\n'.join(buffer).strip()})
        buffer = []
        rows = []
        while i < len(lines) and lines[i].startswith('|'):
            rows.append([v.strip() for v in lines[i].strip().strip('|').split('|')])
            i += 1
        assert len(rows) > 1 and all(re.fullmatch(r':?-+:?', c.replace(' ', '')) for c in rows[1])
        labels = rows[0]
        data = rows[2:]
        if labels == ['항목', '내용']:
            table_values.extend(v for row in data for v in row)
            records.append({**unit, 'text': '\n\n'.join(f'- **{clean(k)}:** {v}' for k, v in data)})
        else:
            for row in data:
                assert len(row) == len(labels), (labels, row)
                table_values.extend(row)
                title = clean(row[1] if labels[0] == '조사하려는 질문' else row[0])
                records.append({**unit, 'title': title, 'trail': [*unit['trail'], title],
                    'text': '\n\n'.join(f'- **{clean(k)}:** {v}' for k, v in zip(labels, row))})
    if '\n'.join(buffer).strip():
        records.append({**unit, 'text': '\n'.join(buffer).strip()})

groups = OrderedDict([
 ('1. 조사 범위·자료 기준', ['조사 목적·원문 안내', '전문 기록의 기준·근거 등급', '기존 자료의 선정 범위']),
 ('2. 웹디자인·UX 전망과 연구', ['Squarespace Circle · ilovecreatives', 'HTML Inspiration', 'Code Barcelona', 'Lyssna', 'Nielsen Norman Group', 'Figma', 'Webflow', 'Baymard Institute', 'ACM Digital Library · CHI']),
 ('3. 시각디자인·이미지·모션', ['Canva', 'Envato · 그래픽·서체 자료', 'SVGator', 'Adobe', 'Getty Images', 'iF Design', 'Shutterstock']),
 ('4. 타이포그래피', ['Blaze Type', 'Monotype']),
 ('5. 색채', ['WGSN × Coloro', 'Pantone · Monotype 협업', 'Dulux · 인테리어 색채']),
 ('6. 국내·아시아 전문 자료', ['한국디자인진흥원 · CMF HOW’S', '한국디자인진흥원 · 디자인DB·산업통계', 'Asia Design Prize', '한국디자인학회 · Archives of Design Research', '월간 디자인', '기타 국내 매체']),
 ('7. 웹 실측·접근성·기술 기준', ['HTTP Archive', 'WebAIM', 'State of CSS · web.dev · W3C', 'Apple HIG · Google Material Design']),
 ('8. 기술·소비 배경', ['Accenture Song', 'Gartner', '트렌드 코리아']),
 ('9. 어워드·예측 블로그 참고 기록', ['Awwwards', '예측 블로그']),
 ('10. 문서에 기록된 공통 신호·요약', ['전문 기록 요약', '공통 신호와 기존 디자인 분석의 연결']),
 ('11. 발간 현황·예정·주의사항', ['발간 현황', '발간 예상 캘린더', 'Pinterest', '원문 주의사항·출처 목록']),
 ('12. 조사 질문·진행 순서·기록 양식', ['상황별 질문·추천', '진행 순서·활용 범위', '기록 양식·예시']),
])
buckets = {name: [] for names in groups.values() for name in names}

def classify(u):
    title = clean(u['title'])
    trail = ' > '.join(u['trail'])
    sid = u['source']
    if len(u['trail']) == 1:
        return '조사 목적·원문 안내'
    if '목차' in trail:
        return '조사 목적·원문 안내'
    if '1-1.' in trail or '1-2.' in trail:
        return '전문 기록의 기준·근거 등급'
    if '1-3.' in trail:
        return '발간 현황'
    if '2027판 발간 예상 캘린더' in trail:
        return '발간 예상 캘린더'
    if sid == 5 and ('7. 주의사항' in trail):
        return '원문 주의사항·출처 목록'
    if sid == 5 and '지금 확인된 2027 전문 기록 요약' in trail:
        return '공통 신호와 기존 디자인 분석의 연결' if '공통' in trail else '전문 기록 요약'
    if sid == 5 and '2. 상황별 사이트 추천' in trail:
        return '상황별 질문·추천'
    if sid == 5 and ('3-8.' in trail):
        return '예측 블로그'
    if ('조사 질문' in trail or '조사할 질문에 따라' in trail or '다음 리서치에서 사용할 기록 항목' in trail
        or '자료를 읽고 기록하는 순서' in trail or '후속 조사 기록 양식' in trail
        or '실제 리서치 순서' in trail or '리서치 진행 방법' in trail or '기록 방식' in title
        or '전문 기록을 남기는 방식' in trail or '주제별 조사 순서' in trail or '읽는 순서와 기록 방법' in trail):
        return ('상황별 질문·추천' if '조사 질문' in trail or '조사할 질문에 따라' in trail else
                '기록 양식·예시' if any(x in trail for x in ['기록 항목','양식','예시','기록 카드']) else '진행 순서·활용 범위')
    if title == '먼저 읽을 자료': return '진행 순서·활용 범위'
    if title == '선정 범위와 확인 상태' or '선정 범위와 확인 상태' in title: return '기존 자료의 선정 범위'
    if '기록 양식' in title: return '기록 양식·예시'
    if title.startswith('1. 먼저') or title.startswith('3. 추가 확인'): return '조사 목적·원문 안내'
    if title.startswith('상황별 추천'): return '상황별 질문·추천'
    if title == '5. 발표 확인': return 'Pinterest'
    # 明示された資料名で分類。複合資料の記録は分割せず一緒に保存。
    matches = [
      (['Squarespace','ilovecreatives','2027년 웹 레이아웃'], 'Squarespace Circle · ilovecreatives'),
      (['HTML Inspiration'], 'HTML Inspiration'), (['Code Barcelona'], 'Code Barcelona'),
      (['Lyssna'], 'Lyssna'), (['Nielsen','NN/g'], 'Nielsen Norman Group'),
      (['Figma'], 'Figma'), (['Webflow'], 'Webflow'),
      (['Baymard','쇼핑몰 홈','상품 상세와 결제'], 'Baymard Institute'),
      (['ACM'], 'ACM Digital Library · CHI'),
      (['Canva','2027년 시각디자인의 큰 흐름'], 'Canva'),
      (['Envato','브랜딩·그래픽·타이포'], 'Envato · 그래픽·서체 자료'),
      (['SVGator'], 'SVGator'), (['Adobe'], 'Adobe'), (['Getty'], 'Getty Images'),
      (['iF Design'], 'iF Design'), (['Shutterstock'], 'Shutterstock'),
      (['Blaze'], 'Blaze Type'), (['Pantone'], 'Pantone · Monotype 협업'),
      (['Monotype'], 'Monotype'), (['WGSN','2027년 시즌 컬러'], 'WGSN × Coloro'),
      (['Dulux'], 'Dulux · 인테리어 색채'),
      (['e-나라','디자인DB 디자인 연구'], '한국디자인진흥원 · 디자인DB·산업통계'),
      (['한국디자인진흥원','국문 보고서와'], '한국디자인진흥원 · CMF HOW’S'),
      (['Asia Design'], 'Asia Design Prize'), (['한국디자인학회'], '한국디자인학회 · Archives of Design Research'),
      (['월간 디자인'], '월간 디자인'), (['기타 국내 매체'], '기타 국내 매체'),
      (['HTTP Archive','실제 웹폰트'], 'HTTP Archive'),
      (['WebAIM','강조색과 큰 제목','색 대비·대체'], 'WebAIM'),
      (['State of CSS','W3C','web.dev','새로운 레이아웃'], 'State of CSS · web.dev · W3C'),
      (['Apple HIG'], 'Apple HIG · Google Material Design'),
      (['Accenture'], 'Accenture Song'), (['Gartner'], 'Gartner'), (['트렌드 코리아'], '트렌드 코리아'),
      (['Awwwards'], 'Awwwards'), (['Pinterest'], 'Pinterest'),
    ]
    for keys, name in matches:
        if any(k in title for k in keys): return name
    if sid == 5 and '3-8.' in trail: return '예측 블로그'
    if title in ['기준','등급']: return '전문 기록의 기준·근거 등급'
    if title == '4. 웹 실측·사용성 자료': return '진행 순서·활용 범위'
    return '진행 순서·활용 범위'

for i, u in enumerate(records):
    u['id'] = f'record-{i+1:03d}'
    buckets[classify(u)].append(u)

source_links = []
for i,p in enumerate(paths):
    dest = archive if i == 0 else p
    rel = dest.relative_to(root).as_posix()
    label = '본인' if i == 0 else f'팀원 {i}'
    source_links.append(f'[{label} · {p.name}]({quote(rel, safe="/")})')

def local_links(text, sid):
    # 元資料内の目次リンクは出所の元ファイルへ向ける。
    dest = archive if sid == 0 else paths[sid]
    rel = quote(dest.relative_to(root).as_posix(), safe='/')
    text = re.sub(r'\]\(#([^)]*)\)', lambda m: '](' + rel + '#' + m[1] + ')', text)
    # 同名 HTML アンカーの衝突を防ぐ。元のアンカー名も保持する。
    return re.sub(r'<a id="([^"]+)"></a>', lambda m: f'<a id="s{sid}-{m[1]}"></a>', text)

out = [
 '# 2027년 웹디자인·시각디자인 트렌드 최종 통합 기록', '',
 '> **자료 기준일:** 원문에 기록된 2026.12.07  ',
 '> **병합 범위:** 본인 조사 파일 1개와 `2027트렌드조사_팀원` 폴더의 Markdown 파일 7개.  ',
 '> **병합 방식:** 파일 안의 기록만 분야·기관별로 모았다. 기존 문장·수치·출처·작성자 해석은 유지하며, 표는 항목별 목록으로 바꿨다. 외부 조사나 사실 보정은 추가하지 않았다.', '',
 '## 병합한 원본', '',
 '사용자가 언급한 `2027디자인조사.md`라는 파일명은 작업 폴더에 없어, 이전에 작성한 `2027트렌드조사.md`를 본인 자료로 사용했다. 본인 원문은 원본 폴더에 보존하고 최종 기록의 파일명을 변경했다.', '',
 *[f'- **S{i}:** {link}' for i,link in enumerate(source_links)], '',
 '## 전체 비교에서 확인한 기록 차이', '',
 '- **조사 범위:** 본인 자료(S0)는 전문 기사·보고서의 출처 선정에 집중한다. 팀원 자료에는 설문·실측·표준·학술 자료, 어워드·예측 블로그, FAC·LUVOLT 적용 기록까지 포함돼 있다. 각각 원문 출처와 함께 보존했다.',
 '- **Canva 발행일·확인 범위:** S0는 정확한 발행일 미확인과 공식 본문 확인을, S6는 2026.11.18을, S5는 해외 보도 기준·영문 원문 확인 필요를 기록한다. 서로 다른 확인 기록을 그대로 병기한다.',
 '- **발간 현황:** S5의 발간 현황에는 웹·UX 분야의 2027 기록이 없다고 적혀 있으나, 다른 자료에는 Squarespace의 2027 전망과 Lyssna의 2027 설문이 있다. S5의 현황표와 각 기관 기록을 모두 남겼다.',
 '- **CMF 판본:** S0를 비롯한 자료는 2026–2027판을 다루고, S2·S3는 2027–2028 요약본과 후속 공개 안내도 기록한다. 판본을 합쳐 하나의 보고서로 취급하지 않는다.',
 '- **발표 날짜와 자료의 차이:** WGSN의 2025.04.29 공식 발표와 S0의 2025.07.18 소개 글, Envato의 8개 웹 해설과 5개 PDF 주제는 원문별로 유지한다. S5에 적힌 트렌드 코리아의 9.30·9.25 날짜 차이도 보존한다.',
 '- **근거 등급·미검증 표기:** S5에는 A·B·C 등급, 일부 해설 기사 기반 수치, 미검증 3D 비율과 발간 예상 일정이 포함돼 있다. 이 평가는 S5의 기록으로 귀속하며 전체 자료의 확정 평가로 바꾸지 않았다.', '',
 '## 읽는 방법', '',
 '같은 기관은 한 항목에 모았다. 대표 기록을 먼저 표시하고 나머지 기록은 출처별 펼침 항목에 넣었다. 같은 제목의 다른 파일도 S번호와 파일명으로 구분한다. 문서마다 다른 조사 시점·열람 범위·추천 순서는 해당 원문 기록의 일부로 읽는다.', '',
 '## 분야별 바로가기', '',
]
for n,(section,names) in enumerate(groups.items(),1):
    out.append(f'- [{section}](#section-{n})')
out.append('')

ledger = []
for n,(section,names) in enumerate(groups.items(),1):
    out += [f'<a id="section-{n}"></a>', '', f'## {section}', '']
    for name in names:
        items = buckets[name]
        if not items: continue
        out += [f'### {name}', '']
        # 同じ本文だけを一つにまとめ、全出所を併記する。
        distinct = OrderedDict()
        for u in items:
            distinct.setdefault(u['text'], []).append(u)
        entries = list(distinct.values())
        entries.sort(key=lambda v: (v[0]['source'] != 0, -len(v[0]['text'])))
        for j, same in enumerate(entries):
            u = same[0]
            source = ' / '.join(f'S{x["source"]}' for x in same)
            caption = f'{source} · {clean(u["title"])}'
            out += [f'<a id="{u["id"]}"></a>', '']
            if j:
                out += ['<details>', f'<summary>{caption}</summary>', '']
            else:
                out += [f'**기록 출처: {caption}**', '']
            for x in same:
                out += [f'**원문:** {source_links[x["source"]]}  ', '**원문 위치:** ' + ' → '.join(x['trail']), '']
            rendered = local_links(u['text'], u['source'])
            out += [rendered, '']
            if j: out += ['</details>', '']
            for x in same:
                ledger.append({'record': x['id'], 'source': x['source'], 'heading': x['title'], 'group': name,
                               'output_anchor': u['id'], 'text_sha256': hashlib.sha256(x['text'].encode()).hexdigest()})

final = '\n'.join(out).rstrip() + '\n'
# 原文テキスト、表の値、URL、全レコードの出力対応を確認。
assert len(ledger) == len(records)
assert set(x['record'] for x in ledger) == set(x['id'] for x in records)
for u in records:
    assert local_links(u['text'],u['source']) in final
assert all(value.replace('**','') in final.replace('**','') for value in table_values), 'Missing table cell'
assert all(h in final for h in headings), 'Missing source heading'
web_urls = lambda s: set(re.findall(r'https?://[^\s)<>]+',s))
assert set.union(*(web_urls(s) for s in texts)) <= web_urls(final), 'Missing external URL'
assert not re.search(r'^\|',final,re.M), 'Unconverted table'
assert final.count('<details>') == final.count('</details>')
assert final.count('```') % 2 == 0

report = {
 'sources': [{'id':f'S{i}','path':str(p.relative_to(root)),'sha256':hashlib.sha256(raw[i]).hexdigest()} for i,p in enumerate(paths)],
 'input_records':len(records), 'output_records':len(ledger),
 'original_table_values':len(table_values), 'external_urls':len(set.union(*(web_urls(s) for s in texts))),
 'groups':{k:len(v) for k,v in buckets.items() if v}, 'ledger':ledger,
}
if '--write' in sys.argv:
    assert not target.exists() and not archive.exists()
    assert root in archive.parents and root in target.parents
    target.write_text(final,encoding='utf-8')
    archive.parent.mkdir(exist_ok=True)
    own.rename(archive)
    assert archive.read_bytes() == raw[0]
    assert all(paths[i].read_bytes() == raw[i] for i in range(1,len(paths)))
    Path('.playwright-mcp/trend-merge-verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    print(f'Wrote {target.name}: {len(records)} records; {len(table_values)} table cells; {report["external_urls"]} URLs. All 8 originals preserved.')
else:
    print(json.dumps({k:v for k,v in report.items() if k!='ledger'},ensure_ascii=False,indent=2))
    Path('.playwright-mcp/trend-merge-preview.md').write_text(final,encoding='utf-8')
