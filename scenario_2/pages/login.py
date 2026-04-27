import streamlit as st
from supabase import create_client, Client

# 페이지 설정
st.set_page_config(page_title="로그인", page_icon="🔑")


# 1. Supabase 연결 초기화 (secrets.toml 정보 사용)
@st.cache_resource
def init_supabase() -> Client:
    try:
        url = st.secrets["SUPABASE_URL"]
        key = st.secrets["SUPABASE_KEY"]
        return create_client(url, key)
    except Exception as e:
        st.error("⚠️ secrets.toml 파일에 SUPABASE_URL과 SUPABASE_KEY가 설정되어 있는지 확인해주세요.")
        return None


supabase = init_supabase()

st.title("🔑 로그인")
st.write("서비스 이용을 위해 로그인해주세요.")

# 2. 로그인 입력 폼
with st.form("login_form"):
    email = st.text_input("📧 이메일", placeholder="example@email.com")
    password = st.text_input("🔑 비밀번호", type="password")
    submit_button = st.form_submit_button("로그인")

# 3. 로그인 버튼 클릭 시 동작
if submit_button:
    if not email or not password:
        st.warning("이메일과 비밀번호를 모두 입력해주세요.")
    else:
        try:
            # Supabase 인증 시스템에 로그인 요청
            response = supabase.auth.sign_in_with_password({
                "email": email,
                "password": password
            })

            # 로그인 성공 시
            if response.user:
                # 세션 상태에 사용자 정보 저장
                st.session_state["is_logged_in"] = True
                st.session_state["user_email"] = email

                # 가입 시 user_profiles 테이블에 저장했던 성명(Name) 가져오기
                try:
                    user_info = supabase.table("user_profiles").select("name").eq("id",
                                                                                  response.user.id).single().execute()
                    st.session_state["user_name"] = user_info.data["name"]
                except:
                    # 프로필 정보를 못 찾을 경우 이메일 앞부분 사용
                    st.session_state["user_name"] = email.split('@')[0]

                st.success(f"🔓 {st.session_state['user_name']} 선생님, 환영합니다!")

                # [중요] 로그인 성공 후 앱 상태를 새로고침하여 사이드바 메뉴를 업데이트함
                st.rerun()

        except Exception as e:
            # 상세 에러 메시지 출력 (예: 이메일 미인증, 비번 틀림 등)
            error_msg = str(e)
            if "Invalid login credentials" in error_msg:
                st.error("❌ 이메일 또는 비밀번호가 일치하지 않습니다.")
            elif "Email not confirmed" in error_msg:
                st.error("⚠️ 이메일 인증이 완료되지 않았습니다. 메일함을 확인하거나 Supabase 설정을 확인해주세요.")
            else:
                st.error(f"❌ 로그인 실패 상세 이유: {error_msg}")

# 하단 안내
st.markdown("---")
st.write("아직 계정이 없으신가요?")
if st.button("회원가입 하러 가기"):
    # app.py의 네비게이션 설정에 따라 페이지 이동
    st.switch_page("pages/join_membership.py")