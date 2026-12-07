from pathlib import Path
from urllib.parse import quote, unquote, urlparse
import subprocess, hashlib, json, re, sys

sys.stdout.reconfigure(encoding='utf-8')
root = Path('3기획/2디자인 분석').resolve()
repo = Path('.').resolve()
out = Path('.playwright-mcp/figma-record-import')
out.mkdir(exist_ok=True)
commit = subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
base = f'https://github.com/gugu99-seon/hawn/blob/{commit}/'
rawbase = f'https://raw.githubusercontent.com/gugu99-seon/hawn/{commit}/'
ordered = [
 ('디자인 분석.md','2026년 관찰 결과 종합','GDWEB 60개 선정작과 Behance의 확인된 웹 UI 10개를 비교한 보고서. 큰 도입 장면에서 과업·상품·사례로 이어지는 전개와 적용 판단 기준을 정리했다.'),
 ('지디웹.md','GDWEB 조사 원자료','플랫폼 구조와 선정 기준, 60개 사례의 16개 분석 항목, 이미지 전개·그리드·동작과 추가 관찰을 기록했다. 원본 미확인 3개 사례의 범위를 구분했다.'),
 ('비헨스.md','Behance 조사 원자료','플랫폼 탐색과 프로젝트 구성, 제공 링크 30개의 조사 상태 및 사례별 관찰을 기록했다. 고유 프로젝트 29개 중 웹 UI 10개와 발표 자료 4개를 구분한다.'),
 ('디자인 분석 양식.md','관찰 양식과 작성 예시','이미지·문구·선·장식·시점·톤·배치·레이아웃·크기·여백·폰트 등 16개 항목과 예시를 담는다. 예시의 수치는 전체 조사 결과가 아니다.'),
 ('참고자료.md','측정과 동작 용어 참고','GSAP 스크롤 애니메이션 도감과 웹디자인 레이아웃 그리드 수업 페이지 링크를 보관했다.'),
 ('핀터레스트.md','미작성 파일','현재 본문이 없는 빈 파일이다. 조사 결과가 있는 것으로 처리하지 않는다.'),
 ('2027_웹디자인_시각디자인_트렌드_최종기록.md','전문 기록 출처 통합','본인 1개와 팀원 7개 원문을 분야·기관별로 모은 통합 기록. 발간일·판본·열람 범위·근거 등급의 차이를 출처별로 병기하고 문장·수치·링크를 보존했다.'),
 ('조사할 사이트 확립.md','실행할 조사 대상 선정','핵심 사이트 10곳, 주제별 보완 자료, 새 판 확인 사이트, 참고 목록을 구분하고 조사 목적·원문·기록할 근거와 읽는 순서를 정했다.'),
 ('2027_웹디자인_트렌드_조사실행계획.md','후속 전문 조사 계획','원문 확인부터 정독·실측 대조·교차 비교·보고서 작성·검수까지 9단계. 기본 60시간과 예비 12시간, 사이트별 정독 항목·완료 기준·기록 양식을 담는다. 계획이며 실행 완료 결과가 아니다.'),
 ('2027트렌드조사_원본/2027트렌드조사.md','본인 최초 조사 원문','2027 대상 원문 8개 사이트와 후속 확인용 2개 사이트의 추천 이유·조사 근거·접근 범위·질문을 기록한 본인 원본이다.'),
 ('2027트렌드조사_팀원/01_2027_웹디자인_UX_전문자료조사.md','팀원 원문 1','조사 질문에 따른 웹 전망·실무자 설문·시각디자인·색채·CMF·학술·표준·산업통계의 출처와 LUVOLT 관련 활용 범위를 정리했다.'),
 ('2027트렌드조사_팀원/02_2027_웹디자인_브랜딩_조사질문별자료.md','팀원 원문 2','웹 표현·성능·탐색·접근성·운영, 그래픽·색채, CMF와 한글 타이포그래피 연구를 질문별로 정리했다.'),
 ('2027트렌드조사_팀원/03_2027_디자인트렌드_상황별추천자료.md','팀원 원문 3','웹 레이아웃, 시각디자인, 그래픽·서체, 색채, CMF, 실측·접근성·쇼핑 탐색의 상황별 자료와 기록 양식을 정리했다.'),
 ('2027트렌드조사_팀원/04_2027_시각디자인_웹기술_조사근거.md','팀원 원문 4','시각·컬러 전망, 웹폰트 실측·CSS 설문·접근성·구매·결제 연구, 전년도 비교와 새 판 확인, 인용 예시를 정리했다.'),
 ('2027트렌드조사_팀원/05_2027_디자인트렌드_종합출처조사_김형관.md','팀원 원문 5 김형관','전문 기록 기준과 A·B·C 등급, 분야별 자료·발간 현황·공통 신호·예상 캘린더·FAC 해석을 담는다. 미검증 수치·재인용·발간 예상 표기도 원문 그대로 보존한다.'),
 ('2027트렌드조사_팀원/06_2027_웹시각디자인_분야별전망자료.md','팀원 원문 6','웹·그래픽·색채·서체·국내·아시아 자료와 실측·사용성 자료를 분류하고 Pinterest 발표 확인 및 문헌 기록 방식을 정리했다.'),
 ('2027트렌드조사_팀원/07_2027_디자인트렌드_전망과실측자료.md','팀원 원문 7','웹·시각디자인·색채 전망을 웹 실측·접근성 기준과 구분하고 국내·아시아 출처와 주제별 조사 순서를 정리했다.'),
]
files = [root / row[0] for row in ordered]
assert set(files)==set(root.rglob('*.md'))
images = sorted(root.rglob('*.png'))
assert len(images)==130 and len(files)==17
ids={p.resolve():f'file{i:02d}' for i,p in enumerate(files,1)}
tracked={}
for p in files+images:
    rel=p.relative_to(repo).as_posix()
    r=subprocess.run(['git','show',f'{commit}:{rel}'],capture_output=True)
    tracked[p]=r.returncode==0 and r.stdout==p.read_bytes()
assert all(tracked[p] for p in images)

def url(p, raw=False):
    return (rawbase if raw else base)+quote(p.relative_to(repo).as_posix(),safe='/')

def portable(text,p):
    # Translate only local targets. Existing public source URLs remain unchanged.
    def link(m):
        img,label,dest=m.group(1),m.group(2),m.group(3)
        dest=dest.strip('<>')
        if dest.startswith(('https://','http://','data:')): return m.group(0)
        if dest.startswith('#'):
            return f'[{label}](#{ids[p.resolve()]})'
        local=(p.parent/unquote(dest.split('#')[0])).resolve()
        if not local.exists() and (root/unquote(dest.split('#')[0])).exists():
            local=(root/unquote(dest.split('#')[0])).resolve()
        if local in ids: return f'[{label}](#{ids[local]})'
        if local in tracked and tracked[local]:
            # Evidence stays available at its immutable source; avoid duplicating all screenshots inline.
            return f'[{"증거 이미지 · " if img else ""}{label}]({url(local)})'
        return f'{label} (원문에 기록된 참조: {dest})'
    text=re.sub(r'(!?)\[([^\]\n]*)\]\(([^\s\n)]*)\)',link,text)
    text=re.sub(r'<a id="[^"]*"></a>','',text)
    text=re.sub(r'<summary>(.*?)</summary>',lambda m:'**'+m[1]+'**',text)
    text=text.replace('<details>','').replace('</details>','').replace('<sub>','').replace('</sub>','')
    # Tables become readable records; all source cell values are kept.
    lines=text.splitlines(); result=[]; i=0; fence=False
    while i<len(lines):
        l=lines[i]
        if l.lstrip().startswith('```'): fence=not fence
        if not fence and l.startswith('|') and i+1<len(lines) and re.match(r'^\|[\s:|\-]+\|?$',lines[i+1]):
            headers=[c.strip() for c in l.strip('|').split('|')]
            i+=2
            while i<len(lines) and lines[i].startswith('|'):
                vals=[c.strip() for c in lines[i].strip('|').split('|')]
                result.append('')
                for k,v in zip(headers,vals): result.append(f'- **{k.replace("**","")}:** {v}')
                i+=1
            result.append(''); continue
        if not fence and re.match(r'^#{1,6} ',l):
            m=re.match(r'^(#{1,6}) (.*)',l)
            l='#'*min(6,len(m[1])+2)+' '+m[2]
        result.append(l); i+=1
    return '\n'.join(result).strip()

main=['#  2027년 디자인 트렌드 분석','',
'**전체 결과물 정리 · 자료 기준 2026.12.07**','',
'2026년 사례 관찰에서 출발해 2027년 전문 기록의 출처를 모으고, 조사할 사이트와 실행계획을 확립한 과정을 정리했다. 이 문서는 기존 결과물을 옮겨 정리한 것이며, 후속 전문 조사를 실행해 새로운 결론을 확정한 보고서는 아니다.','',
'## 1. 전체 결과물과 읽는 순서','',
'문서 17개와 증거 이미지 130개를 포함한다. 먼저 아래의 요약을 읽고, 문서별 전체 내용은 뒤의 FILE01~FILE17에서 확인한다. 팀원 원문과 본인 원본도 각각 보존했다.','',
'**권장 순서**','',
'- [사례 분석 종합](#file01)에서 관찰 결과와 한계를 읽는다.',
'- [GDWEB 원자료](#file02)와 [Behance 원자료](#file03)에서 사례별 근거를 확인한다.',
'- [전문 기록 통합](#file07)에서 본인·팀원 자료의 공통점과 차이를 읽는다.',
'- [조사할 사이트](#file08)를 기준으로 대상을 선택한다.',
'- [조사 실행계획](#file09)에 따라 원문 검증·정독·교차 비교를 진행한다.','',
'**현재 상태**','',
'- 작성된 결과: 사례 분석, 관찰 종합, 전문 출처 통합, 사이트 선정, 조사 계획.',
'- 후속 실행 대상: 계획에 따른 문헌별 재확인·정독·수치 검증·교차 비교와 새로운 조사 보고서 작성.',
'- 미작성: 핀터레스트.md. 파일은 존재하지만 본문이 없다.',
'- 2026년 관찰 결과와 2027년 전망·계획은 자료의 시점과 근거가 달라 구분한다.','',
'## 2. 사례 분석에서 확인한 결과','',
'### GDWEB 관찰 범위','',
'기존 보고서는 WEB 부문 최근 선정작 60개를 다룬다. 등록일 범위는 2026.11.04~12.04이며 조사·재조사는 2026.12.04~12.06에 진행됐다. 57개는 원본 화면을 확인했고 ddai·호호컴퍼니·교보 SBI저축은행은 접근 문제로 등록 이미지에서 확인한 시각 범위만 반영했다. 데스크톱의 주요 캡처 기준은 1440 × 900 CSS px이다.','',
'### GDWEB에서 정리한 10가지 방향','',
]
report=(root/'디자인 분석.md').read_text(encoding='utf-8-sig')
for title in re.findall(r'^### 2\.\d+ (.*)$',report,re.M): main.append('- '+title)
main += ['', '큰 장면의 인상에서 상품·실적·과정·행동으로 이어지는 정보 순서를 관찰했다. DOM·CSS 표본 측정, 시각 추정, 미확인은 구분했다. 사용률·전환율·선호도·성과를 이 표본에서 추정하지 않는다.', '',
'### Behance 관찰 범위와 패턴','',
'제공 링크 30개 중 중복을 제외한 고유 프로젝트는 29개다. 부분 시각 분석 14개는 웹 UI 10개와 발표·커버·SNS 자료 4개로 구분한다. 설명·목록만 확인한 2개와 상세·시각 근거를 확보하지 못한 13개도 원자료에 상태를 남겼다.','',
'- 큰 타이포와 이미지로 도입한다.',
'- 비교 대상에 맞는 반복 그리드를 사용한다.',
'- 색과 촬영 시점의 변화로 정보 단계를 구분한다.',
'- 추상 그래픽을 구체적인 기능·문제와 연결한다.',
'- 기기 화면에 따라 단과 행동의 위치를 바꾼다.',
'- 브랜드의 시각 규칙을 웹과 다른 매체에 이어 적용한다.','',
'Behance의 시안·목업에서 본 화면 상태를 실제 스크롤 동작이나 CSS 측정으로 바꾸어 해석하지 않는다. GDWEB의 운영 화면 관찰과 건수를 합산해 빈도를 계산하지 않았다.','',
'### 증거 이미지 예시','',
'아래는 전체 130개 중 대표 장면이다. 전체 파일 목록과 원본 링크는 이미지 자료 목록에 정리했다.','',
]
for f,alt in [('gdweb-28913-첫화면.png','인피니크 전면 그래픽과 워드마크'),('gdweb-28270-다음구간.png','콤미니 반복 상품 그리드')]:
    p=root/'지디웹-이미지'/f
    main += [f'![{alt}]({url(p,True)})','']
main += ['## 3. 전문 기록 통합과 조사 대상','',
'본인 조사 1개와 팀원 조사 7개를 기관·분야별로 통합했다. 같은 기관의 기록도 날짜·판본·열람 범위가 다르면 출처별로 남겼다. 기관별 근거 등급, 미검증 수치와 발간 예상은 원문 기록으로 귀속한다.','',
'**통합 시 구분한 내용**','',
'- Canva의 날짜·원문 확인 범위 차이.',
'- 웹·UX 2027 자료의 발간 현황과 개별 문헌 기록의 차이.',
'- KIDP 2026–2027판과 2027–2028 요약본.',
'- WGSN 공식 발표와 후속 소개 글의 날짜.',
'- Envato 웹 기사·PDF·폰트 자료의 구분.',
'- 일부 수치의 재인용·미검증 표기와 발간 예상, FAC·LUVOLT 등 프로젝트별 해석.','',
'### 우선 조사할 핵심 10곳','',
]
sites=[('Squarespace Circle · ilovecreatives','웹 표현과 인터랙션 전망'),('Canva','시각디자인과 플랫폼 이용 패턴'),('Envato Learn','그래픽·브랜딩·서체와 질감'),('Blaze Type','타이포그래피 전망'),('WGSN × Coloro','색채·시즌 전망'),('Pantone Color Institute','대표색 선정·팔레트'),('한국디자인진흥원 CMF HOW’S','국문 색·소재·마감 보고서'),('Lyssna','UI·UX 실무자 설문과 예상'),('HTTP Archive','웹폰트·성능·접근성 실측'),('WebAIM','자동 접근성 검사 결과')]
for name,why in sites: main.append(f'- **{name}**: {why}.')
main += ['', '보완 자료는 SVGator·State of CSS·Baseline·WCAG, Baymard, HTML Inspiration·Code Barcelona, 국내·아시아·학술 자료, 소비자·기술 배경으로 구분했다. Adobe·Getty·Monotype·iF·NN/g·Figma·Webflow·Pinterest·Shutterstock의 새 판은 실제 공개 상태를 확인할 대상으로 남겼다. 상세 원문 링크와 적용 범위는 FILE08에 있다.','',
'## 4. 후속 조사 실행계획','',
'계획의 기본 작업량은 60시간, 예비 시간은 12시간으로 합계 72시간이다. 완료 기준을 우선하며 시간 상한으로 사용하지 않는다. 하루 집중 작업 6시간 기준 10일과 예비 2일의 예시를 제시했다.','',
]
steps=[('조사 기준과 질문 고정',5),('원문과 판본 재확인',4),('웹디자인 전망 정독',10),('시각디자인과 전문 영역 정독',12),('실무자와 사용자 배경 조사',6),('실측과 적용 조건 대조',8),('주장별 교차 비교',6),('조사 보고서 작성',5),('원문 대조와 최종 검수',4)]
for i,(title,h) in enumerate(steps,1):main.append(f'- **{i}단계 {title}**: {h}시간.')
main += ['', '산출물은 자료 목록, 자료별 정독 기록, 주장별 근거 기록, 트렌드 조사 보고서, 보류·검수 기록이다. 현재 이 산출물들은 계획에 포함된 후속 작성 대상이며, 조사 완료 자료로 간주하지 않는다.','',
'## 5. 전체 문서 목록','']
for i,(rel,role,desc) in enumerate(ordered,1):
    p=root/rel
    main += [f'### FILE{i:02d} {p.name}', '',f'**역할**: {role}', '',desc,'',f'[이 문서 안의 전체 기록](#file{i:02d})','']
    if '/' in rel: main += [f'**보관 위치**: {rel.rsplit("/",1)[0]}','']
    if tracked[p]: main += [f'[저장소의 고정 원문]({url(p)})','']
    else: main += ['**공유 상태**: 현재 저장소 공개본에 없는 파일은 이 Figma 문서의 전체 기록으로 제공한다.','']
main += ['## 6. 이미지 자료 전체 목록','',
'지디웹-이미지 폴더의 PNG 130개다. 기존 캡처·재분석 캡처·신규 사례 캡처를 파일명 그대로 보존한다. 같은 사례의 여러 상태를 다른 사례로 세지 않는다. 아래 주소는 원본과 일치하는 GitHub 커밋에 고정했다.','']
for p in images:main.append(f'- [{p.name}]({url(p)})')
main += ['', '## 7. 파일별 전체 기록','',
'아래 FILE01~FILE17은 폴더의 문서 전체를 담는다. 문장을 요약해 대체하지 않았으며 표는 읽기 쉬운 항목 목록으로, 로컬 문서 참조는 이 문서의 해당 파일 기록으로, 이미지 참조는 공유 가능한 원본 링크로 정리했다. 원문의 판본·미확인·미검증·작성자 해석은 유지한다.','']

parts=[{'kind':'overview','text':'\n'.join(main)}]
coverage=[]
for i,(p,(rel,role,desc)) in enumerate(zip(files,ordered),1):
    text=p.read_text(encoding='utf-8-sig')
    body=portable(text,p) if text else '현재 파일은 비어 있다. 작성된 조사 본문이 없다.'
    header=f'\n\n## FILE{i:02d}\n\n### {p.name}\n\n**자료 역할**: {role}\n\n'
    if '/' in rel:header+=f'**원본 폴더**: {rel.rsplit("/",1)[0]}\n\n'
    content=header+body+'\n'
    # Requests stay well below the 100 KiB UTF-8 request limit.
    pending=''
    chunks=[]
    for line in content.splitlines(keepends=True):
        if pending and len((pending+line).encode('utf-8'))>45000:
            chunks.append(pending);pending=''
        if len(line.encode('utf-8'))>45000:
            for at in range(0,len(line),10000):
                piece=line[at:at+10000]
                if pending:chunks.append(pending);pending=''
                chunks.append(piece)
        else:pending+=line
    if pending:chunks.append(pending)
    for n,ch in enumerate(chunks):parts.append({'kind':f'FILE{i:02d} {n+1}/{len(chunks)}','text':ch})
    coverage.append({'id':f'FILE{i:02d}','path':rel,'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'characters':len(text),'bodyCharacters':len(body),'chunks':len(chunks),'published':tracked[p]})
parts.append({'kind':'completion','text':'\n\n## 정리 완료\n\n문서 17개와 이미지 130개의 정리를 마쳤다. 기존 관찰 결과, 문헌 출처, 미작성 상태와 후속 실행계획을 구분해 기록했다.\n'})
for i,item in enumerate(parts):
    item['index']=i
    (out/f'part{i:03d}.json').write_text(json.dumps(item,ensure_ascii=False),encoding='utf-8')
manifest={'commit':commit,'documents':coverage,'images':[p.relative_to(root).as_posix() for p in images], 'parts':len(parts),'totalCharacters':sum(len(p['text']) for p in parts),'totalBytes':sum(len(p['text'].encode()) for p in parts),'maxPartBytes':max(len(p['text'].encode()) for p in parts)}
(out/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in manifest.items() if k not in ['documents','images']},ensure_ascii=False))
print('17개 문서 및 130개 이미지 목록 일치, 이미지 원본 130개가 공개 커밋의 파일과 일치')
