"""Buoc 1: kiem tra du lieu Delhi (Kaggle) va tao chuoi nhiet do sach.
Kiem tra: kieu thoi gian, sap xep, ngay trung, gia tri thieu, ngay bi thieu trong chuoi,
va TRUNG THOI DIEM o ranh gioi train/test."""
import pandas as pd

train = pd.read_csv("data/DailyDelhiClimateTrain.csv", parse_dates=["date"])
test = pd.read_csv("data/DailyDelhiClimateTest.csv", parse_dates=["date"])

for name, d in [("Train", train), ("Test", test)]:
    d.sort_values("date", inplace=True)
    full = pd.date_range(d["date"].min(), d["date"].max())
    print(f"--- {name} ---")
    print("So dong:", len(d), "| tu", d["date"].min().date(), "den", d["date"].max().date())
    print("Ngay trung:", int(d["date"].duplicated().sum()))
    print("Gia tri thieu (meantemp):", int(d["meantemp"].isna().sum()))
    print("Ngay bi thieu trong khoang:", len(full) - d["date"].nunique())

# Kiem tra trung thoi diem o ranh gioi train/test
overlap = sorted(set(train["date"]) & set(test["date"]))
print("\nNgay xuat hien o CA Train va Test:", [str(x.date()) for x in overlap])
for day in overlap:
    a = train.loc[train["date"] == day, "meantemp"].iloc[0]
    b = test.loc[test["date"] == day, "meantemp"].iloc[0]
    print(f"  {day.date()}: meantemp Train = {a:.2f}, Test = {b:.2f}")

# Xu ly: giu ban ghi trong Test, bo ban ghi trung trong Train
train = train[~train["date"].isin(overlap)].copy()
train["split"] = "train"
test["split"] = "test"
series = pd.concat([train, test])[["date", "meantemp", "split"]].reset_index(drop=True)
assert series["date"].is_unique and series["date"].is_monotonic_increasing
assert (series["date"].diff().dropna() == pd.Timedelta(days=1)).all()
series.to_csv("data/series.csv", index=False)
print("\nSau xu ly: Train", (series.split == "train").sum(), "ngay, Test", (series.split == "test").sum(),
      "ngay, chuoi lien tuc, khong trung. Da luu data/series.csv")
