# 데이터 살펴보기
import pandas as pd

file_path = "data/raw/waste_schedule_raw.csv"
df = pd.read_csv(file_path, encoding="cp949", dtype=str)

print("① 크기:", df.shape)
print("② 컬럼:", list(df.columns))

print("③ 빈칸 개수")
print(df.isna().sum())

print("④ 완전히 같은 행:", df.duplicated().sum())

print("⑤ 시도 이름")
print(df["시도명"].value_counts())

print("⑥ 관리번호 중복:", df["관리번호"].duplicated().sum())
print("⑦ 자치단체코드+관리번호 중복:", df.duplicated(["개방자치단체코드", "관리번호"]).sum())

