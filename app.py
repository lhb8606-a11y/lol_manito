# --- 모바일 최적화 CSS ---
st.markdown(
    """
    <style>
    /* 상단/하단 기본 Streamlit 요소 숨김 */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}

    /* 가로 스크롤(오른쪽 넘침) 원천 차단 */
    html, body, [data-testid="stAppViewContainer"], .main {
        overflow-x: hidden !important;
        max-width: 100vw !important;
    }

    /* 화면 폭에 딱 맞게 여백 조정 */
    .block-container {
        width: 100% !important;
        max-width: 480px !important;
        padding-top: 1rem !important;
        padding-bottom: 2rem !important;
        padding-left: 0.85rem !important;
        padding-right: 0.85rem !important;
        box-sizing: border-box !important;
    }

    /* 전체 버튼 터치 영역 및 텍스트 줄바꿈 허용 */
    .stButton {
        width: 100% !important;
    }
    .stButton > button {
        width: 100% !important;
        min-height: 52px;
        padding: 0.5rem 0.4rem !important;
        font-size: 0.95rem !important;
        font-weight: 700;
        border-radius: 14px;
        white-space: normal !important;
        word-break: keep-all !important;
        line-height: 1.25 !important;
        box-sizing: border-box !important;
        transition: all 0.2s ease;
    }

    /* 2열 버튼이 화면을 넘지 않고 정확히 반씩 나눠 가지도록 수정 */
    .st-key-bottom_actions [data-testid="stHorizontalBlock"],
    .st-key-nav_actions [data-testid="stHorizontalBlock"] {
        display: flex !important;
        flex-direction: row !important;
        flex-wrap: nowrap !important;
        gap: 8px !important;
        width: 100% !important;
        box-sizing: border-box !important;
    }
    .st-key-bottom_actions [data-testid="stColumn"],
    .st-key-bottom_actions [data-testid="column"],
    .st-key-nav_actions [data-testid="stColumn"],
    .st-key-nav_actions [data-testid="column"] {
        flex: 1 1 0% !important;
        width: 0 !important;
        min-width: 0 !important;
        max-width: 50% !important;
        box-sizing: border-box !important;
    }

    /* 왼쪽 리셋 버튼 (빨간색) */
    .st-key-btn_reset button {
        background-color: #e53935 !important;
        color: #ffffff !important;
        border: none !important;
    }
    .st-key-btn_reset button:hover {
        background-color: #c62828 !important;
    }

    /* 오른쪽 확인 완료 버튼 (초록색 - 활성화) */
    .st-key-btn_complete button:not(:disabled) {
        background-color: #2e7d32 !important;
        color: #ffffff !important;
        border: none !important;
    }
    .st-key-btn_complete button:not(:disabled):hover {
        background-color: #1b5e20 !important;
    }
    /* 확인 완료 버튼 비활성화 상태 */
    .st-key-btn_complete button:disabled {
        background-color: #424242 !important;
        color: #9e9e9e !important;
        border: 1px solid #616161 !important;
        opacity: 0.65;
    }

    /* 카드 뒤집기 애니메이션 */
    @keyframes flipReveal {
        0% {
            transform: perspective(800px) rotateY(90deg) scale(0.92);
            opacity: 0.2;
        }
        60% {
            transform: perspective(800px) rotateY(-8deg) scale(1.02);
            opacity: 1;
        }
        100% {
            transform: perspective(800px) rotateY(0deg) scale(1);
            opacity: 1;
        }
    }

    .manito-card {
        animation: flipReveal 0.55s cubic-bezier(0.22, 1, 0.36, 1) forwards;
        background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%);
        border: 2px solid #c89b3c;
        border-radius: 20px;
        padding: 32px 16px;
        text-align: center;
        margin: 16px 0 22px 0;
        box-shadow: 0 10px 25px rgba(0, 0, 0, 0.35);
        width: 100%;
        box-sizing: border-box;
    }
    .manito-card-owner {
        color: #94a3b8;
        font-size: 1rem;
        margin-bottom: 10px;
    }
    .manito-card-label {
        color: #e2e8f0;
        font-size: 1.05rem;
        margin-bottom: 14px;
    }
    .manito-card-target {
        color: #facc15;
        font-size: 2rem;
        font-weight: 900;
        letter-spacing: 1px;
        padding: 10px 0;
        word-break: break-all;
    }
    .manito-card-hint {
        color: #64748b;
        font-size: 0.85rem;
        margin-top: 10px;
    }

    /* 경기 진행 중 박스 */
    .ingame-box {
        background: linear-gradient(135deg, #0f172a 0%, #1e1b4b 100%);
        border: 1px solid #4338ca;
        border-radius: 20px;
        padding: 40px 16px;
        text-align: center;
        margin: 20px 0 24px 0;
        width: 100%;
        box-sizing: border-box;
    }
    .ingame-title {
        color: #ffffff;
        font-size: 1.55rem;
        font-weight: 800;
        margin-bottom: 10px;
    }
    .ingame-sub {
        color: #cbd5e1;
        font-size: 0.95rem;
    }

    /* 상단 타이틀 */
    .app-header {
        text-align: center;
        margin-bottom: 1rem;
    }
    .app-header h2 {
        margin-bottom: 4px;
        font-weight: 800;
        font-size: 1.5rem;
    }
    .step-badge {
        display: inline-block;
        background-color: #1e293b;
        color: #facc15;
        padding: 4px 12px;
        border-radius: 999px;
        font-size: 0.85rem;
        font-weight: 700;
        margin-bottom: 8px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)
