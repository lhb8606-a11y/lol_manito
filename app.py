import json
import os
import random
import re
import string
import pandas as pd
import streamlit as st

# --- 페이지 기본 설정 ---
st.set_page_config(
    page_title="LoL 멀티 마니또",
    page_icon="🎮",
    layout="centered",
    initial_sidebar_state="collapsed",
)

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

.stButton { width: 100% !important; }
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
}

.st-key-two_col [data-testid="stHorizontalBlock"] {
    display: flex !important;
    flex-direction: row !important;
    flex-wrap: nowrap !important;
    gap: 8px !important;
    width: 100% !important;
}
.st-key-two_col [data-testid="stColumn"],
.st-key-two_col [data-testid="column"] {
    flex: 1 1 0% !important;
    width: 0 !important;
    min-width: 0 !important;
    max-width: 50% !important;
}

/* 카드 뒤집기 애니메이션 */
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
    margin: 14px 0 20px 0;
    box-shadow: 0 10px 25px rgba(0, 0, 0, 0.35);
    width: 100%;
    box-sizing: border-box;
}
.manito-card-owner { color: #94a3b8; font-size: 0.98rem; margin-bottom: 8px; }
.manito-card-label { color: #e2e8f0; font-size: 1.05rem; margin-bottom: 12px; }
.manito-card-target {
    color: #facc15;
    font-size: 2.1rem;
    font-weight: 900;
    letter-spacing: 1px;
    padding: 8px 0;
    word-break: break-all;
}
.manito-card-hint { color: #64748b; font-size: 0.82rem; margin-top: 10px; }

.player-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
    background-color: #1e293b;
    border: 1px solid #334155;
    border-radius: 12px;
    padding: 12px 14px;
    margin-bottom: 8px;
    color: #f8fafc;
    font-weight: 600;
    font-size: 0.95rem;
}
.badge-ready {
    background-color: #166534;
    color: #bbf7d0;
    padding: 4px 10px;
    border-radius: 999px;
    font-size: 0.8rem;
    font-weight: 700;
}
.badge-wait {
    background-color: #334155;
    color: #cbd5e1;
    padding: 4px 10px;
    border-radius: 999px;
    font-size: 0.8rem;
    font-weight: 700;
}
.app-header { text-align: center; margin-bottom: 0.8rem; }
.app-header h2 { margin-bottom: 4px; font-weight: 800; font-size: 1.45rem; }
.step-badge {
    display: inline-block;
    background-color: #1e293b;
    color: #facc15;
    padding: 4px 12px;
    border-radius: 999px;
    font-size: 0.82rem;
    font-weight: 700;
    margin-bottom: 6px;
}
.room-bar {
    display: flex;
    justify-content: center;
    gap: 8px;
    flex-wrap: wrap;
    margin-bottom: 0.6rem;
}
.room-pill {
    background-color: #0f172a;
    color: #93c5fd;
    border: 1px solid #1d4ed8;
    padding: 3px 12px;
    border-radius: 999px;
    font-size: 0.8rem;
    font-weight: 700;
}
.user-pill {
    background-color: #1e293b;
    color: #fde047;
    border: 1px solid #a16207;
    padding: 3px 12px;
    border-radius: 999px;
    font-size: 0.8rem;
    font-weight: 700;
}
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


# --- 유틸리티 & 파일 저장/불러오기 (동시 접속 충돌 방지용 원자적 쓰기) ---
def sanitize_room_code(code: str) -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9가-힣_-]", "", code.strip())
    return cleaned.upper()[:16]


def generate_room_code() -> str:
    return "".join(random.choices(string.ascii_uppercase + string.digits, k=4))


def get_room_path(room_code: str) -> str:
    return os.path.join(STATE_DIR, f"room_{room_code}.json")


def load_room(room_code: str) -> dict | None:
    path = get_room_path(room_code)
    if not os.path.exists(path):
        return None
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return None


def save_room(room_code: str, data: dict):
    path = get_room_path(room_code)
    tmp_path = f"{path}.{random.randint(1000, 9999)}.tmp"
    try:
        with open(tmp_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        os.replace(tmp_path, path)
    except Exception:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)


# --- 마니또 추첨 (본인 제외 + 맞마니또 방지 + 직전 경기 연속 방지) ---
def generate_manito(
    players: list[str],
    prev_mapping: dict[str, str] | None = None,
) -> dict[str, str]:
    n = len(players)
    if n < 2:
        return {players[0]: players[0]} if players else {}

    targets = players[:]
    avoid_prev = bool(prev_mapping) and n >= 3
    avoid_mutual = n >= 3

    # 1순위: 모든 조건 만족
    for _ in range(10000):
        random.shuffle(targets)
        mapping = dict(zip(players, targets))
        if all(
            p != t
            and (not avoid_mutual or mapping[t] != p)
            and (not avoid_prev or prev_mapping.get(p) != t)
            for p, t in mapping.items()
        ):
            return mapping

    # 2순위 폴백: 맞마니또 방지만 유지
    for _ in range(10000):
        random.shuffle(targets)
        mapping = dict(zip(players, targets))
        if all(
            p != t and (not avoid_mutual or mapping[t] != p)
            for p, t in mapping.items()
        ):
            return mapping

    # 3순위 폴백: 기본 완전순열 (2명일 때)
    while True:
        random.shuffle(targets)
        if all(p != t for p, t in zip(players, targets)):
            return dict(zip(players, targets))


# --- 세션 초기화 (URL 파라미터로 새로고침/화면 꺼짐 시 자동 재접속) ---
def init_session():
    if "room_code" not in st.session_state:
        url_room = st.query_params.get("room", "")
        url_nick = st.query_params.get("nick", "")
        if isinstance(url_room, list):
            url_room = url_room[0] if url_room else ""
        if isinstance(url_nick, list):
            url_nick = url_nick[0] if url_nick else ""

        url_room = sanitize_room_code(url_room)
        url_nick = url_nick.strip()

        if url_room and url_nick and load_room(url_room):
            st.session_state.room_code = url_room
            st.session_state.nickname = url_nick
        else:
            st.session_state.room_code = ""
            st.session_state.nickname = ""

    if "hide_card" not in st.session_state:
        st.session_state.hide_card = False


def leave_room():
    st.query_params.clear()
    st.session_state.room_code = ""
    st.session_state.nickname = ""
    st.session_state.hide_card = False


init_session()


# ==========================================================
# 1. 방 입장 / 생성 화면 (아직 방에 들어가지 않은 상태)
# ==========================================================
if not st.session_state.room_code or not st.session_state.nickname:
    st.markdown(
        """
        <div class="app-header">
            <div class="step-badge">MULTIPLAYER</div>
            <h2>🎮 LoL 마니또 게임</h2>
            <p style="color: gray; font-size: 0.9rem;">
                방장은 방을 만들고, 참가자는 방 코드로 입장하세요
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    tab_join, tab_create = st.tabs(["🚪 방 입장하기 (참가자)", "👑 방 만들기 (방장)"])

    # --- 참가자 입장 탭 ---
    with tab_join:
        join_code = st.text_input(
            "방 코드 입력",
            placeholder="방장에게 받은 방 코드 (예: A1B2)",
            key="join_code_input",
        )
        join_nick = st.text_input(
            "내 닉네임 (재접속 시 기존 닉네임 입력)",
            placeholder="예: 멘탈지존, 송블루...",
            key="join_nick_input",
        )

        st.write("")
        if st.button("🚪 방 입장 / 재접속", type="primary", key="btn_join"):
            code = sanitize_room_code(join_code)
            nick = join_nick.strip()

            if not code or not nick:
                st.error("방 코드와 닉네임을 모두 입력해주세요.")
            else:
                room = load_room(code)
                if not room:
                    st.error("존재하지 않는 방 코드입니다. 방 코드를 다시 확인해주세요.")
                else:
                    # 이미 등록된 닉네임이면 재접속 허용 (게임 중 튕겨도 복구!)
                    if nick in room["players"]:
                        st.session_state.room_code = code
                        st.session_state.nickname = nick
                        st.query_params["room"] = code
                        st.query_params["nick"] = nick
                        st.rerun()
                    else:
                        # 신규 입장
                        if room["phase"] != "lobby":
                            st.error("이미 게임이 진행 중입니다. 기존에 사용하던 닉네임을 정확히 입력해주세요.")
                        elif len(room["players"]) >= room["num_players"]:
                            st.error(f"방 정원({room['num_players']}명)이 가득 찼습니다.")
                        else:
                            room["players"].append(nick)
                            save_room(code, room)
                            st.session_state.room_code = code
                            st.session_state.nickname = nick
                            st.query_params["room"] = code
                            st.query_params["nick"] = nick
                            st.rerun()

    # --- 방장 생성 탭 ---
    with tab_create:
        host_nick = st.text_input(
            "방장 닉네임",
            placeholder="예: 멘탈지존",
            key="host_nick_input",
        )
        custom_code = st.text_input(
            "방 코드 (비워두면 4자리 랜덤 생성)",
            placeholder="예: 1234 또는 비워두기",
            max_chars=16,
            key="create_code_input",
        )
        num_players = st.selectbox(
            "참가 인원 수",
            options=list(range(1, 11)),
            index=3,  # 기본값 5명
            format_func=lambda x: f"{x}명",
        )
        total_games = st.selectbox(
            "총 경기 수",
            options=list(range(1, 11)),
            index=2,  # 기본값 3경기
            format_func=lambda x: f"{x}경기",
        )

        st.write("")
        if st.button("👑 방 만들기", type="primary", key="btn_create"):
            nick = host_nick.strip()
            code = sanitize_room_code(custom_code) if custom_code.strip() else generate_room_code()

            if not nick:
                st.error("방장 닉네임을 입력해주세요.")
            elif not code:
                st.error("올바른 방 코드를 입력해주세요.")
            else:
                new_room = {
                    "room_code": code,
                    "host_name": nick,
                    "num_players": num_players,
                    "total_games": total_games,
                    "phase": "lobby",  # lobby, playing, round_result, finished
                    "current_game": 1,
                    "players": [nick],
                    "ready_players": [],
                    "current_mapping": {},
                    "all_results": [],
                }
                save_room(code, new_room)
                st.session_state.room_code = code
                st.session_state.nickname = nick
                st.query_params["room"] = code
                st.query_params["nick"] = nick
                st.rerun()


# ==========================================================
# 2. 실시간 방 내부 화면 (2초마다 자동 동기화)
# ==========================================================
else:
    @st.fragment(run_every=2)
    def render_room():
        code = st.session_state.room_code
        me = st.session_state.nickname
        room = load_room(code)

        if not room:
            st.error("방 데이터가 삭제되었거나 존재하지 않습니다.")
            if st.button("처음으로 돌아가기"):
                leave_room()
                st.rerun(scope="app")
            return

        is_host = me == room["host_name"]
        phase = room["phase"]
        game_no = room["current_game"]
        total_games = room["total_games"]
        num_players = room["num_players"]
        players = room["players"]
        ready_players = room["ready_players"]

        # 상단 방 코드 & 내 닉네임 배지
        role_icon = "👑" if is_host else "👤"
        st.markdown(
            f"""
            <div class="room-bar">
                <span class="room-pill">🔑 방 코드: {code}</span>
                <span class="user-pill">{role_icon} {me}</span>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # --------------------------------------------------
        # PHASE 1: 대기실 (모두 입장 후 준비)
        # --------------------------------------------------
        if phase == "lobby":
            st.markdown(
                f"""
                <div class="app-header">
                    <div class="step-badge">대기실 · 총 {total_games}경기</div>
                    <h2>👥 참가자 대기 중</h2>
                    <p style="color: gray; font-size: 0.9rem;">
                        입장 {len(players)}/{num_players}명 · 준비 {len(ready_players)}/{num_players}명
                    </p>
                </div>
                """,
                unsafe_allow_html=True,
            )

            # 참가자 목록 및 준비 상태 표시
            for p in players:
                is_r = p in ready_players
                host_tag = " 👑" if p == room["host_name"] else ""
                badge = (
                    '<span class="badge-ready">✅ 준비 완료</span>'
                    if is_r
                    else '<span class="badge-wait">⏳ 대기 중</span>'
                )
                st.markdown(
                    f'<div class="player-row"><span>{p}{host_tag}</span>{badge}</div>',
                    unsafe_allow_html=True,
                )

            # 빈 자리 표시
            for _ in range(max(0, num_players - len(players))):
                st.markdown(
                    '<div class="player-row" style="opacity:0.45;"><span>(입장 대기 중...)</span><span class="badge-wait">빈 자리</span></div>',
                    unsafe_allow_html=True,
                )

            st.write("")

            # 본인 준비 / 준비 취소 버튼
            i_am_ready = me in ready_players
            if i_am_ready:
                if st.button("🔄 준비 취소", key="btn_unready_lobby"):
                    latest = load_room(code)
                    if me in latest["ready_players"]:
                        latest["ready_players"].remove(me)
                        save_room(code, latest)
                    st.rerun()
            else:
                if st.button("✅ 준비 완료", type="primary", key="btn_ready_lobby"):
                    latest = load_room(code)
                    if me not in latest["ready_players"]:
                        latest["ready_players"].append(me)
                        save_room(code, latest)
                    st.rerun()

            # 방장 전용: 전원 준비 시 게임 시작 버튼 활성화
            if is_host:
                all_ready = (
                    len(players) == num_players and len(ready_players) == num_players
                )
                st.write("")
                if st.button(
                    "🚀 1경기 마니또 선정 & 게임 시작",
                    type="primary",
                    disabled=not all_ready,
                    key="btn_start_game1",
                ):
                    latest = load_room(code)
                    latest["current_game"] = 1
                    latest["current_mapping"] = generate_manito(latest["players"])
                    latest["ready_players"] = []
                    latest["phase"] = "playing"
                    save_room(code, latest)
                    st.rerun()

                if not all_ready:
                    st.caption(f"💡 {num_players}명 모두 입장 후 '준비 완료'를 누르면 시작 버튼이 활성화됩니다.")

        # --------------------------------------------------
        # PHASE 2: 경기 진행 중 (각자 본인 폰에서 마니또 확인)
        # --------------------------------------------------
        elif phase == "playing":
            my_target = room["current_mapping"].get(me, "배정 오류")

            st.markdown(
                f"""
                <div class="app-header">
                    <div class="step-badge">{game_no}경기 / 총 {total_games}경기 진행 중</div>
                    <h2>🃏 내 마니또 확인</h2>
                </div>
                """,
                unsafe_allow_html=True,
            )

            if st.session_state.hide_card:
                st.markdown(
                    f"""
                    <div class="manito-card">
                        <div class="manito-card-owner">[{me}] 님의 {game_no}경기</div>
                        <div class="manito-card-target">🙈 가려짐</div>
                        <div class="manito-card-hint">아래 버튼을 눌러 다시 확인할 수 있습니다</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
                if st.button("👀 마니또 다시 보기", key="btn_show_card"):
                    st.session_state.hide_card = False
                    st.rerun()
            else:
                st.markdown(
                    f"""
                    <div class="manito-card">
                        <div class="manito-card-owner">[{me}] 님의 {game_no}경기</div>
                        <div class="manito-card-label">당신의 마니또는...</div>
                        <div class="manito-card-target">🎯 {my_target}</div>
                        <div class="manito-card-hint">남에게 보이지 않게 주의하세요!</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
                if st.button("🙈 화면 가리기", key="btn_hide_card"):
                    st.session_state.hide_card = True
                    st.rerun()

            st.divider()

            if is_host:
                if st.button(f"🏁 {game_no}경기 종료 (결과 공개)", type="primary", key="btn_end_round"):
                    latest = load_room(code)
                    latest["all_results"].append(
                        {
                            "game": latest["current_game"],
                            "mapping": latest["current_mapping"].copy(),
                        }
                    )
                    latest["ready_players"] = []
                    latest["phase"] = "round_result"
                    save_room(code, latest)
                    st.rerun()
            else:
                st.info("⏳ 경기가 끝나면 방장이 종료 버튼을 눌러 결과를 공개합니다.")

        # --------------------------------------------------
        # PHASE 3: 해당 경기 결과 공개 & 다음 경기 준비
        # --------------------------------------------------
        elif phase == "round_result":
            st.markdown(
                f"""
                <div class="app-header">
                    <div class="step-badge">{game_no}경기 종료 / 총 {total_games}경기</div>
                    <h2>📋 {game_no}경기 마니또 결과</h2>
                </div>
                """,
                unsafe_allow_html=True,
            )

            df = pd.DataFrame(
                [
                    {"참가자": k, "마니또 상대": v}
                    for k, v in room["current_mapping"].items()
                ]
            )
            st.dataframe(df, use_container_width=True, hide_index=True)

            st.divider()

            # 아직 남은 경기가 있을 때 -> 전원 준비 후 다음 경기 시작
            if game_no < total_games:
                st.markdown(
                    f"**다음 경기 ({game_no + 1}경기) 준비 현황 ({len(ready_players)}/{num_players}명)**"
                )
                for p in players:
                    is_r = p in ready_players
                    badge = (
                        '<span class="badge-ready">✅ 준비 완료</span>'
                        if is_r
                        else '<span class="badge-wait">⏳ 대기 중</span>'
                    )
                    st.markdown(
                        f'<div class="player-row"><span>{p}</span>{badge}</div>',
                        unsafe_allow_html=True,
                    )

                st.write("")
                i_am_ready = me in ready_players
                if i_am_ready:
                    if st.button("🔄 준비 취소", key="btn_unready_next"):
                        latest = load_room(code)
                        if me in latest["ready_players"]:
                            latest["ready_players"].remove(me)
                            save_room(code, latest)
                        st.rerun()
                else:
                    if st.button(
                        f"✅ {game_no + 1}경기 준비 완료",
                        type="primary",
                        key="btn_ready_next",
                    ):
                        latest = load_room(code)
                        if me not in latest["ready_players"]:
                            latest["ready_players"].append(me)
                            save_room(code, latest)
                        st.rerun()

                if is_host:
                    all_ready = len(ready_players) == num_players
                    st.write("")
                    if st.button(
                        f"🚀 {game_no + 1}경기 시작 (마니또 선정)",
                        type="primary",
                        disabled=not all_ready,
                        key="btn_start_next",
                    ):
                        latest = load_room(code)
                        prev_map = (
                            latest["all_results"][-1]["mapping"]
                            if latest["all_results"]
                            else None
                        )
                        latest["current_game"] += 1
                        latest["current_mapping"] = generate_manito(
                            latest["players"], prev_mapping=prev_map
                        )
                        latest["ready_players"] = []
                        latest["phase"] = "playing"
                        save_room(code, latest)
                        st.session_state.hide_card = False
                        st.rerun()

            # 마지막 경기였을 때 -> 최종 결과 화면으로 이동
            else:
                if is_host:
                    if st.button("🎉 최종 전체 결과 보기", type="primary", key="btn_to_finish"):
                        latest = load_room(code)
                        latest["phase"] = "finished"
                        save_room(code, latest)
                        st.rerun()
                else:
                    st.info("⏳ 모든 경기가 끝났습니다. 방장이 최종 결과를 띄우면 자동으로 표시됩니다.")

        # --------------------------------------------------
        # PHASE 4: 모든 경기 종료 및 전체 결과표
        # --------------------------------------------------
        elif phase == "finished":
            st.markdown(
                """
                <div class="app-header">
                    <div class="step-badge">ALL CLEAR</div>
                    <h2>🎉 마니또 게임 종료!</h2>
                    <p style="color: gray; font-size: 0.9rem;">모든 경기의 마니또 결과표입니다</p>
                </div>
                """,
                unsafe_allow_html=True,
            )

            summary_rows = []
            for player in players:
                row = {"참가자": player}
                for res in room["all_results"]:
                    row[f"{res['game']}경기"] = res["mapping"].get(player, "-")
                summary_rows.append(row)

            st.subheader("📊 전체 경기 요약표")
            st.dataframe(pd.DataFrame(summary_rows), use_container_width=True, hide_index=True)

            st.subheader("📑 경기별 상세 결과")
            for res in room["all_results"]:
                g_no = res["game"]
                with st.expander(f"{g_no}경기 결과 보기", expanded=True):
                    detail_df = pd.DataFrame(
                        [
                            {"경기": f"{g_no}경기", "참가자": k, "마니또 상대": v}
                            for k, v in res["mapping"].items()
                        ]
                    )
                    st.dataframe(detail_df, use_container_width=True, hide_index=True)

            if is_host:
                st.write("")
                if st.button("🔄 같은 멤버로 새 게임 (대기실로)", type="primary", key="btn_restart_room"):
                    latest = load_room(code)
                    latest["phase"] = "lobby"
                    latest["current_game"] = 1
                    latest["ready_players"] = []
                    latest["current_mapping"] = {}
                    latest["all_results"] = []
                    save_room(code, latest)
                    st.rerun()

        # --- 하단 방 나가기 / 방장 강제 초기화 메뉴 ---
        st.write("")
        with st.expander("⚙️ 방 나가기 / 설정"):
            st.caption(f"방 코드: {code} | 내 닉네임: {me}")
            if st.button("🚪 방 나가기 (다른 방 / 닉네임 변경)", key="btn_leave"):
                leave_room()
                st.rerun(scope="app")

            if is_host:
                st.divider()
                if st.button("🗑️ 방 전체 초기화 (대기실로 리셋)", key="btn_force_reset"):
                    latest = load_room(code)
                    latest["phase"] = "lobby"
                    latest["current_game"] = 1
                    latest["ready_players"] = []
                    latest["current_mapping"] = {}
                    latest["all_results"] = []
                    save_room(code, latest)
                    st.rerun()

    render_room()
