import pandas as pd
import matplotlib.pyplot as plt

df = pd.read_csv("data/nhatrang_weather.csv", parse_dates=["date"])
t = df["temperature_2m_mean"]

print("Nhiet do nho nhat :", round(t.min(), 2), "ngay", df.loc[t.idxmin(), "date"].date())
print("Nhiet do lon nhat :", round(t.max(), 2), "ngay", df.loc[t.idxmax(), "date"].date())
print("Nhiet do trung binh:", round(t.mean(), 2))
print("Do lech chuan      :", round(t.std(), 2))
print("So dong            :", len(df))

plt.figure(figsize=(12, 4))
plt.plot(df["date"], t, linewidth=0.8)
plt.title("Nhiet do trung binh ngay tai Nha Trang (2021-2025)")
plt.xlabel("Ngay")
plt.ylabel("Do C")
plt.tight_layout()
plt.savefig("figures/nhiet_do_theo_thoi_gian.png", dpi=150)
print("Da luu figures/nhiet_do_theo_thoi_gian.png")