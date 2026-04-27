import streamlit as st

# 1. 로그인 여부를 확인하기 위한 세션 상태 초기화
if "is_logged_in" not in st.session_state:
    st.session_state["is_logged_in"] = False

# 2. 모든 페이지 정의
login_page = st.Page("pages/login.py", title="로그인", icon="🔑", default=True)
join_page = st.Page("pages/join_membership.py", title="회원가입", icon="📝")

home_page = st.Page("pages/home.py", title="Home", icon="🏠", default=True)
page_a = st.Page("pages/academic_calendar.py", title="학사일정""", icon="1️⃣")
page_b = st.Page("pages/attendance.py", title="출결", icon="2️⃣")
page_c = st.Page("pages/counseling.py", title="상담", icon="3️⃣")

# 3. 로그인 상태에 따라 네비게이션(사이드바) 다르게 구성하기
if st.session_state["is_logged_in"]:
    # 로그인 한 사용자에게만 보이는 메뉴
    pg = st.navigation([home_page, page_a, page_b, page_c])
else:
    # 로그인하지 않은 사용자에게 보이는 메뉴 (로그인 화면이 첫 화면)
    pg = st.navigation([login_page, join_page])

# 4. 전체 앱 설정 및 실행
st.set_page_config(page_title="AI 담임 업무 자동화", page_icon="🏫")
pg.run()