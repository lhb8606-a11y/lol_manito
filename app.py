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
    .st-key-nav_actions [data-testid="stHorizontalBlock"],
    .st-key-room_actions [data-testid="stHorizontalBlock"] {
        display: flex !important;
        flex-direction: row !important;
        flex-wrap: nowrap !important;
        gap: 8px !important;
        width: 100% !important;
        box-sizing: border-box
