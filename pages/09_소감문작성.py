import streamlit as st
from google import genai
from google.genai import types

# 페이지 기본 설정
st.set_page_config(
    page_title="핑크빛 소감문 생성기",
    page_icon="🎀",
    layout="wide"
)

# 알록달록한 분홍색 테마 커스텀 CSS
st.markdown("""
<style>
    /* 전체 배경 그라데이션 */
    .stApp {
        background: linear-gradient(135deg, #fff0f6 0%, #ffe3ec 50%, #f8f0fc 100%);
    }
    /* 상단 타이틀 배너 */
    .main-banner {
        background: linear-gradient(90deg, #ff6b9d 0%, #ff8fab 50%, #c77dff 100%);
        padding: 2rem;
        border-radius: 20px;
        color: white;
        text-align: center;
        box-shadow: 0 8px 20px rgba(255, 107, 157, 0.25);
        margin-bottom: 1.5rem;
    }
    .main-banner h1 {
        color: white !important;
        font-weight: 800;
        margin-bottom: 0.4rem;
    }
    .main-banner p {
        font-size: 1.05rem;
        opacity: 0.95;
        margin: 0;
    }
    /* 섹션 카드 스타일 */
    .section-box {
        background-color: rgba(255, 255, 255, 0.85);
        border: 2px solid #ffb3c6;
        border-radius: 16px;
        padding: 1.2rem 1.5rem;
        margin-bottom: 1rem;
        box-shadow: 0 4px 12px rgba(255, 143, 171, 0.12);
    }
    /* 메인 생성 버튼 스타일 */
    div.stButton > button[kind="primary"] {
        background: linear-gradient(90deg, #ff4d8d 0%, #ff758f 100%);
        color: white;
        border: none;
        border-radius: 14px;
        padding: 0.75rem 1.5rem;
        font-size: 1.15rem;
        font-weight: 700;
        box-shadow: 0 6px 15px rgba(255, 77, 141, 0.35);
        transition: all 0.2s ease;
    }
    div.stButton > button[kind="primary"]:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 20px rgba(255, 77, 141, 0.5);
    }
    /* 탭 스타일 */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
    }
    .stTabs [data-baseweb="tab"] {
        background-color: #ffe5ec;
        border-radius: 10px 10px 0 0;
        padding: 8px 18px;
        color: #c9184a;
        font-weight: 700;
    }
    .stTabs [aria-selected="true"] {
        background-color: #ff4d8d !important;
        color: white !important;
    }
</style>
""", unsafe_allow_html=True)

# 상단 헤더
st.markdown("""
<div class="main-banner">
    <h1>🎀 나만의 소감문 작성 도우미 🎀</h1>
    <p>원하는 핵심 키워드만 쏙쏙 골라 깔끔한 제출용 소감문을 완성해 보세요!</p>
</div>
""", unsafe_allow_html=True)

# Gemini API 클라이언트 초기화
if "gemini_api" not in st.secrets:
    st.error("🚨 Streamlit Secrets에 `gemini_api` 키가 설정되어 있지 않습니다. 설정에서 API 키를 추가해 주세요.")
    st.stop()

client = genai.Client(api_key=st.secrets["gemini_api"])

# 30개 키워드 데이터 정의 (도입부 6 + 전개부 13 + 결론부 11 = 30개)
KEYWORDS = {
    "1. 도입부 (배경 및 계기)": [
        "참여 동기", "사전 기대감", "첫인상", "이전의 나", "사전 준비 과정", "주변의 반응"
    ],
    "2. 전개부 (경험 및 과정)": [
        "가장 인상 깊었던 장면", "새롭게 알게 된 사실", "직면했던 어려움", "극복 과정",
        "인식의 전환 (편견 타파)", "타인과의 교감", "감정의 변화", "나만의 역할과 기여",
        "예상 밖의 변수와 대처", "타인의 모습에서 배운 점", "나의 기존 경험과 연결",
        "가장 몰입했던 순간", "의문과 탐구"
    ],
    "3. 결론부 (성찰 및 다짐)": [
        "내면의 성장", "강점과 약점 발견", "감사함 표현", "아쉬웠던 점",
        "일상으로의 연결", "구체적인 실천 다짐", "타인에게 추천하는 이유",
        "가치관의 확장", "미래의 나에게 남기는 말", "비판적 시각 (발전 제언)",
        "한 줄 요약 (정의)"
    ]
}

# 1단계: 기본 정보 입력
st.markdown("### 🌸 1. 기본 정보 입력")
col1, col2 = st.columns([2, 1])

with col1:
    education_topic = st.text_input(
        "어떤 교육(활동/독서/행사)에 대한 소감문인가요? *",
        placeholder="예: 학교폭력 예방 교육, 노동인권 교육, DMZ 통일 교육 등"
    )

with col2:
    char_limit = st.number_input(
        "목표 글자수 (공백 포함) *",
        min_value=200,
        max_value=5000,
        value=800,
        step=100
    )

# 2단계: 섹션별 키워드 선택 (최소 5개 ~ 최대 20개)
st.markdown("### 💖 2. 소감문에 담을 핵심 요소 선택 (최소 5개 ~ 최대 20개)")
st.caption("도입부, 전개부, 결론부 탭을 눌러 원하는 요소를 자유롭게 선택하세요.")

tab1, tab2, tab3 = st.tabs([
    "🌷 도입부 (6개)",
    "🌺 전개부 (13개)",
    "💐 결론부 (11개)"
])

selected_intro = []
selected_body = []
selected_conclusion = []

with tab1:
    cols = st.columns(3)
    for idx, item in enumerate(KEYWORDS["1. 도입부 (배경 및 계기)"]):
        if cols[idx % 3].checkbox(item, key=f"intro_{idx}"):
            selected_intro.append(item)

with tab2:
    cols = st.columns(3)
    for idx, item in enumerate(KEYWORDS["2. 전개부 (경험 및 과정)"]):
        if cols[idx % 3].checkbox(item, key=f"body_{idx}"):
            selected_body.append(item)

with tab3:
    cols = st.columns(3)
    for idx, item in enumerate(KEYWORDS["3. 결론부 (성찰 및 다짐)"]):
        if cols[idx % 3].checkbox(item, key=f"conc_{idx}"):
            selected_conclusion.append(item)

total_selected = selected_intro + selected_body + selected_conclusion
count = len(total_selected)

# 선택 개수 실시간 안내 배지
if count < 5:
    st.warning(f"현재 **{count}개** 선택됨 — 최소 **5개** 이상 선택해야 합니다. ({5 - count}개 더 선택해 주세요)")
elif count > 20:
    st.error(f"현재 **{count}개** 선택됨 — 최대 **20개**까지만 선택할 수 있습니다. ({count - 20}개 해제해 주세요)")
else:
    st.success(f"현재 **{count}개** 선택됨 (적정 범위입니다! ✨)")
    st.write("**선택된 요소:** " + " · ".join([f"`{k}`" for k in total_selected]))

# 3단계: 선택 사항 (간단한 개인 소감 입력)
st.markdown("### 🍓 3. 나만의 간단한 생각이나 기억에 남는 내용 (선택 사항)")
user_note = st.text_area(
    "꼭 들어가야 할 내용이나 직접 느낀 점을 짧게 적어주시면 글에 자연스럽게 녹여드립니다.",
    placeholder="예: 강사님이 들려주신 실제 사례가 가장 기억에 남았고, 앞으로 친구들의 말에 더 귀 기울여야겠다고 다짐했다.",
    height=110
)

st.markdown("---")

# 소감문 생성 버튼 및 실행
if st.button("✨ 소감문 작성하기", type="primary", use_container_width=True):
    if not education_topic.strip():
        st.error("🚨 어떤 교육(활동)에 대한 소감문인지 먼저 입력해 주세요!")
    elif count < 5 or count > 20:
        st.error("🚨 핵심 요소는 최소 5개에서 최대 20개 사이로 선택해 주세요!")
    else:
        prompt = f"""
당신은 한국어로 제출용·보고서용 소감문을 아주 매끄럽고 진정성 있게 작성하는 글쓰기 전문가입니다.
아래 조건을 모두 반영하여 완성도 높은 소감문을 작성해 주세요.

[작성 조건]
1. 교육/활동 주제: {education_topic}
2. 목표 분량: 공백 포함 약 {char_limit}자 내외 (목표 글자수에 최대한 가깝게 맞출 것)
3. 문체 및 어조: 학교나 기관에 제출하는 보고서·소감문 형식의 차분하고 단정한 문어체('~다.', '~했다.', '~느꼈다.')로 통일할 것.
4. 구성 흐름: 도입부 -> 전개부 -> 결론부의 자연스러운 문단 흐름을 갖추되, 본문 안에 '도입부:', '전개부:', '결론부:' 같은 소제목이나 번호, 글머리 기호는 절대 쓰지 말고 완성된 줄글(문단 형태)로만 작성할 것.
5. 반영할 핵심 요소 (총 {count}개):
   - 도입부 요소: {', '.join(selected_intro) if selected_intro else '자연스러운 도입'}
   - 전개부 요소: {', '.join(selected_body) if selected_body else '교육 과정의 핵심 경험'}
   - 결론부 요소: {', '.join(selected_conclusion) if selected_conclusion else '성찰과 향후 다짐'}
6. 사용자 추가 메모(반영할 내용): {user_note.strip() if user_note.strip() else '별도 메모 없음 (주제와 선택한 요소에 맞춰 자연스럽게 작성)'}

불필요한 인사말이나 설명 없이 완성된 소감문 본문만 출력하세요.
"""
        with st.spinner("🎀 핑크빛 영감을 모아 소감문을 작성하고 있어요..."):
            try:
                response = client.models.generate_content(
                    model="gemini-2.5-flash",
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        temperature=0.7,
                    )
                )
                result_text = response.text.strip()
                actual_len = len(result_text)

                st.balloons()
                st.markdown("### 💌 완성된 소감문")
                st.info(f"작성된 글자수: **공백 포함 {actual_len}자** (목표: {char_limit}자) · 우측 상단 복사 아이콘을 눌러 바로 복사할 수 있습니다.")
                
                # 원클릭 복사가 가능한 코드 블록 형태로 출력 (자동 줄바꿈 지원)
                st.code(result_text, language=None, wrap_lines=True)

            except Exception as e:
                st.error(f"소감문 생성 중 오류가 발생했습니다: {e}")
