import os
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

# 화면 만들기
st.title("우리동네 분리수거 도우미")

region = st.selectbox("지역을 골라 주세요", ["서울특별시", "부산광역시", "경기도"])
st.write(f'선택한 지역: {region}')

# 키 확인
if os.getenv("OPENAI_API_KEY"):
    st.success("API 키를 찾았어요.")
else:
    st.warning("API키가 아직 없어요. 지금 단계는 없어도 괜찮아요.")

# 데이터 살펴보기
