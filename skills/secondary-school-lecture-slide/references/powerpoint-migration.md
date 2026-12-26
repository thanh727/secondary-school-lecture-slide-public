# Chuyển đổi PPTX nguyên trạng

1. Tạo bản sao nguồn; ghi số slide, thứ tự, kích thước, văn bản, ghi chú, tài nguyên, media, biểu đồ, công thức, hyperlink, action, timing/transition.
2. Phân loại đối tượng: text thông thường, tài nguyên chuyên môn, đối tượng có hiệu ứng, linked/embedded object. Ưu tiên đổi theme, background, bố cục bằng chỉnh trực tiếp khi bảo toàn đối tượng, ID và quan hệ.
3. Không dựng lại từ ảnh, không xóa đối tượng có timing, không tự sửa relationship hoặc trigger. Tránh thư viện round-trip làm mất tính năng không hỗ trợ. Khi cần sửa OOXML, giữ package parts, rels, IDs, XML namespaces và content types; kiểm tra rels sau sửa.
4. So sánh nguồn/bản đích theo thứ tự slide, không theo tên file nội bộ. Kiểm kê package, kiểm tra sự tồn tại của media, geometry, notes, XML timing và transition. Đối chiếu ảnh sau render.
5. Nếu có Microsoft PowerPoint, chạy slide có animation, trigger, video/audio, hyperlink và kiểm tra thứ tự. Nếu không, báo “kiểm tra cấu trúc, chưa chạy PowerPoint”. Không bảo đảm animation chỉ bằng việc file mở được.

MIGRATE nghiêm ngặt không thay minh họa nếu không có chỉ định. DEVELOP có thể tái thiết kế hình/slide và cấu trúc theo kế hoạch các tiết; xây dựng lại animation nếu có yêu cầu và kiểm tra được.
