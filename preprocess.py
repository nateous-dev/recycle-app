# 나누는 규칙
import re

import pandas as pd

RAW = "data/raw/waste_schedule_raw.csv"


def split_areas(text):
    text = text.strip()
    if text in ("", "없음", ".", "-"):
        return ["전체"]
    text = re.sub(
        r"([가-힣]+)((?:\d+\s*,\s*)+\d+)동",
        lambda m: ",".join(f"{m[1]}{n.strip()}동" for n in m[2].split(",")),
        text,
    )
    parts = re.split(r"[,+](?![^()]*\))", text)
    return [p.strip() for p in parts if p.strip()]


def needs_review(name):
    odd = re.search(r"^\d+(가|동)?$|.{25,}", name)
    return bool(odd) or name.count("(") != name.count(")")


assert split_areas("휘경1,2동") == ["휘경1동", "휘경2동"]
assert split_areas("사근동+행당1동") == ["사근동", "행당1동"]
assert split_areas("면목3.8동") == ["면목3.8동"]

# 영문 머릿글: 한글 열 이름 -> 영문 열 이름 변경


# 영문 머릿글: 한글 열 이름 → 영문 열 이름
COLUMNS = {
    "개방자치단체코드": "local_gov_code",
    "관리번호": "management_no",
    "시도명": "sido",
    "시군구명": "sigungu",
    "관리구역명": "zone_name",
    "관리구역대상지역명": "target_area_raw",
    "배출장소유형": "place_type",
    "배출장소": "place",
    "생활쓰레기배출방법": "general_method",
    "음식물쓰레기배출방법": "food_method",
    "재활용품배출방법": "recycle_method",
    "일시적다량폐기물배출방법": "bulk_method",
    "일시적다량폐기물배출장소": "bulk_place",
    "생활쓰레기배출요일": "general_days",
    "음식물쓰레기배출요일": "food_days",
    "재활용품배출요일": "recycle_days",
    "생활쓰레기배출시작시각": "general_start",
    "생활쓰레기배출종료시각": "general_end",
    "음식물쓰레기배출시작시각": "food_start",
    "음식물쓰레기배출종료시각": "food_end",
    "재활용품배출시작시각": "recycle_start",
    "재활용품배출종료시각": "recycle_end",
    "일시적다량폐기물배출시작시각": "bulk_start",
    "일시적다량폐기물배출종료시각": "bulk_end",
    "미수거일": "no_collection_days",
    "관리부서명": "department",
    "관리부서전화번호": "department_phone",
    "데이터기준일자": "base_date",
    "데이터갱신구분": "update_type",
    "데이터갱신시점": "update_time",
    "최종수정시점": "modified_time",
}

# 데이터 읽기
df = pd.read_csv(RAW, encoding="cp949", dtype=str, keep_default_na=False)

# 머리글을 영문으로 바꾸고 검사
missing = set(COLUMNS) - set(df.columns)
assert not missing, f"원본에 없는 열: {missing}"
df = df.rename(columns=COLUMNS)
assert all(c.isascii() for c in df.columns), "영문으로 안 바뀐 열이 있어요"

# 일정 표에 key 붙이기
df.insert(0, "schedule_id", [f"S{i:06d}" for i in range(1, len(df)+1)])

# 지역 표: 동네 하나를 한 행으로 나누기
area = df[["schedule_id", "sido", "sigungu", "target_area_raw"]].copy()
area["area_name"] = area["target_area_raw"].map(split_areas)
area = area.explode("area_name").drop_duplicates(["schedule_id", "area_name"])
area.insert(0, "area_id", [f"A{i:06d}" for i in range(1, len(area) + 1)])
area["needs_review"] = area["area_name"].map(needs_review)

# 저장
df.to_csv("data/processed/schedule.csv", index=False, encoding="utf-8-sig")
area.to_csv("data/processed/area.csv", index=False, encoding="utf-8-sig")

# 검증 결과
print("원본 행:", len(df))
print("지역 행:", len(area))
print("검토 필요:", area["needs_review"].sum())
print("area_id 중복:", area["area_id"].duplicated().sum())
print("짝 없는 schedule_id:", (~area["schedule_id"].isin(df["schedule_id"])).sum())
print("지역이 없는 일정:", (~df["schedule_id"].isin(area["schedule_id"])).sum())