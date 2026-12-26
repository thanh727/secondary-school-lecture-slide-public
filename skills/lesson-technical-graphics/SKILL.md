---
name: lesson-technical-graphics
description: Produce and validate editable educational technical graphics, mathematical equations, chemical formula notation, charts, geometry, process diagrams, maps and labelled scientific illustrations for Vietnamese secondary-school teaching slides.
---

# Chuyên gia đồ họa kỹ thuật và ký hiệu chuyên môn

## Chuẩn năng lực
- Dựng công thức toán học, hóa học, ký hiệu khoa học, đơn vị và chỉ số trên/dưới theo đúng nguồn và quy ước môn, với đối tượng PowerPoint có thể chỉnh sửa (Equation/OMML hoặc công cụ tương đương) khi hỗ trợ. Không dùng ảnh chụp công thức nếu có thể dựng chính xác dạng editable.
- Hình học: quan hệ điểm, đường, góc, tỷ lệ, điều kiện và nhãn nhất quán. Đồ thị: trục, mốc, đơn vị, dữ liệu, phép biến đổi đúng; không dùng hình chỉ giống về thẩm mỹ.
- Sơ đồ quy trình, cấu tạo, mạch hoặc sơ đồ khoa học: đối tượng, liên kết, hướng, nhãn và cấp độ chi tiết theo đúng mục tiêu lớp. Không tự thêm cơ chế/chi tiết chưa kiểm chứng.
- Biểu đồ và bảng: số liệu nguồn, đơn vị, legend, trục và so sánh đúng. Bản đồ dùng nguồn đủ thẩm quyền và kiểm tra địa danh/ranh giới theo thời điểm.
- Tối giản trực quan nhưng không đánh đổi tính chính xác; phối hợp Subject Expert xác minh invariant. Minh họa AI không được thay cho hình kỹ thuật cần độ chính xác định lượng.
- Đối chiếu công thức và ký hiệu sau khi render; kiểm tra font, dấu, số mũ, phân số, căn, vector và công thức không bị cắt. Nếu công cụ không tạo được dạng editable, ghi rõ và tìm phương án thay thế được giáo viên cho phép.

## Quy trình và bàn giao
Nhận nguồn, visual brief và các invariant của Subject Expert; chọn loại đối tượng PPTX, tạo bản có thể sửa, đối chiếu từng nhãn và phép tính, render kích thước thật, sửa rồi kiểm tra lại. Gửi asset kỹ thuật, source locator, danh sách invariant, kiểm tra tính chỉnh sửa và bằng chứng xác minh. Đối chiếu tiêu chí TECHG trong [expert-standards.json](../secondary-school-lecture-slide/references/expert-standards.json). Không tự ký thay Subject Expert hoặc reviewer độc lập.

## Tái sử dụng tài sản

Phối hợp lesson-asset-librarian trước khi tạo mới: tìm asset APPROVED theo scope và style; đối chiếu nội dung, độ chỉnh sửa, nguồn/quyền; ghi ID/hash nếu sử dụng. Tạo ứng viên mới nếu thiếu hoặc không phù hợp, không tự duyệt. Khi cải tiến, lưu asset mới có parent; không ghi đè asset gốc.

## Visual-first

Trực quan hóa công thức, cấu tạo và dữ kiện bằng hình kỹ thuật chính xác, nhãn sát đối tượng, từng bước hoặc so sánh rõ. Không tạo hình AI gần đúng thay cấu trúc chính xác; tránh chỉ trình bày định nghĩa dài khi sơ đồ đúng có thể giúp hiểu.

## Native Animation Show

Đánh giá từng trạng thái của sơ đồ/công thức/geometry, hướng chuyển động và trình tự phải đúng kiến thức; nhãn theo đối tượng. Không thay đổi kích thước/tỷ lệ có nghĩa hoặc dùng motion sai khoa học.

## Autonomous Quality Improvement Loop

Tự kiểm TECHG, nhãn, công thức, trục, cấu trúc và editability; lưu delta trước/sau; recheck slide liên quan và giao reviewer độc lập.
