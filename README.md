# ML14 – Dự báo nhiệt độ trung bình ngày kế tiếp bằng hồi quy tuyến tính theo thời gian

Đồ án cơ sở ngành – Trường Đại học Nha Trang, Khoa Công nghệ thông tin
Nhóm đề tài: Chuỗi thời gian | Mã đề tài: ML14

- **Sinh viên:** Huỳnh Văn Tài – MSSV 66133249 – Lớp 66.KHMT
- **Giảng viên hướng dẫn:** Thầy Mai Cường Thọ
- **Trang minh họa (chạy trên trình duyệt):** https://huynhtai0701-cloud.github.io/ML14-du_bao_nhiet_do/

## 1. Mục tiêu

Dự báo nhiệt độ trung bình của ngày kế tiếp (t+1) chỉ dựa trên nhiệt độ các ngày đã quan sát, bằng hồi quy tuyến tính với đặc trưng trễ (lag) và trung bình trượt, rồi so sánh với naive baseline ("ngày mai bằng hôm nay") bằng MAE và RMSE.

## 2. Dữ liệu

Bộ **Daily Climate Time Series Data** (Kaggle, tác giả sumanthvrao), khí hậu hằng ngày của Delhi, 01/01/2013 đến 24/04/2017, giấy phép CC0.
Nguồn: https://www.kaggle.com/datasets/sumanthvrao/daily-climate-time-series-data

| Tệp | Số dòng | Khoảng thời gian |
|---|---|---|
| `data/DailyDelhiClimateTrain.csv` | 1462 | 01/01/2013 – 01/01/2017 |
| `data/DailyDelhiClimateTest.csv` | 114 | 01/01/2017 – 24/04/2017 |

Chỉ dùng cột `meantemp` (nhiệt độ trung bình ngày, °C). Không dùng các cột còn lại theo phạm vi đề tài.

**Ngày trùng ở ranh giới:** 01/01/2017 xuất hiện ở cả hai tệp với hai giá trị khác nhau (10,00 ở Train và 15,91 ở Test). Quy tắc xử lý: giữ bản ghi trong Test, bỏ bản ghi trong Train. Sau xử lý: Train 1461 ngày, Test 114 ngày, chuỗi liên tục và không trùng.

## 3. Phương pháp

- Đặc trưng: `lag1..lagk` (nhiệt độ k ngày trước ngày cần dự báo) và trung bình trượt `roll{w}` của w ngày trước đó. Mọi đặc trưng chỉ dùng các ngày **trước** ngày cần dự báo nên không dùng thông tin tương lai.
- Mô hình: hồi quy tuyến tính (`sklearn.linear_model.LinearRegression`), có đối chiếu với phương trình chuẩn w = (XᵀX)⁻¹Xᵀy.
- Chia dữ liệu theo thời gian: học 2013–2015, validation 2016 (chọn k và w), huấn luyện lại trên toàn bộ Train (2013–2016), kiểm tra trên Test (114 ngày).
- Đánh giá: MAE, RMSE, so với naive; phân tích sai số theo tháng.

## 4. Kết quả trên tập Test (114 ngày)

| Mô hình | MAE (°C) | RMSE (°C) |
|---|---|---|
| Naive: ngày mai = hôm nay | 1,314 | 1,684 |
| Trung bình 7 ngày trước | 2,065 | 2,459 |
| Hồi quy chỉ theo thời gian | 7,116 | 8,065 |
| Hồi quy theo lag, k = 1 | 1,297 | 1,669 |
| Hồi quy theo lag, k = 3 | 1,292 | 1,672 |
| Hồi quy theo lag, k = 7 | 1,350 | 1,691 |
| Hồi quy theo lag, k = 11 (chỉ lag) | 1,339 | 1,700 |
| **Hồi quy k = 11 kèm trung bình trượt 30 ngày (chọn bởi validation)** | **1,337** | **1,708** |

**Nhận xét:** hồi quy tuyến tính theo lag chỉ ngang naive (chênh khoảng 1 đến 2%, chưa đủ để kết luận cách nào hơn với 114 ngày). Hệ số tương quan giữa nhiệt độ hôm nay và ngày mai trên Train là 0,974 và trọng số của lag1 là 0,782, nên nhiệt độ hôm nay đã chứa gần hết thông tin hữu ích.

![Thực tế và dự báo trên tập test](figures/du_bao_tren_test.png)

## 5. Cấu trúc kho mã

```
data/        Dữ liệu Kaggle (Train, Test) và series.csv (chuỗi sau xử lý)
src/
  check_data.py   Kiểm tra dữ liệu, xử lý ngày trùng, tạo data/series.csv
  train_eval.py   Tạo đặc trưng, chọn k và w bằng validation, đánh giá trên Test, vẽ biểu đồ
figures/     Bảng kết quả (.csv) và biểu đồ (.png)
index.html   Trang minh họa (GitHub Pages)
requirements.txt
```

## 6. Cách chạy lại

Yêu cầu Python 3.11 trở lên. Trong thư mục dự án (Windows):

```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python src\check_data.py
python src\train_eval.py
```

Kết quả (bảng và biểu đồ) được ghi vào thư mục `figures`.

## 7. Hạn chế

- Tập Test chỉ gồm tháng 1 đến tháng 4 năm 2017 (114 ngày), lệch mùa so với Train, nên kết quả khó đại diện cho cả năm.
- Chỉ dùng nhiệt độ quá khứ, một ngày dự báo, một thành phố; chưa có đặc trưng mùa vụ; chưa kiểm tra tự tương quan của phần dư.

## 8. Tài liệu tham khảo

1. Kaggle – Daily Climate Time Series Data (sumanthvrao).
2. Pedregosa et al., *Scikit-learn: Machine Learning in Python*, JMLR 12, 2011.
3. Hyndman & Athanasopoulos, *Forecasting: Principles and Practice* (3rd ed.), OTexts.
