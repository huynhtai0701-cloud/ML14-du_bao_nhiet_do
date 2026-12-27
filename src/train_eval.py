"""Buoc 2: tao dac trung tre / trung binh truot, chon so lag bang validation,
so sanh Linear Regression voi naive baseline tren tap test (MAE, RMSE), sai so theo thang.
Quy uoc: du doan nhiet do ngay d chi dung thong tin cac ngay TRUOC d (khong dung tuong lai)."""
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error

s = pd.read_csv("data/series.csv", parse_dates=["date"]).set_index("date")
temp, split = s["meantemp"], s["split"]

def rmse(y, p):
    return float(np.sqrt(mean_squared_error(y, p)))

def make_features(k, w):
    """lag1..lagk = nhiet do k ngay truoc; roll{w} = trung binh w ngay truoc (khong gom ngay du doan)."""
    df = pd.DataFrame({"y": temp})
    for j in range(1, k + 1):
        df[f"lag{j}"] = temp.shift(j)
    if w:
        df[f"roll{w}"] = temp.shift(1).rolling(w).mean()
    return df.dropna()

# ---- 1. Chon so lag (k) va cua so trung binh truot (w) bang VALIDATION ----
VAL_START, VAL_END = "2016-01-01", "2016-12-31"       # validation = nam 2016
rows = []
for w in [None, 7, 14, 30]:
    for k in range(1, 15):
        df = make_features(k, w)
        fit = df[df.index < VAL_START]
        val = df[(df.index >= VAL_START) & (df.index <= VAL_END)]
        m = LinearRegression().fit(fit.drop(columns="y"), fit["y"])
        p = m.predict(val.drop(columns="y"))
        rows.append({"w": 0 if w is None else w, "k": k,
                     "val_MAE": mean_absolute_error(val["y"], p), "val_RMSE": rmse(val["y"], p)})
grid = pd.DataFrame(rows)
grid.round(4).to_csv("figures/chon_lag_validation.csv", index=False)
best = grid.sort_values("val_RMSE").iloc[0]
K, W = int(best["k"]), (int(best["w"]) or None)
print("Top 5 cau hinh theo validation RMSE:")
print(grid.sort_values("val_RMSE").head(5).round(3).to_string(index=False))
print(f"\n=> Chon k = {K} lag, trung binh truot w = {W}")

# ---- 2. Huan luyen lai tren TOAN BO train, danh gia tren TEST ----
df = make_features(K, W)
tr = df[df.index.isin(s.index[split == "train"])]
te = df[df.index.isin(s.index[split == "test"])]
Xtr, ytr, Xte, yte = tr.drop(columns="y"), tr["y"], te.drop(columns="y"), te["y"]
model = LinearRegression().fit(Xtr, ytr)
pred_lr = model.predict(Xte)

pred = {
    "Naive: ngay mai = hom nay": te["lag1"].values,
}
# baseline phu: trung binh 7 ngay truoc
r7 = make_features(7, 7).loc[te.index, "roll7"].values
pred["Trung binh 7 ngay truoc"] = r7
# hoi quy tuyen tinh chi theo thoi gian (chi so ngay)
tt = pd.DataFrame({"t": np.arange(len(temp))}, index=temp.index)
mt = LinearRegression().fit(tt.loc[tr.index], ytr)
pred["LR chi theo thoi gian (xu huong)"] = mt.predict(tt.loc[te.index])
# so sanh them cac mo hinh LR don gian hon (khong dung trung binh truot)
for k2 in (1, 3, 7):
    d2 = make_features(k2, None)
    a, b = d2[d2.index.isin(s.index[split == "train"])], d2.loc[te.index]
    pred[f"LR theo lag (k={k2})"] = LinearRegression().fit(a.drop(columns="y"), a["y"]).predict(b.drop(columns="y"))
pred[f"LR theo lag (k={K}" + (f", TB truot {W}" if W else "") + ") - chon boi validation"] = pred_lr

res = pd.DataFrame([{"Mo hinh": n, "MAE": mean_absolute_error(yte, p), "RMSE": rmse(yte, p)}
                    for n, p in pred.items()]).round(3)
res.to_csv("figures/ket_qua_test.csv", index=False)
print("\nKet qua tren tap TEST (%d ngay, %s den %s):" % (len(te), te.index[0].date(), te.index[-1].date()))
print(res.to_string(index=False))

coef = pd.Series(model.coef_, index=Xtr.columns)
coef.loc["(he so chan w0)"] = model.intercept_
coef.round(4).to_csv("figures/he_so_mo_hinh.csv", header=["he_so"])
print("\nHe so mo hinh LR:"); print(coef.round(4).to_string())

# ---- 3. Sai so theo thang tren TEST ----
names = list(pred.keys())
mon = pd.DataFrame({"thang": te.index.month, "Naive": np.abs(yte.values - pred[names[0]]),
                    "LR theo lag": np.abs(yte.values - pred_lr)}).groupby("thang").mean().round(3)
mon["so_ngay"] = te.groupby(te.index.month).size()
mon.to_csv("figures/sai_so_theo_thang.csv")
print("\nMAE theo thang (test):"); print(mon.to_string())

# ---- 4. Bieu do ----
plt.figure(figsize=(11, 4))
plt.plot(te.index, yte.values, label="Thuc te", lw=1.8)
plt.plot(te.index, pred[names[0]], label="Naive", lw=1.1, alpha=.8)
plt.plot(te.index, pred_lr, label="LR theo lag", lw=1.4)
plt.title("Nhiet do trung binh ngay ke tiep tren tap test (Delhi 2017)"); plt.ylabel("Do C"); plt.legend()
plt.tight_layout(); plt.savefig("figures/du_bao_tren_test.png", dpi=150); plt.close()

g0 = grid[grid["w"] == 0]
plt.figure(figsize=(6.5, 3.8)); plt.plot(g0["k"], g0["val_RMSE"], marker="o")
plt.xlabel("So lag k (khong dung trung binh truot)"); plt.ylabel("RMSE tren validation (do C)")
plt.title("Chon so lag bang validation (nam 2016)"); plt.tight_layout()
plt.savefig("figures/chon_lag.png", dpi=150); plt.close()

mon[["Naive", "LR theo lag"]].plot(kind="bar", figsize=(6.5, 3.8)); plt.ylabel("MAE (do C)")
plt.title("MAE theo thang tren tap test"); plt.xticks(rotation=0); plt.tight_layout()
plt.savefig("figures/sai_so_theo_thang.png", dpi=150); plt.close()
print("\nDa luu bieu do vao thu muc figures")
