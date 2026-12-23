# MECHANICAL MATERIALS — Đề tài 14

Ứng dụng local dùng Python + Streamlit + SQLite. Có giao diện industrial và các chức năng:
- Xem danh sách vật liệu.
- Tìm kiếm theo mác hoặc nhóm.
- Lọc theo độ bền kéo và độ cứng.
- Thêm, sửa, xóa vật liệu.
- Biểu đồ phân bố nhóm, biểu đồ tương quan và xếp hạng độ bền kéo.
- Xuất Excel, CSV và SQL backup.
- Lưu dữ liệu bền vững trên máy tính trong `mechanical_materials.db`.

## 1. Cài đặt

Cần Python 3.10 trở lên. Giải nén ZIP, mở Terminal/CMD tại thư mục `MECHANICAL_MATERIALS`.

### Windows

```bash
py -m venv .venv
.venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run app.py
```

### macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run app.py
```

Trình duyệt thường tự mở tại `http://localhost:8501`. Nếu không, tự nhập địa chỉ này.

## 2. Lưu dữ liệu

Ứng dụng tự tạo file `mechanical_materials.db` trong thư mục dự án ở lần chạy đầu. Dữ liệu vẫn còn sau khi đóng website hoặc khởi động lại máy. Không xóa file này nếu muốn giữ dữ liệu.

Để sao lưu, dùng chức năng **Xuất dữ liệu** trong ứng dụng hoặc sao chép file `mechanical_materials.db` khi ứng dụng đã dừng.

## 3. Cấu trúc thư mục

```text
MECHANICAL_MATERIALS/
├── app.py
├── requirements.txt
├── README.md
├── database/
│   └── schema_mysql.sql
└── mechanical_materials.db  (tự sinh khi chạy)
```

## 4. Các chức năng tương ứng đề tài

| Mã | Chức năng |
|---|---|
| CN1 | Xem tất cả vật liệu |
| CN2 | Tìm theo tên hoặc một phần tên |
| CN3 | Thêm vật liệu |
| CN4 | Cập nhật vật liệu |
| CN5 | Xóa vật liệu |
| CN6 | Lọc theo khoảng độ bền kéo và độ cứng |
| CN7 | Thống kê, biểu đồ và tương quan |
| CN8 | Xuất Excel, CSV và SQL backup |

## 5. Ghi chú

- Dữ liệu mẫu khởi tạo theo đúng 9 dòng SQL được cung cấp.
- Giới hạn chảy `NULL` được giữ cho các mác gang xám.
- Tên mác vật liệu là duy nhất, không phân biệt hoa/thường.
- Độ cứng được hiển thị theo HB theo mô tả đề tài; hãy xác nhận đơn vị/tiêu chuẩn của dữ liệu đầu vào.
- Đây là bản triển khai local, không công khai Internet. Nếu muốn nhiều máy truy cập chung cần triển khai máy chủ và cơ sở dữ liệu dùng chung, không chỉ chia sẻ file SQLite.
