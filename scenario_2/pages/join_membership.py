import streamlit as st
from supabase import create_client, Client

st.set_page_config(page_title="회원가입", page_icon="📝")

st.title("📝 회원가입")
st.write("AI 담임 업무 자동화 시스템에 오신 것을 환영합니다.")


# 1. Supabase 연결 초기화 (secrets.toml에서 정보 가져오기)
@st.cache_resource
def init_supabase() -> Client:
    url = st.secrets["SUPABASE_URL"]
    key = st.secrets["SUPABASE_KEY"]
    return create_client(url, key)


try:
    supabase = init_supabase()
except Exception as e:
    st.error("⚠️ Supabase 연결 설정이 필요합니다. (.streamlit/secrets.toml 파일을 확인해주세요)")
    st.stop()

# 2. 화면에 회원가입 입력 폼(Form) 만들기
with st.form("signup_form"):
    st.subheader("선생님 정보 입력")
    email = st.text_input("📧 이메일 (아이디로 사용됩니다)")
    name = st.text_input("👤 성명")
    # 비밀번호는 type="password"를 주어 점(***)으로 가려지게 합니다.
    password = st.text_input("🔑 비밀번호 (6자리 이상)", type="password")
    password_confirm = st.text_input("🔑 비밀번호 확인", type="password")

    # 폼 제출 버튼
    submit_button = st.form_submit_button("가입하기")

# 3. '가입하기' 버튼이 눌렸을 때의 동작
if submit_button:
    # 빈칸 검사 및 비밀번호 확인
    if not email or not name or not password:
        st.warning("모든 정보를 입력해주세요.")
    elif password != password_confirm:
        st.error("비밀번호가 일치하지 않습니다. 다시 확인해주세요.")
    elif len(password) < 6:
        st.error("비밀번호는 6자리 이상이어야 안전합니다.")
    else:
        with st.spinner("회원가입을 진행하고 있습니다..."):
            try:
                # [핵심] Supabase Authentication(인증)에 이메일과 비밀번호로 계정 생성
                auth_response = supabase.auth.sign_up({
                    "email": email,
                    "password": password
                })

                # 인증 계정이 성공적으로 만들어졌다면?
                if auth_response.user:
                    # 방금 SQL로 만든 user_profiles 테이블에 성명 저장
                    profile_data = {
                        "id": auth_response.user.id,  # 인증 시스템의 회원 고유번호와 연결
                        "email": email,
                        "name": name
                    }
                    supabase.table("user_profiles").insert(profile_data).execute()

                    st.success(f"🎉 환영합니다, {name} 선생님! 성공적으로 가입되었습니다.")
                    st.info("이제 사이드바 메뉴에서 'login' 페이지로 이동하여 로그인해 보세요.")

            except Exception as e:
                # 에러 메시지에 'already registered'가 포함되어 있다면
                if "already registered" in str(e):
                    st.error("이미 가입된 이메일 주소입니다.")
                else:
                    st.error(f"회원가입 중 오류가 발생했습니다: {e}")