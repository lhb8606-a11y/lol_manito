import json
import os
import random
import re
import string
import pandas as pd
import streamlit as st

# --- 페이지 기본 설정 ---
st.set_page_config(
    page_title="LoL 마니또 게임",
    page_icon="🎮",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# --- 기본 5인 닉네임 및 방 데이터 저장 폴더 ---
DEFAULT_PLAYERS = [
    "멘탈지존",
    "송블루",
    "배변엔돌체라떼",
    "체리쥬빌뤠",
    "양학살이요",
]
STATE_DIR = "rooms"
os.makedirs(STATE_DIR, exist_ok=True)

# --- 모바일 최적화 CSS ---
CUSTOM_CSS = """
<style>
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}
header {visibility: hidden;}

html, body, [data-testid="stAppViewContainer"], .main {
    overflow-x: hidden !important;
    max-width: 100vw !important;
}

.block-container {
    width: 100% !important;
    max-width: 480px !important;
    padding-top: 1rem !important;
    padding-bottom: 2rem !important;
    padding-left: 0.85rem !important;
    padding-right: 0.85rem !important;
    box-sizing: border-box !important;
}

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

.st-key-bottom_actions [data-testid="stHorizontalBlock"],
.st-key-nav_actions [data-testid="stHorizontalBlock"],
.st-key-room_actions [data-testid="stHorizontalBlock"] {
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
.st-key-nav_actions [data-testid="column"],
.st-key-room_actions [data-testid="stColumn"],
.st-key-room_actions [data-testid="column"] {
    flex: 1 1 0% !important;
    width: 0 !important;
    min-width: 0 !important;
    max-width: 50% !important;
    box-sizing: border-box !important;
}

.st-key-btn_reset button {
    background-color: #e53935 !important;
    color: #ffffff !important;
    border: none !important;
}
.st-key-btn_reset button:hover {
    background-color: #c62828 !important;
}

.st-key-btn_complete button:not(:disabled) {
    background-color: #2e7d32 !important;
    color: #ffffff !important;
    border: none !important;
}
.st-key-btn_complete button:not(:disabled):hover {
    background-color: #1b5e20 !important;
}
.st-key-btn_complete button:disabled {
    background-color: #424242 !important;
    color: #9e9e9e !important;
    border: 1px solid #616161 !important;
    opacity: 0.65;
}

@keyframes flipReveal {
    0% { transform: perspective(800px) rotateY(90deg) scale(0.92); opacity: 0.2; }
    60% { transform: perspective(800px) rotateY(-8deg) scale(1.02); opacity: 1; }
    100% { transform: perspective(800px) rotateY(0deg) scale(1); opacity: 1; }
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
.manito-card-owner { color: #94a3b8; font-size: 1rem; margin-bottom: 10px; }
.manito-card-label { color: #e2e8f0; font-size: 1.05rem; margin-bottom: 14px; }
.manito-card-target {
    color: #facc15;
    font-size: 2rem;
    font-weight: 900;
    letter-spacing: 1px;
    padding: 10px 0;
    word-break: break-all;
}
.manito-card-hint { color: #64748b; font-size: 0.85rem; margin-top: 10px; }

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
.ingame-title { color: #ffffff; font-size: 1.55rem; font-weight: 800; margin-bottom: 10px; }
.ingame-sub { color: #cbd5e1; font-size: 0.95rem; }

.app-header { text-align: center; margin-bottom: 1rem; }
.app-header h2 { margin-bottom: 4px; font-weight: 800; font-size: 1.5rem; }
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
.room-bar { display: flex; justify-content: center; margin-bottom: 0.6rem; }
.room-pill {
    background-color: #0f172a;
    color: #93c5fd;
    border: 1px solid #1d4ed8;
    padding: 3px 12px;
    border-radius: 999px;
    font-size: 0.8rem;
    font-weight: 700;
    letter-spacing: 0.5px;
}
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


# --- 방 코드 유틸리티 ---
def sanitize_room_code(code: str) -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9가-힣_-]", "", code.strip())
    return cleaned.upper()[:16]


def generate_room_code() -> str:
    chars = string.ascii_uppercase + string.digits
    return "".join(random.choices(chars, k=4))


def get_state_file(room_code: str) -> str:
    return os.path.join(STATE_DIR, f"room_{room_code}.json")


# --- 방별 상태 자동 저장 / 불러오기 ---
def save_state():
    room_code = st.session_state.get("room_code")
    if not room_code:
        return
    data = {
        "step": st.session_state.step,
        "num_players": st.session_state.num_players,
        "players": st.session_state.players,
        "total_games": st.session_state.total_games,
        "current_game": st.session_state.current_game,
        "current_mapping": st.session_state.current_mapping,
        "checked_players": list(st.session_state.checked_players),
        "all_results": st.session_state.all_results,
    }
    try:
        with open(get_state_file(room_code), "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except Exception:
        pass


def load_state(room_code: str) -> dict | None:
    path = get_state_file(room_code)
    if not os.path.exists(path):
        return None
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return None


def clear_saved_state(room_code: str):
    if not room_code:
        return
    path = get_state_file(room_code)
    if os.path.exists(path):
        try:
            os.remove(path)
        except Exception:
            pass


# --- 완전순열(자기 자신 제외 + 직전 경기 마니또 제외) 생성 ---
def generate_manito(
    players: list[str],
    prev_mapping: dict[str, str] | None = None,
) -> dict[str, str]:
    if len(players) < 2:
        return {players[0]: players[0]} if players else {}

    targets = players[:]
    avoid_prev = bool(prev_mapping) and len(players) >= 3

    for _ in range(10000):
        random.shuffle(targets)
        if all(
            p != t and (not avoid_prev or prev_mapping.get(p) != t)
            for p, t in zip(players, targets)
        ):
            return dict(zip(players, targets))

    while True:
        random.shuffle(targets)
        if all(p != t for p, t in zip(players, targets)):
            return dict(zip(players, targets))


# --- 특정 방 입장 (저장된 상태가 있으면 자동 복구) ---
def enter_room(room_code: str):
    code = sanitize_room_code(room_code)
    st.session_state.room_code = code
    st.query_params["room"] = code

    saved = load_state(code)
    if saved:
        st.session_state.step = saved.get("step", 1)
        st.session_state.num_players = saved.get("num_players", 5)
        st.session_state.players = saved.get("players", DEFAULT_PLAYERS.copy())
        st.session_state.total_games = saved.get("total_games", 3)
        st.session_state.current_game = saved.get("current_game", 1)
        st.session_state.current_mapping = saved.get("current_mapping", {})
        st.session_state.checked_players = set(saved.get("checked_players", []))
        st.session_state.all_results = saved.get("all_results", [])
    else:
        st.session_state.step = 1
        st.session_state.num_players = 5
        st.session_state.players = DEFAULT_PLAYERS.copy()
        st.session_state.total_games = 3
        st.session_state.current_game = 1
        st.session_state.current_mapping = {}
        st.session_state.checked_players = set()
        st.session_state.all_results = []
        save_state()

    st.session_state.viewing_player = None
    st.session_state.reset_confirm = False


# --- 세션 상태 초기화 ---
def init_session():
    if "initialized" in st.session_state:
        return

    url_room = st.query_params.get("room", "")
    if isinstance(url_room, list):
        url_room = url_room[0] if url_room else ""
    url_room = sanitize_room_code(url_room)

    if url_room:
        enter_room(url_room)
    else:
        st.session_state.room_code = ""
        st.session_state.step = 0
        st.session_state.num_players = 5
        st.session_state.players = DEFAULT_PLAYERS.copy()
        st.session_state.total_games = 3
        st.session_state.current_game = 1
        st.session_state.current_mapping = {}
        st.session_state.checked_players = set()
        st.session_state.all_results = []
        st.session_state.viewing_player = None
        st.session_state.reset_confirm = False

    st.session_state.initialized = True


def start_new_round(game_num: int):
    prev_mapping = None
    if game_num > 1 and st.session_state.all_results:
        prev_mapping = st.session_state.all_results[-1]["mapping"]

    st.session_state.current_game = game_num
    st.session_state.current_mapping = generate_manito(
        st.session_state.players, prev_mapping=prev_mapping
    )
    st.session_state.checked_players = set()
    st.session_state.viewing_player = None
    st.session_state.reset_confirm = False
    st.session_state.step = 4
    save_state()


def reset_current_room():
    code = st.session_state.get("room_code", "")
    clear_saved_state(code)
    enter_room(code)


def leave_room():
    st.query_params.clear()
    for key in list(st.session_state.keys()):
        del st.session_state[key]
    init_session()


init_session()

if st.session_state.step > 0 and st.session_state.room_code:
    st.markdown(
        f"""
        <div class="room-bar">
            <span class="room-pill">🔑 방 코드: {st.session_state.room_code}</span>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ==========================================
# STEP 0: 방 코드 입력 / 생성
# ==========================================
if st.session_state.step == 0:
    st.markdown(
        """
        <div class="app-header">
            <div class="step-badge">ROOM SELECT</div>
            <h2>🎮 LoL 마니또 게임</h2>
            <p style="color: gray; font-size: 0.92rem;">
                방 코드를 입력해 입장하거나 새 방을 만드세요
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    room_input = st.text_input(
        "방 코드 (영문/숫자/한글)",
        placeholder="예: 1234 또는 롤내전",
        max_chars=16,
    )

    st.write("")
    with st.container(key="room_actions"):
        col1, col2 = st.columns(2)
        with col1:
            if st.button("🎲 랜덤 방 만들기"):
                new_code = generate_room_code()
                enter_room(new_code)
                st.rerun()
        with col2:
            if st.button("🚪 방 입장 / 이어하기", type="primary"):
                cleaned = sanitize_room_code(room_input)
                if not cleaned:
                    st.error("방 코드를 입력해주세요. (특수문자 제외)")
                else:
                    enter_room(cleaned)
                    st.rerun()

    st.caption("💡 방에 입장하면 URL에 방 코드가 자동 저장되어 화면이 꺼져도 이어집니다.")


# ==========================================
# STEP 1: 참가 인원 수 선택 (1~10명)
# ==========================================
elif st.session_state.step == 1:
    st.markdown(
        """
        <div class="app-header">
            <div class="step-badge">STEP 1 / 3</div>
            <h2>🎮 LoL 마니또 게임</h2>
            <p style="color: gray; font-size: 0.92rem;">참가 인원 수를 선택하세요</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    num = st.selectbox(
        "참가 인원 (1명 ~ 10명)",
        options=list(range(1, 11)),
        index=st.session_state.num_players - 1,
        format_func=lambda x: f"{x}명",
    )

    if num == 1:
        st.warning("1명은 자기 자신을 제외한 마니또를 뽑을 수 없습니다. 2명 이상을 권장합니다.")

    st.write("")
    if st.button("다음 ➡️", type="primary"):
        if num < 2:
            st.error("마니또 게임을 진행하려면 최소 2명 이상이어야 합니다.")
        else:
            st.session_state.num_players = num
            if num == 5:
                st.session_state.players = DEFAULT_PLAYERS.copy()
            else:
                base = DEFAULT_PLAYERS[:num]
                while len(base) < num:
                    base.append(f"소환사 {len(base) + 1}")
                st.session_state.players = base
            st.session_state.step = 2
            save_state()
            st.rerun()


# ==========================================
# STEP 2: 참가자 이름 설정
# ==========================================
elif st.session_state.step == 2:
    st.markdown(
        f"""
        <div class="app-header">
            <div class="step-badge">STEP 2 / 3</div>
            <h2>👥 소환사 이름 설정</h2>
            <p style="color: gray; font-size: 0.92rem;">총 {st.session_state.num_players}명의 닉네임을 확인하세요</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    input_names = []
    for i in range(st.session_state.num_players):
        default_val = (
            st.session_state.players[i]
            if i < len(st.session_state.players)
            else f"소환사 {i + 1}"
        )
        name = st.text_input(
            f"참가자 {i + 1}",
            value=default_val,
            key=f"player_input_{i}",
        )
        input_names.append(name.strip())

    st.write("")
    with st.container(key="nav_actions"):
        col1, col2 = st.columns(2)
        with col1:
            if st.button("⬅️ 이전"):
                st.session_state.step = 1
                save_state()
                st.rerun()
        with col2:
            if st.button("다음 ➡️", type="primary"):
                if any(n == "" for n in input_names):
                    st.error("빈 이름이 있습니다. 모든 참가자 이름을 입력해주세요.")
                elif len(set(input_names)) != len(input_names):
                    st.error("중복된 이름이 있습니다. 서로 다른 이름을 입력해주세요.")
                else:
                    st.session_state.players = input_names
                    st.session_state.step = 3
                    save_state()
                    st.rerun()


# ==========================================
# STEP 3: 경기 수 설정 (1~10경기)
# ==========================================
elif st.session_state.step == 3:
    st.markdown(
        """
        <div class="app-header">
            <div class="step-badge">STEP 3 / 3</div>
            <h2>🏆 총 경기 수 설정</h2>
            <p style="color: gray; font-size: 0.92rem;">진행할 경기 수를 선택하세요</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    games = st.selectbox(
        "진행할 경기 수 (1경기 ~ 10경기)",
        options=list(range(1, 11)),
        index=st.session_state.total_games - 1,
        format_func=lambda x: f"{x}경기",
    )

    st.info(
        f"**참가자 ({len(st.session_state.players)}명):** "
        + ", ".join(st.session_state.players)
    )

    st.write("")
    with st.container(key="nav_actions"):
        col1, col2 = st.columns(2)
        with col1:
            if st.button("⬅️ 이전"):
                st.session_state.step = 2
                save_state()
                st.rerun()
        with col2:
            if st.button("게임 시작 🚀", type="primary"):
                st.session_state.total_games = games
                st.session_state.all_results = []
                start_new_round(1)
                st.rerun()


# ==========================================
# STEP 4: 각 경기 마니또 확인 화면
# ==========================================
elif st.session_state.step == 4:
    game_no = st.session_state.current_game
    total_games = st.session_state.total_games
    checked_count = len(st.session_state.checked_players)
    total_players = len(st.session_state.players)

    st.markdown(
        f"""
        <div class="app-header">
            <div class="step-badge">{game_no}경기 / 총 {total_games}경기</div>
            <h2>🃏 마니또 확인</h2>
            <p style="color: gray; font-size: 0.9rem;">
                본인 이름을 눌러 마니또를 확인하세요 ({checked_count}/{total_players}명 완료)
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.progress(checked_count / total_players)

    if st.session_state.viewing_player is not None:
        me = st.session_state.viewing_player
        target = st.session_state.current_mapping[me]

        st.markdown(
            f"""
            <div class="manito-card">
                <div class="manito-card-owner">[{me}] 님의 {game_no}경기</div>
                <div class="manito-card-label">당신의 마니또는...</div>
                <div class="manito-card-target">🎯 {target}</div>
                <div class="manito-card-hint">기억했다면 아래 확인 버튼을 눌러 카드를 덮어주세요</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        if st.button("확인 (카드 덮기)", type="primary"):
            st.session_state.checked_players.add(me)
            st.session_state.viewing_player = None
            st.session_state.reset_confirm = False
            save_state()
            st.rerun()

    else:
        for player in st.session_state.players:
            already_checked = player in st.session_state.checked_players
            if already_checked:
                st.button(
                    f"✅ {player} (확인 완료)",
                    key=f"pick_{player}",
                    disabled=True,
                )
            else:
                if st.button(f"🃏 {player}", key=f"pick_{player}"):
                    st.session_state.viewing_player = player
                    st.session_state.reset_confirm = False
                    st.rerun()

        st.divider()

        all_checked = checked_count == total_players

        with st.container(key="bottom_actions"):
            col_left, col_right = st.columns(2)

            with col_left:
                reset_label = (
                    "⚠️ 한번 더 클릭!"
                    if st.session_state.reset_confirm
                    else "🔄 리셋"
                )
                if st.button(reset_label, key="btn_reset"):
                    if st.session_state.reset_confirm:
                        start_new_round(game_no)
                        st.rerun()
                    else:
                        st.session_state.reset_confirm = True
                        st.rerun()

            with col_right:
                if st.button(
                    "✅ 마니또 확인 완료",
                    key="btn_complete",
                    disabled=not all_checked,
                ):
                    st.session_state.reset_confirm = False
                    st.session_state.step = 5
                    save_state()
                    st.rerun()

        if st.session_state.reset_confirm:
            st.caption("⚠️ 리셋을 한 번 더 누르면 이번 경기 마니또가 초기화 및 재추첨됩니다.")


# ==========================================
# STEP 5: 경기 진행 중 화면
# ==========================================
elif st.session_state.step == 5:
    game_no = st.session_state.current_game
    total_games = st.session_state.total_games

    st.markdown(
        f"""
        <div class="app-header">
            <div class="step-badge">{game_no}경기 / 총 {total_games}경기</div>
        </div>
        <div class="ingame-box">
            <div class="ingame-title">⚔️ {game_no}경기 진행 중</div>
            <div class="ingame-sub">
                경기가 끝난 후 아래 종료 버튼을 눌러<br>마니또 결과를 확인하세요.<br><br>
                <span style="color:#94a3b8; font-size:0.82rem;">💾 방 코드 [{st.session_state.room_code}]에 자동 저장 중</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if st.button("🏁 종료", type="primary"):
        st.session_state.all_results.append(
            {
                "game": game_no,
                "mapping": st.session_state.current_mapping.copy(),
            }
        )
        st.session_state.step = 6
        save_state()
        st.rerun()


# ==========================================
# STEP 6: 해당 경기 결과 표
# ==========================================
elif st.session_state.step == 6:
    game_no = st.session_state.current_game
    total_games = st.session_state.total_games
    mapping = st.session_state.current_mapping

    st.markdown(
        f"""
        <div class="app-header">
            <div class="step-badge">{game_no}경기 / 총 {total_games}경기</div>
            <h2>📋 {game_no}경기 마니또 결과</h2>
        </div>
        """,
        unsafe_allow_html=True,
    )

    df = pd.DataFrame(
        [{"참가자": k, "마니또 상대": v} for k, v in mapping.items()]
    )
    st.dataframe(df, use_container_width=True, hide_index=True)

    st.write("")
    if game_no < total_games:
        if st.button(f"➡️ 다음 경기 ({game_no + 1}경기 시작)", type="primary"):
            start_new_round(game_no + 1)
            st.rerun()
    else:
        if st.button("🎉 최종 결과 보기", type="primary"):
            st.session_state.step = 7
            save_state()
            st.rerun()


# ==========================================
# STEP 7: 모든 경기 종료 및 전체 결과표
# ==========================================
elif st.session_state.step == 7:
    st.balloons()
    st.markdown(
        """
        <div class="app-header">
            <div class="step-badge">ALL CLEAR</div>
            <h2>🎉 마니또 게임 종료!</h2>
            <p style="color: gray; font-size: 0.92rem;">모든 경기의 마니또 결과표입니다</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    summary_rows = []
    for player in st.session_state.players:
        row = {"참가자": player}
        for res in st.session_state.all_results:
            row[f"{res['game']}경기"] = res["mapping"].get(player, "-")
        summary_rows.append(row)

    st.subheader("📊 전체 경기 요약표")
    st.dataframe(pd.DataFrame(summary_rows), use_container_width=True, hide_index=True)

    st.subheader("📑 경기별 상세 결과")
    for res in st.session_state.all_results:
        g_no = res["game"]
        with st.expander(f"{g_no}경기 결과 보기", expanded=True):
            detail_df = pd.DataFrame(
                [
                    {"경기": f"{g_no}경기", "참가자": k, "마니또 상대": v}
                    for k, v in res["mapping"].items()
                ]
            )
            st.dataframe(detail_df, use_container_width=True, hide_index=True)

    st.write("")
    if st.button("🔄 이 방에서 새 게임 시작하기", type="primary"):
        reset_current_room()
        st.rerun()


# --- 방 관리 / 초기화 비상 메뉴 ---
if st.session_state.step > 0:
    st.write("")
    with st.expander("⚙️ 방 설정 / 초기화"):
        st.caption(f"현재 방 코드: {st.session_state.room_code}")
        with st.container(key="room_actions"):
            c1, c2 = st.columns(2)
            with c1:
                if st.button("🚪 방 나가기"):
                    leave_room()
                    st.rerun()
            with c2:
                if st.button("🗑️ 이 방 초기화"):
                    reset_current_room()
                    st.rerun()
