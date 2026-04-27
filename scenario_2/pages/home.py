import streamlit as st

st.set_page_config(page_title="메인 홈", page_icon="🏠")

st.title("🏠 메인 홈 (Home)")
st.write("아래의 버튼을 클릭하여 원하는 메뉴로 이동하세요.")

st.markdown("---")

# st.page_link를 사용하여 본문 내비게이션 생성
col1, col2, col3 = st.columns(3)

with col1:
    st.page_link("pages/academic_calendar.py", label="학사일정", icon="1️⃣")

with col2:
    st.page_link("pages/attendance.py", label="출결", icon="2️⃣")

with col3:
    st.page_link("pages/counseling.py", label="상담", icon="3️⃣")

st.markdown("---")
st.info("💡 사이드바 메뉴 대신 본문의 버튼을 통해 페이지 간 이동이 가능합니다.")