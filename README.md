# 🦞 OpenClaw Blog Image Generator

Gemini AI를 활용하여 OpenClaw 교육 블로그 글에 필요한 9개의 이미지를 한 번에 자동 생성하는 Streamlit 앱입니다.

## 🚀 설치 및 실행

### 1단계: 패키지 설치

```bash
pip install -r requirements.txt
```

> **참고:** 기존에 `google-generativeai` 패키지를 사용하셨다면, 새로운 `google-genai` 패키지가 별도로 설치됩니다 (충돌 없음).

### 2단계: 앱 실행

```bash
streamlit run openclaw_blog_image_generator.py
```

### 3단계: API 키 입력 후 사용

1. 사이드바에 **Google AI API Key** 입력
2. **Prompts** 탭에서 프롬프트 확인/수정
3. **Generate Images** 탭에서 **🚀 Generate All 9 Images** 클릭
4. **Gallery & Download** 탭에서 결과 확인 및 ZIP 다운로드

## 🔑 API 키 준비

1. [Google AI Studio](https://aistudio.google.com/apikey)에서 API 키 발급
2. 이미지 생성은 **유료 기능**입니다 (약 $0.03/이미지)
3. Billing 설정이 되어 있어야 합니다

## 🎨 생성되는 이미지 목록

| # | 이미지 | 블로그 위치 |
|---|--------|------------|
| 1 | 졸업모 쓴 랍스터 마스코트 (히어로) | 글 최상단 |
| 2 | 전통 AI vs 에이전틱 AI 비교 | What Is OpenClaw? 섹션 |
| 3 | OpenClaw 진화 타임라인 | A Brief History 섹션 |
| 4 | 교사의 아침 AI 브리핑 | Why Educators Care 섹션 |
| 5 | 교육 AI 활용 6종 아이콘 | Practical Applications 섹션 |
| 6 | 장점 vs 위험 균형 저울 | Challenges & Risks 섹션 |
| 7 | 교육자 준비 로드맵 | How to Prepare 섹션 |
| 8 | 미래 AI 교실 풍경 | Bigger Picture 섹션 |
| 9 | 마무리 랍스터 선생님 | Conclusion |

## 💡 팁

- **Rate Limit**: 요청 간 대기 시간을 3초 이상으로 설정하세요
- **프롬프트 수정**: Prompts 탭에서 자유롭게 수정 가능
- **개별 재생성**: 마음에 안 드는 이미지만 골라서 다시 생성 가능
- **모델 선택**: `gemini-2.5-flash-image`가 이미지 생성에 가장 적합합니다
