import streamlit as st
import pandas as pd
from supabase import create_client, Client
from datetime import datetime, time

st.set_page_config(page_title="출결 관리", page_icon="📊", layout="wide")


# 1. Supabase 연결
@st.cache_resource
def init_supabase() -> Client:
    url = st.secrets["SUPABASE_URL"]
    key = st.secrets["SUPABASE_KEY"]
    return create_client(url, key)


supabase = init_supabase()

st.title("📊 출결 관리 시스템")


# 시간에 따른 지각 상태 판별 함수
def check_tardy_status(arrival_time_str):
    t = datetime.strptime(str(arrival_time_str), "%H:%M:%S").time()

    if t < time(9, 0):
        return "✅ 정상 등교"
    elif t <= time(9, 45):
        return "🚨 1교시 지각"
    elif t <= time(10, 40):
        return "🚨 2교시 지각"
    elif t <= time(11, 35):
        return "🚨 3교시 지각"
    elif t <= time(12, 30):
        return "🚨 4교시 지각"
    else:
        return "🚨 오후 지각 (5교시 이후)"


def highlight_tardy(val):
    if "지각" in str(val):
        return 'color: #D32F2F; font-weight: bold; background-color: #FFEBEE'
    elif "정상" in str(val):
        return 'color: #388E3C; font-weight: bold;'
    return ''


tab1, tab2 = st.tabs(["⏰ 실시간 등교/지각 기록", "📈 NEIS 출결 파일 분석"])

# --- 탭 1: 실시간 등교 기록 ---
with tab1:
    st.subheader("오늘의 등교 및 지각 현황")

    # 1) 입력 폼
    with st.form("attendance_form"):
        col1, col2, col3 = st.columns(3)
        with col1:
            # max_chars=4 로 최대 4글자까지만 입력되도록 제한
            student_id = st.text_input("학번 4자리 (예: 1101)", max_chars=4)
        with col2:
            student_name = st.text_input("이름")
        with col3:
            arrival_time = st.time_input("등교 시간")

        submitted = st.form_submit_button("등교 기록 저장")

        if submitted:
            # 빈칸 검사
            if not student_id or not student_name:
                st.warning("학번과 이름을 모두 입력해주세요.")
            # 학번이 정확히 4자리인지, 숫자로만 이루어져 있는지 검사
            elif len(student_id) != 4 or not student_id.isdigit():
                st.error("⚠️ 학번은 정확히 숫자 4자리로 입력해야 합니다. (예: 1101)")
            else:
                try:
                    supabase.table("daily_attendance").insert({
                        "student_id": student_id,
                        "student_name": student_name,
                        "arrival_time": arrival_time.strftime("%H:%M:%S")
                    }).execute()
                    st.success(f"[{student_id}] {student_name} 학생 기록 완료!")
                    st.rerun()
                except Exception as e:
                    st.error(f"기록 중 오류가 발생했습니다: {e}")

    st.markdown("---")

    # 2) 데이터 불러와서 표 만들기
    today_str = datetime.now().strftime("%Y-%m-%d")

    try:
        response = supabase.table("daily_attendance").select("*").eq("record_date", today_str).execute()
        records = response.data

        if records:
            df = pd.DataFrame(records)
            df['status'] = df['arrival_time'].apply(check_tardy_status)

            df = df[['student_id', 'student_name', 'arrival_time', 'status']]
            df.columns = ['학번', '이름', '등교 시간', '출결 상태']
            df = df.sort_values(by='학번').reset_index(drop=True)

            styled_df = df.style.map(highlight_tardy, subset=['출결 상태'])

            st.write(f"**오늘 등교 확인된 학생: 총 {len(df)}명**")
            st.dataframe(styled_df, use_container_width=True)
        else:
            st.info("아직 등록된 오늘의 등교 기록이 없습니다.")

    except Exception as e:
        st.error(f"데이터를 불러오는 중 오류가 발생했습니다: {e}")

# --- 탭 2: 기존 시나리오 기능 유지 ---
with tab2:
    st.subheader("NEIS 출결 파일 분석")
    st.write("교육행정정보시스템(NEIS)에서 다운받은 엑셀 파일을 업로드하세요.")

    uploaded_file = st.file_uploader("출결 엑셀 파일 업로드", type=['xlsx', 'xls'])

    if uploaded_file is not None:
        try:
            df_neis = pd.read_excel(uploaded_file)
            if '지각' in df_neis.columns and '결석' in df_neis.columns:
                df_neis['총_결손'] = df_neis['지각'].fillna(0) + df_neis['결석'].fillna(0)
                target_students = df_neis[df_neis['총_결손'] >= 3][['이름', '지각', '결석', '총_결손']]

                if not target_students.empty:
                    st.error("⚠️ 지각/결석 3회 이상 학생 목록")
                    st.dataframe(target_students)
                else:
                    st.success("✅ 지각/결석 3회 이상인 학생이 없습니다.")
            else:
                st.warning("파일에 '지각' 또는 '결석' 열이 포함되어 있는지 확인해주세요.")
        except Exception as e:
            st.error(f"파일을 읽는 중 오류가 발생했습니다: {e}")

st.markdown("---")
# 다시 홈으로 돌아가는 링크
st.page_link("pages/home.py", label="🏠 홈으로 돌아가기")