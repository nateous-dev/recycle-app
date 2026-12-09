# 1. 도구 가져오기
import pandas as pd
import streamlit as st


# 2. 데이터 읽기
@st.cache_data
def load_data():
    area = pd.read_csv("data/processed/area.csv", dtype=str, keep_default_na=False)
    schedule = pd.read_csv("data/processed/schedule.csv", dtype=str, keep_default_na=False)
    return area.to_dict("records"), schedule.to_dict("records")


# 3. 목록을 만드는 함수와 줄을 고르는 함수
def get_names(rows, column):
    names = []
    for row in rows:
        if row[column] not in names:
            names.append(row[column])
    return sorted(names)


def get_rows(rows, column, value):
    result = []
    for row in rows:
        if row[column] == value:
            result.append(row)
    return result


# 3-1. 요일 표시를 만드는 함수
def make_day_circles(days_text):
    # 요일마다 정한 원 모양 이모지입니다 (월~일, 서로 다른 색)
    circles = {
        "월": "🔴", "화": "🟠", "수": "🟡", "목": "🟢",
        "금": "🔵", "토": "🟣", "일": "🟤",
    }
    selected = days_text.split("+")  # "월+수+금"을 ["월", "수", "금"]으로 나눕니다
    text = ""  # 화면에 보여 줄 요일들을 이어 붙일 글입니다
    for day in ["월", "화", "수", "목", "금", "토", "일"]:  # 월요일부터 일요일까지 하나씩
        if day in selected:  # 이 요일에 배출한다면
            circle = circles[day]  # 요일별 색 원을 씁니다
        else:  # 배출하지 않는 요일이면
            circle = "⚪"  # 흰색 원(비활성)으로 표시합니다
        text += f"{circle}{day}  "  # 예: 🔴월  (원 + 요일 글자)
    if "기타" in selected:  # 원본 데이터에 "기타"가 있으면 글자로 덧붙입니다
        text += " 기타"
    return text


# 4. 제목과 예외 처리
st.title("우리동네 분리수거 도우미")

try:
    area, schedule = load_data()
except FileNotFoundError:
    st.error("데이터 파일이 없습니다. preprocess.py를 먼저 실행해 주세요.")
    st.stop()


# 5. 세 번 선택하기
sido = st.selectbox("시도", get_names(area, "sido"))
sido_rows = get_rows(area, "sido", sido)

sigungu = st.selectbox("시군구", get_names(sido_rows, "sigungu"))
sigungu_rows = get_rows(sido_rows, "sigungu", sigungu)

area_name = st.selectbox("우리 동네", get_names(sigungu_rows, "area_name"))
picked_rows = get_rows(sigungu_rows, "area_name", area_name)

# 6. key(schedule_id)로 배출 정보 연결하기
ids = []
for row in picked_rows:
    ids.append(row["schedule_id"])

result = []
for row in schedule:
    if row["schedule_id"] in ids:
        result.append(row)

# 7. 탭 만들기
st.write(f"{sido} {sigungu} {area_name}")
tab_guide, tab_question, tab_bulky = st.tabs(["배출 안내", "질문하기", "대형폐기물"])

# 8. 배출 안내 탭
with tab_guide:  # tab_guide 탭 안에 아래 내용을 표시합니다
    st.write(f"찾은 배출 정보: {len(result)}건")  # 찾은 건수를 글로 보여 줍니다
    if len(result) > 20:  # 20건보다 많으면
        st.write("정보가 많아 20건만 보여 드립니다. 배출 장소를 확인해 주세요.")  # 안내 문구를 보여 줍니다

    for row in result[:20]:  # 앞에서 20건까지, 한 건씩 꺼내서 반복합니다
        # 건마다 펼침 상자를 만듭니다. 결과가 1건이면 처음부터 펼쳐 둡니다
        with st.expander(f"{row['place_type']} · {row['place']}", expanded=len(result) == 1):
            # (화면에 보일 이름, 열 이름의 앞부분) 짝을 하나씩 꺼내서 반복합니다
            for label, key in [("생활쓰레기", "general"), ("음식물", "food"), ("재활용품", "recycle")]:
                st.write(f"**{label}**")  # 구분 이름을 굵게 보여 줍니다
                st.write(make_day_circles(row[key + "_days"]))  # 요일 원을 보여 줍니다
                st.write(f"시간: {row[key + '_start']} - {row[key + '_end']}")  # 시작 - 종료 시각
                st.write(f"방법: {row[key + '_method']}")  # 배출 방법
            st.write(f"미수거일: {row['no_collection_days']}")  # 수거하지 않는 날
            st.write(f"문의: {row['department']} {row['department_phone']}")  # 문의 부서와 전화번호
            st.write(f"데이터 기준일: {row['base_date']}")  # 이 정보가 만들어진 기준 날짜

# 9. 준비 중인 탭
with tab_question:  # 두 번째 탭 안에
    st.write("분리배출 질문 기능은 준비 중입니다.")  # 아직 없는 기능임을 알립니다

with tab_bulky:  # 세 번째 탭 안에
    st.write("대형폐기물 안내 기능은 준비 중입니다.")  # 아직 없는 기능임을 알립니다