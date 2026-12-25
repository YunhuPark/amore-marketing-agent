# Amore Marketing Agent

고객 유형과 제품 정보를 바탕으로 화장품 CRM 메시지를 만드는 Streamlit 앱입니다.

> **상태: 미완성 프로토타입.** 화면과 메시지 생성 코드는 있지만, 아래 "지금 막혀 있는 것"을 고쳐야 전체 흐름이 돌아갑니다.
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
| `data/` | 고객 유형 10개, 제품 50개, 브랜드 말투 5개 |

## 지금 막혀 있는 것

- 제품 검색이 쓰는 임베딩 모델 `text-embedding-004`는 2026년 1월 14일에 종료됐습니다. 새 모델로 바꾸고 검색 데이터를 다시 만들어야 합니다.
- CRM 화면이 쓰는 `gemini-2.5-flash`는 새 API 프로젝트에서 404가 나는 모델이라 새 모델로 바꿔야 합니다.
- 자동 테스트는 화면에 넣는 글자의 안전 처리만 확인합니다. 메시지 품질은 아직 평가하지 않았습니다.

## 라이선스

[MIT](LICENSE)
