# DeepSeek-R1 RAG Chatbot

LangChain, DeepSeek-R1, ChromaDB, Streamlit을 사용한 멀티턴 RAG 챗봇 과제입니다.

## 구현 요구사항

- DeepSeek-R1 모델 사용
- LangChain 기반 챗봇 아키텍처 구현
- 멀티턴 대화 기능 구현
- RAG 기반 문서 검색 및 질의응답 기능 구현
- Chroma 벡터 데이터베이스 연동
- Streamlit 기반 웹 UI 개발

## 프로젝트 구조

```text
.
├── app.py
├── chatbot/
│   ├── __init__.py
│   ├── config.py
│   ├── document_loader.py
│   ├── rag_chain.py
│   └── vector_store.py
├── data/
│   └── 2040_seoul_plan.pdf
├── sample_docs/
│   └── global_education_program.md
├── scripts/
│   └── run.sh
├── .env.example
├── requirements.txt
└── README.md
```

## 실행 방법

### 스크립트로 한 번에 실행

아래 명령어 하나로 가상환경 생성, 패키지 설치, Ollama 서버 확인, 모델 다운로드, Streamlit 실행까지 처리할 수 있습니다.

```bash
chmod +x scripts/run.sh
./scripts/run.sh
```

실행 후 터미널에 표시되는 Streamlit 주소로 접속하면 됩니다. 기본 주소는 `http://localhost:8501`입니다.

기본 모델은 빠른 실행을 위해 `deepseek-r1:1.5b`로 설정되어 있습니다. 다른 DeepSeek-R1 모델을 쓰고 싶으면 아래처럼 실행할 수 있습니다.

```bash
DEEPSEEK_MODEL=deepseek-r1:7b ./scripts/run.sh
```

### 수동 실행

수동으로 실행하려면 아래 순서를 따릅니다.

1. 가상환경을 만들고 패키지를 설치합니다.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

2. Ollama를 설치한 뒤 DeepSeek-R1과 임베딩 모델을 내려받습니다.

```bash
ollama pull deepseek-r1:1.5b
ollama pull nomic-embed-text
```

3. 환경변수 파일을 준비합니다.

```bash
cp .env.example .env
```

4. Streamlit 앱을 실행합니다.

```bash
streamlit run app.py
```

## 사용 방법

1. 사이드바에서 `data 폴더 인덱싱` 버튼을 누르거나 PDF, TXT, Markdown, DOCX 문서를 업로드합니다.
2. 인덱싱 버튼을 눌러 ChromaDB에 벡터를 저장합니다.
3. 채팅창에서 문서 내용에 대해 질문합니다.
4. 이전 대화 내용이 함께 전달되므로 후속 질문이 가능합니다.

## data 폴더

`data/` 폴더에 넣은 PDF, TXT, Markdown, DOCX 파일은 앱의 `data 폴더 인덱싱` 버튼으로 한 번에 읽을 수 있습니다. 기본 데이터로 `2040_seoul_plan.pdf`를 포함했습니다.

## 주요 기능

### DeepSeek-R1

Ollama의 `deepseek-r1:1.5b` 모델을 LangChain의 `ChatOllama`로 연결했습니다. `.env`에서 모델명을 바꾸면 `deepseek-r1:7b` 같은 다른 DeepSeek-R1 태그도 사용할 수 있습니다. Ollama 서버는 기본 주소인 `http://localhost:11434`를 사용합니다.

### LangChain 아키텍처

문서 로딩, 벡터 저장, RAG 체인 생성을 각각 모듈로 분리했습니다.

### 멀티턴 대화

Streamlit의 `session_state`에 대화 기록을 저장하고, LangChain 메시지 형식으로 변환해 모델 프롬프트에 전달합니다.

### RAG 질의응답

사용자 질문과 관련 있는 문서 조각을 ChromaDB에서 검색한 뒤, 검색 결과와 대화 기록을 함께 DeepSeek-R1에 전달합니다.

### 벡터 데이터베이스

ChromaDB를 로컬 영구 저장소로 사용합니다. 기본 저장 경로는 `./chroma_db`입니다.

## 테스트 질문 예시

`data/2040_seoul_plan.pdf`를 인덱싱한 뒤 아래 질문을 입력해볼 수 있습니다.

- 2040 서울도시기본계획의 핵심 방향을 요약해줘.
- 문서에서 주거와 교통 관련 내용을 찾아서 정리해줘.
- 서울시가 제시하는 미래 도시상은 무엇이야?
