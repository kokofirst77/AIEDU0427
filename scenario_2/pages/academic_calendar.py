import streamlit as st
from streamlit_calendar import calendar
from supabase import create_client, Client

st.set_page_config(page_title="학사일정", page_icon="📅", layout="wide")


# 1. Supabase 연결
@st.cache_resource
def init_supabase() -> Client:
    url = st.secrets["SUPABASE_URL"]
    key = st.secrets["SUPABASE_KEY"]
    return create_client(url, key)


supabase = init_supabase()

st.title("📅 학사일정 캘린더")
st.write("우리 반의 주요 학사일정과 행사를 관리하세요.")


# 2. 데이터베이스에서 일정 가져오기 (ID 포함)
def fetch_events():
    res = supabase.table("school_events").select("*").execute()
    events = []
    # 삭제 기능을 위한 원본 데이터 리스트도 준비합니다.
    raw_data = res.data if res.data else []

    for item in raw_data:
        events.append({
            "id": item["id"],  # 삭제 시 식별을 위해 필요
            "title": item["title"],
            "start": item["start_date"],
            "end": item["end_date"] if item["end_date"] else item["start_date"],
            "color": item["color"]
        })
    return events, raw_data


all_events, raw_events = fetch_events()

# 3. 사이드바 구성
with st.sidebar:
    # --- 일정 등록 섹션 ---
    st.header("➕ 새 일정 등록")
    with st.form("event_form"):
        new_title = st.text_input("행사명", placeholder="예: 현장체험학습")
        new_start = st.date_input("시작 날짜")
        new_end = st.date_input("종료 날짜")
        new_color = st.color_picker("달력 표시 색상", "#3788d8")

        if st.form_submit_button("일정 저장하기"):
            if new_title:
                supabase.table("school_events").insert({
                    "title": new_title,
                    "start_date": str(new_start),
                    "end_date": str(new_end),
                    "color": new_color
                }).execute()
                st.success("일정이 등록되었습니다!")
                st.rerun()
            else:
                st.warning("행사명을 입력해주세요.")

    st.markdown("---")

    # --- 일정 삭제 섹션 ---
    st.header("🗑️ 일정 삭제")
    if raw_events:
        # 삭제할 일정을 선택하기 위해 제목 리스트 생성
        event_titles = [f"{e['start_date']} | {e['title']}" for e in raw_events]
        selected_event_str = st.selectbox("삭제할 일정을 선택하세요", event_titles)

        # 선택된 문자열을 통해 해당 일정의 ID 찾기
        selected_idx = event_titles.index(selected_event_str)
        target_id = raw_events[selected_idx]["id"]

        if st.button("🚨 선택한 일정 삭제", use_container_width=True):
            try:
                supabase.table("school_events").delete().eq("id", target_id).execute()
                st.success("일정이 삭제되었습니다.")
                st.rerun()
            except Exception as e:
                st.error(f"삭제 중 오류가 발생했습니다: {e}")
    else:
        st.info("등록된 일정이 없습니다.")

# 4. 메인 화면 - 캘린더 표시
calendar_options = {
    "headerToolbar": {
        "left": "prev,next today",
        "center": "title",
        "right": "dayGridMonth,timeGridWeek,dayGridDay",
    },
    "initialView": "dayGridMonth",
    "selectable": True,
}

# 캘린더 컴포넌트 실행
calendar(events=all_events, options=calendar_options)

st.info("💡 왼쪽 사이드바에서 일정을 등록하거나 삭제할 수 있습니다.")