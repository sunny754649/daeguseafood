# 대구횟집 공식 웹사이트 (daeguseafood)

> ⚠️ **2026-12-10 밤, 디자인 시안 C 최종본으로 교체되어 운영 중입니다.**
> - 지금 페이지는 **`style.css`(루트)** 를 쓰는 완성된 정적 HTML이고, 사진·영상은 **`assets/`** 에 있습니다.
> - **`python3 build.py`를 실행하지 마세요.** 이 스크립트는 구(아이보리·네이비 v2) 페이지를 다시 만들어
>   `index.html`을 덮어씁니다. 문구·메뉴를 고칠 때는 HTML을 직접 고치세요.
> - 아래 1~6번 설명 중 `data/site-data.json`·`build.py`·`assets/css`·`images/` 관련 부분은 **구버전 기준**입니다.
>   현재 배포·수정 절차는 `work/redesign-proposals/deploy-c/DEPLOY-NOTES.md` 와
>   `work/daeguseafood-final-evidence/deploy-c-2026-12-10.md` 를 봅니다.
> - 배포는 Git 연결이 아니라 **직접 업로드(ZIP)** 방식입니다. `site/daeguseafood/`를 ZIP으로 묶어
>   Cloudflare 대시보드 → Workers 및 Pages → `daeguseafood` → *배포 생성* 에 올립니다.

부산 자갈치시장 **대구횟집**의 독립 정식 웹사이트입니다.
순수 HTML · CSS · JavaScript 정적 사이트라서 특별한 서버나 프로그램 없이 어디서든 열립니다.
5개 언어(한국어 · 영어 · 일본어 · 중국어 간체 · 중국어 번체) 페이지가 각각 따로 있고,
검색 로봇과 AI 검색(ChatGPT · Perplexity 등)이 읽을 수 있도록 모든 내용이 HTML에 그대로 들어 있습니다.

- 공식 주소: **`https://daeguseafood.com`** (Cloudflare Pages 프로젝트 `daeguseafood`)
- `www.daeguseafood.com`도 연결되어 있지만, Cloudflare 리디렉션 규칙(`www → https://daeguseafood.com (301)`)이
  경로와 쿼리를 유지한 채 루트 주소로 넘깁니다. 대표 주소는 항상 `https://daeguseafood.com` 하나입니다.
- 매장 정보: 부산광역시 중구 자갈치해안로 57 1층 · 051-241-7245 · 매일 09:30–22:00

---

## 1. 파일 구조

```
site/daeguseafood/
├── index.html            한국어 페이지 (/)            ← build.py가 자동 생성
├── en/index.html         영어 페이지 (/en/)           ← build.py가 자동 생성
├── ja/index.html         일본어 페이지 (/ja/)         ← build.py가 자동 생성
├── zh-cn/index.html      중국어 간체 (/zh-cn/)        ← build.py가 자동 생성
├── zh-tw/index.html      중국어 번체 (/zh-tw/)        ← build.py가 자동 생성
├── sitemap.xml           검색엔진용 페이지 목록        ← build.py가 자동 생성
├── llms.txt              AI 검색용 매장 요약          ← build.py가 자동 생성
├── robots.txt            크롤러 허용 규칙              ← build.py가 자동 생성
│
├── data/site-data.json   ★ 모든 문구·메뉴·가격·링크가 모인 설정 파일 (여기만 고치면 됨)
├── build.py              5개 언어 페이지를 다시 만드는 빌드 스크립트
├── assets/css/style.css  공통 디자인(색·글꼴·레이아웃)
├── assets/js/main.js     메뉴 카테고리 필터 + 사진 크게 보기 (없어도 내용은 다 보임)
├── images/               매장·음식 사진 4장 (배포용 · 1440px 이하로 줄인 파일)
├── originals/images/     위 사진의 휴대폰 원본 4장 (1536~2048px · 배포에는 쓰지 않음)
├── favicon.svg           탭 아이콘
└── README.md             이 문서
```

> `← build.py가 자동 생성` 표시가 있는 파일은 **직접 고치지 마세요.**
> 다음 빌드 때 덮어쓰여집니다. 내용은 항상 `data/site-data.json`에서 고칩니다.

### 디자인 구조 (2026-12-10 리뉴얼 v2)

화면 디자인은 `assets/css/style.css` 하나에 들어 있고, 파일이 두 층으로 나뉩니다.

1. **위쪽 기본 스타일** — 페이지 구조(격자·여백·메뉴 줄 등)를 잡는 부분입니다.
2. **아래쪽 `Heritage editorial redesign` 블록** — 리뉴얼 v2의 색·서체·레이아웃입니다.
   한지 아이보리(`--paper #f7f4ed`) · 딥그린(`--sea #283d38`) · 황동(`--brass #88765c`),
   각진 모서리, 딥그린 푸터. 위쪽 스타일의 색은 이 블록의 `:root` 변수로 덮입니다.
3. **맨 끝 `Preserve original photo proportions` 블록** — 사진을 자르지 않고
   원본 비율 그대로 보여 주는 규칙(`aspect-ratio:auto` · `height:auto` · `object-fit:contain`).
   사진이 잘리거나 비율이 깨지면 이 블록을 지우지 말고 여기서 고칩니다.

색을 바꾸려면 2번 블록의 `:root` 값만 고치면 5개 언어 페이지가 한꺼번에 바뀝니다.
레이아웃(칸 수·간격)을 바꾸려면 2·3번 블록의 해당 규칙을 고칩니다.

---

## 2. 무엇을 어디서 고치나

| 고치고 싶은 것 | 고칠 곳 |
|---|---|
| 메뉴 이름·가격 | `data/site-data.json` → `menu` |
| 영업시간·전화·주소 | `data/site-data.json` → `site.hours`, `site.phone`, `site.address` |
| 홈페이지 브랜드 표기(DAEGU SEAFOOD · SINCE 1984) | `data/site-data.json` → `site.brand` |
| 소개 문구·FAQ·버튼 글자 | `data/site-data.json` → `languages.ko.ui` (언어별로 `en`, `ja`, `zh`, `zh-tw`) |
| 검색에 나오는 제목·설명 | `data/site-data.json` → `languages.ko.meta` |
| 사진 | `images/` 폴더의 파일 교체 |
| 색·글꼴·여백 | `assets/css/style.css` 아래쪽 `Heritage editorial redesign` 블록 |
| 사이트 주소(도메인) | `data/site-data.json` → `site.baseUrl` |

### 메뉴 가격 바꾸기 (예: 모둠회 소 70,000원 → 75,000원)

```json
{
  "category": "sashimi",
  "representative": true,
  "price": 75000,
  "names": {
    "ko": "모둠회 (소)",
    "en": "Assorted Sashimi (S)",
    "ja": "刺身盛り合わせ (小)",
    "zh": "综合生鱼片 (小)",
    "zh-tw": "綜合生魚片 (小)"
  }
}
```

`price`는 **숫자만** 적습니다(쉼표·원 표시 없이). 화면에는 한국어 페이지에서 `75,000원`,
나머지 언어에서는 `₩75,000`으로 자동 표시됩니다.

### 사진 바꾸기

1. 새 사진을 준비합니다. (가로·세로 **1440px 이하**, 파일 크기 **300KB 이하** 권장)
2. `images/` 안의 같은 이름 파일을 덮어씁니다.
   - `exterior.jpg` 매장 외관 · `grilled-fish.jpg` 모둠생선구이 · `haemultang.jpg` 해물탕 · `pajeon.jpg` 해물파전
3. 사진 크기가 바뀌었다면 `data/site-data.json` → `site.images`의 `width`·`height`도 새 크기로 고칩니다.
   (모바일에서 화면이 밀리지 않게 하는 값입니다.)

---

## 3. 수정하는 두 가지 방법

### 방법 ① GitHub 웹에서 직접 수정 (프로그램 설치 없이)

1. GitHub에서 이 사이트 저장소의 `data/site-data.json` 파일을 엽니다.
2. 오른쪽 위 **연필(Edit)** 아이콘을 누르고 값을 고칩니다.
3. **Commit changes**를 누릅니다.
4. Cloudflare Pages가 연결되어 있으면 → 자동으로 다시 빌드·배포됩니다.
   단, 이때 Cloudflare 빌드 설정의 **Build command**가 `python3 build.py`로 되어 있어야
   `index.html` 등이 새로 만들어집니다. (아래 4번 참고)

> 메뉴·가격처럼 여러 곳에 반복되는 값은 `languages.*.ui.faqs` 안의 문구에도 들어 있습니다.
> 예를 들어 회정식 가격을 바꾸면 `faqs`의 "혼자 가도 식사할 수 있나요?" 답변도 함께 고쳐 주세요.

### 방법 ② 내 컴퓨터에서 `build.py` 실행 (결과를 눈으로 확인하고 싶을 때)

필요한 것: **Python 3.8 이상** (추가 설치 프로그램 없음)

```bash
cd site/daeguseafood
python3 build.py
```

그러면 `index.html`, `en/`, `ja/`, `zh-cn/`, `zh-tw/`, `sitemap.xml`, `llms.txt`, `robots.txt`가
한 번에 다시 만들어집니다. 브라우저에서 `index.html`을 열어 확인한 뒤 GitHub에 올리면 됩니다.

도메인만 바꿔서 빌드하고 싶을 때:

```bash
python3 build.py --base https://daeguseafood.com
```

---

## 4. Cloudflare Pages 배포 · 자동 재배포

1. Cloudflare 대시보드 → **Workers & Pages → Create → Pages → Connect to Git**
2. 저장소를 선택하고 아래처럼 설정합니다.
   - **Framework preset**: `None`
   - **Build command**: `python3 build.py`
   - **Build output directory**: `/` (저장소에 `site/daeguseafood` 폴더가 함께 있다면 Root directory를 `site/daeguseafood`로 지정)
3. **Save and Deploy** → 배포가 끝나면 `https://daeguseafood.pages.dev` 주소가 나오고,
   사용자 지정 도메인을 붙이면 공식 주소 `https://daeguseafood.com`으로 열립니다.

> 현재 프로젝트는 Git 연결 없이 **직접 업로드(자산 업로드)** 방식으로 배포되어 있습니다.
> GitHub에 올리는 것만으로는 사이트가 바뀌지 않으니, 수정 후에는 `python3 build.py`로 다시 빌드하고
> 대시보드 **배포 생성 → `work/daeguseafood-deploy.zip` 업로드 → 저장 및 배포** 순서로 올립니다.
> (Git 저장소를 연결하면 그때부터 push만으로 자동 배포됩니다.)
4. 이후 `data/site-data.json`이나 `assets/`, `images/`를 고쳐 GitHub에 올리기만 하면
   Cloudflare가 자동으로 다시 빌드해 몇 분 안에 사이트에 반영됩니다.

빌드 명령을 쓰지 않고 미리 만들어진 HTML을 그대로 올리고 싶다면,
Build command를 비우고 Build output directory만 `site/daeguseafood`로 지정해도 됩니다.
(이 경우 수정 후 반드시 로컬에서 `python3 build.py`를 실행하고 생성된 HTML까지 함께 올려야 합니다.)

---

## 5. `daeguseafood.com` 도메인 (2026-12-10 연결 완료)

1. Cloudflare Pages 프로젝트 → **Custom domains → Set up a domain**
2. `daeguseafood.com`을 입력하고, 이어서 `www.daeguseafood.com`도 추가합니다.
3. 도메인을 Cloudflare에서 구매했다면 DNS 레코드가 자동으로 만들어집니다.
   다른 업체에서 구매했다면 안내되는 CNAME 값을 그 업체 DNS에 넣습니다.
4. 인증서가 발급되면(보통 몇 분) `https://daeguseafood.com`으로 접속됩니다.
5. **주소를 공식 도메인으로 맞춥니다.** 지금은 `data/site-data.json`의
   `site.baseUrl`이 `https://daeguseafood.com`으로 되어 있으므로 `python3 build.py`만 실행하면 됩니다.
   다른 주소로 임시 빌드하려면 `python3 build.py --base https://daeguseafood.pages.dev`처럼
   `--base`를 줍니다.
   이 값이 `canonical`, `hreflang`, Open Graph, `sitemap.xml`, `llms.txt`, `robots.txt`에
   한꺼번에 반영됩니다.

---

## 6. SEO · AI 검색(GEO) 설정 요약

| 항목 | 내용 |
|---|---|
| 언어별 페이지 | `/`, `/en/`, `/ja/`, `/zh-cn/`, `/zh-tw/` — 5개 페이지 모두 HTML에 전체 내용이 정적으로 들어 있음 |
| `hreflang` | 5개 언어 + `x-default` 상호 연결 (각 페이지 `<head>`) |
| `canonical` | 각 페이지 자기 주소 |
| 구조화 데이터 | `Restaurant`(주소·좌표·영업시간·34개 메뉴·가격·sameAs), `FAQPage` |
| `sameAs` | 네이버 플레이스, 구글 지도, MUFKO, 카카오맵 |
| `robots.txt` | Googlebot · Yeti(네이버) · Bingbot · GPTBot · OAI-SearchBot · ChatGPT-User · PerplexityBot · Google-Extended · ClaudeBot 등 허용 + `Sitemap:` |
| `sitemap.xml` | 5개 언어 URL + `xhtml:link` hreflang + 대표 사진 |
| `llms.txt` | AI 검색이 그대로 인용할 수 있는 매장·메뉴·가격·다국어 URL 요약 |

사진은 첫 화면 사진만 즉시 로드하고 나머지는 `loading="lazy"`로 미룹니다.
모든 사진에 `width`·`height`가 있어 화면이 흔들리지 않습니다.

---

## 7. 확인 방법 (검증)

```bash
cd site/daeguseafood

# 1) 구조화 데이터(JSON-LD) 문법 확인
python3 - <<'PY'
import json, re, pathlib
for p in ["index.html", "en/index.html", "ja/index.html", "zh-cn/index.html", "zh-tw/index.html"]:
    html = pathlib.Path(p).read_text(encoding="utf-8")
    blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)
    print(p, len(blocks), "블록", "OK" if all(json.loads(b) for b in blocks) else "오류")
PY

# 2) sitemap.xml 문법 확인
python3 -c "import xml.etree.ElementTree as ET; ET.parse('sitemap.xml'); print('sitemap.xml OK')"
```

브라우저 확인 포인트
- 상단 언어 버튼(한국어 / EN / 日本語 / 简中 / 繁中)을 누르면 각 언어 페이지로 이동
- 메뉴 탭(전체 · 활어회 · 탕·식사 · 해산물·구이)으로 메뉴를 걸러 볼 수 있음
- 사진을 누르면 크게 보기, `Esc` 또는 바깥을 누르면 닫힘
- 자바스크립트를 꺼도 메뉴 34개와 가격, 연락처, FAQ가 모두 보임

---

## 8. 기억해 둘 것

- **검색엔진 소유확인 파일은 지우지 않습니다.** 네이버 서치어드바이저가 1년마다 다시 확인하므로
  `navercdaace2a798bcf51c6d0dda213857de9.html`(루트, 67바이트)과 `index.html`의
  `<meta name="naver-site-verification" …>` 태그를 그대로 둡니다. `build.py`는 이 파일을 건드리지 않습니다.
- **`_redirects`의 한 줄은 지우지 않습니다.** Cloudflare Pages는 `/파일.html` 요청을 `/파일`로 308 리디렉션하는데,
  네이버는 정확한 파일 주소에서 200을 기대합니다. 그래서 `_redirects`에서 그 주소만 200 프록시로 처리합니다.
- **가격을 바꾸면 세 곳을 함께 고칩니다.** 네이버 스마트플레이스 메뉴, MUFKO 등록 정보, 이 웹사이트.
- 무슬림 프렌들리 안내는 **"공식 할랄 인증 아님"** 문구를 빼지 않습니다. (MUFKO 등록 등급과 같은 내용)
- 리뷰 이벤트(미니 해물파전·음료수)는 매장 QR 안내물로만 쓰고, 웹사이트에는 올리지 않습니다.
- 사진 원본(휴대폰 원본 해상도)은 백업 ZIP 안 `originals/images/`에 들어 있습니다.
