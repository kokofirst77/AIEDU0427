import streamlit as st

st.title("💬 상담 및 민원 대응")
complaint = st.text_area("학부모 민원 내용 입력")

if st.button("AI 요약 및 답변 제안"):
    # AI API를 활용한 감정 분리 및 답변 생성 로직 [cite: 15]
    st.write("AI가 민원 요지와 답변 초안을 작성 중입니다...")

st.markdown("---")
# 다시 홈으로 돌아가는 링크
st.page_link("pages/home.py", label="🏠 홈으로 돌아가기")