# Amore Marketing Agent

### 메시지 생성 검증

- 기본 화면은 빈 주제, API 키 누락, 빈 AI 응답을 오류로 처리합니다.
- CRM 화면은 추천 제품 개수가 양의 정수인지 검사하고, 검색 결과가 없으면 AI를 호출하지 않습니다.
- CRM 응답은 `제목:` 다음에 `본문:`이 있어야 하며, 제목 1~40자·본문 1~350자를 지켜야 합니다. 여러 줄 본문은 공백으로 연결하고, 누락·중복 라벨이나 길이 초과는 재생성이 필요한 오류로 처리합니다.
- `python -m unittest discover -s tests`로 API 키나 외부 서비스 없이 회귀 테스트를 실행합니다. 이 검증은 문장의 사실성이나 실제 모델의 응답 품질을 보장하지 않습니다.

고객 유형과 제품 정보를 바탕으로 화장품 CRM 메시지를 만드는 Streamlit 앱입니다.

> **상태: 미완성 프로토타입.** 막혀 있던 모델은 바꿨지만 전체 흐름은 아직 실제 키로 확인하지 않았습니다(아래 "아직 확인하지 못한 것").
> 제품, 가격, 고객 데이터는 스크립트로 만든 더미 데이터이며 실제 상품 정보가 아닙니다.

## 화면 두 가지

| 실행 | 하는 일 |
|---|---|
| `streamlit run app.py` | 타겟, 제품, 말투, 강조 키워드를 넣으면 Gemini가 문구를 만듭니다. |
| `streamlit run src/ui/app.py` | 고객 유형과 발송 목적을 고르면 제품 50개 중 맞는 것을 찾아 메시지를 만듭니다. |

## 실행

Python 3.12에서 문법 검사를 하고 있습니다(CI).

```bash
python -m venv venv
venv\Scripts\activate          # macOS·Linux: source venv/bin/activate
pip install -r requirements.txt
```

`config` 폴더를 만들고 그 안에 `.env` 파일로 키를 넣습니다. 키는 저장소에 올리지 마세요.

```env
GOOGLE_API_KEY=내_키
```

## 구조

| 경로 | 내용 |
|---|---|
| `app.py` | 간단한 문구 생성 화면 |
| `src/ui/app.py` | 고객 유형별 CRM 메시지 화면 |
| `src/agent/message_generator.py` | 제품 검색 결과로 메시지 생성 (LangChain + Gemini) |
| `src/rag/vector_store.py` | 제품 검색 (Chroma + Google 임베딩) |
| `src/crawling/data_generator.py` | 연습용 데이터 생성 |
| `eval/` | 메시지 품질 평가 (promptfoo + 규칙 검사) |
| `data/` | 고객 유형 10개, 제품 50개, 브랜드 말투 5개 |

## 메시지 품질 평가

[promptfoo](https://github.com/promptfoo/promptfoo)로 고객 10명 × 목적 3가지, 메시지 30개를 실제로 만들어 규칙으로 검사합니다. Gemini를 30번 부릅니다.

```bash
npx promptfoo@0.128.0 eval -c eval/promptfooconfig.yaml -o eval/results.json --no-cache
```

글자 수, 추천하지 않은 제품이나 없는 가격·할인율을 지어냈는지, 의약품으로 오해할 말, 고객 ID 노출, 브랜드 말투를 봅니다(`eval/checks.py`). 문장이 매력적인지는 판단하지 않고, 법률 검토를 대신하지도 않습니다. Node 22.22 이상이 필요합니다.

내 컴퓨터에 설치하지 않고 GitHub에서도 돌릴 수 있습니다. 저장소 **Settings → Secrets and variables → Actions**에 `GOOGLE_API_KEY`를 추가하고, **Actions → 메시지 품질 평가 → Run workflow**를 누르면 결과가 실행 화면에 표로 나옵니다.

## 아직 확인하지 못한 것

- 종료된 모델을 새 모델로 바꿨습니다: 임베딩 `text-embedding-004` → `gemini-embedding-001`, 문구 `gemini-2.5-flash` → `gemini-3.5-flash-lite`. **실제 키로 전체 흐름을 돌려 보지는 않았습니다.** 다른 모델은 `EMBEDDING_MODEL`, `GEMINI_MODEL` 환경 변수로 바꿉니다.
- 위 품질 평가도 실제 모델로는 아직 돌리지 않아 점수가 없습니다.

## 라이선스

[MIT](LICENSE)
