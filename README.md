# Phân Tích Đúc Thép (web-al-loss)

Dự án này cung cấp một bảng điều khiển (dashboard) phân tích thời gian thực để giám sát quy trình đúc thép, tập trung đặc biệt vào mối tương quan giữa Tốc độ và Nhiệt độ, cũng như phân tích Chất lượng.

## 🏗️ Kiến Trúc Dự Án

Dự án tuân theo **Kiến trúc Flask Module** sử dụng mẫu thiết kế "Application Factory" (Nhà máy Ứng dụng). Điều này đảm bảo khả năng mở rộng, dễ bảo trì và phân chia trách nhiệm rõ ràng.

### 🗺️ Tổng Quan Hệ Thống

```text
run.py (Cổng Chính - Entry Point)
  |
  v
app/__init__.py (Nhà Máy App) --> config.py (Cấu Hình)
  |
  v
app/routes.py (Điều Phối/Controller)a
  |                  \
  v                   v
app/services.py    app/templates/ & app/static/
(Xử Lý Logic)      (Giao Diện/Presentation)
```

---

## 🧩 Chi Tiết Thành Phần

### 1. Cổng Chính: `run.py`
Cánh cổng đi vào ứng dụng.
- **Chức năng**: Import hàm `create_app` từ gói `app`.
- **Vai trò**: Khởi tạo ứng dụng Flask và bật server WSGI (`app.run()`).
- **Lợi ích**: Tách biệt logic khởi động server khỏi cấu hình ứng dụng.

### 2. Nhà Máy: `app/__init__.py`
Khởi tạo ngữ cảnh ứng dụng Flask.
- **App Instance**: Tạo đối tượng Flask.
- **Cấu hình**: Nạp cài đặt từ `config.py`.
- **Blueprints**: Đăng ký `app/routes.py` để xử lý định tuyến URL.

### 3. Cấu Hình: `config.py`
Kho lưu trữ tập trung cho các cài đặt ứng dụng.
- Quản lý đường dẫn file (vd: `DATA_FILE`), khóa bí mật (secret keys), và biến môi trường.
- Đảm bảo code logic (`services.py`) không bị phụ thuộc cứng vào chi tiết môi trường cụ thể.

### 4. Lớp Điều Phối (Controller): `app/routes.py`
Đóng vai trò như lễ tân/điều phối viên cho các yêu cầu HTTP.
- **Web Routes**: Phục vụ các trang HTML (vd: `@main.route('/')` -> `index.html`).
- **API Routes**: Xử lý yêu cầu dữ liệu (vd: `@main.route('/api/data')`).
- **Logic**: **Không** xử lý dữ liệu trực tiếp tại đây. Nó gọi `services.py` để lấy/xử lý dữ liệu và trả về JSON cho frontend.

### 5. Lớp Dịch Vụ (Service): `app/services.py`
Bộ máy xử lý logic nghiệp vụ và dữ liệu cốt lõi.
- **Nạp Dữ Liệu**: Đọc dữ liệu thô từ CSV bằng Pandas (Được cache qua hàm `load_data()`).
- **Lọc Dữ Liệu**: Thực hiện logic cắt dữ liệu theo ngày và loại bỏ nhiễu (vd: `speed > 0`).
- **Chuyển Đổi**: Biến đổi các DataFrame phức tạp của Pandas thành dạng JSON/List nhẹ nhàng để frontend dễ sử dụng.

### 6. Lớp Giao Diện (Presentation): `app/templates` & `app/static`
- **Templates (`index.html`)**: Khung xương HTML sử dụng Jinja2 templating.
- **Static (`style.css`, `main.js`)**:
  - **JS**: Gọi dữ liệu bất đồng bộ (`fetch('/api/data')`) và vẽ biểu đồ tương tác bằng ECharts.
  - **CSS**: Cung cấp giao diện (Bootstrap 5 + Custom styles).

---

## 🔄 Ví Dụ Luồng Dữ Liệu

Khi người dùng cập nhật khoảng thời gian:

1.  **Frontend**: `main.js` gửi yêu cầu GET: `/api/data?start=...&end=...`
2.  **Controller**: `routes.py` trích xuất tham số và gọi `services.get_filtered_data()`.
3.  **Service**: `services.py` truy vấn DataFrame đã cache, áp dụng bộ lọc, và trả về dữ liệu đã xử lý.
4.  **Response**: `routes.py` chuyển đổi dữ liệu này thành JSON.
5.  **Hiển thị**: `main.js` nhận JSON và cập nhật lại biểu đồ ECharts.
