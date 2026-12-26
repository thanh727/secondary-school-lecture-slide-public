# Kiểm định và nghiệm thu

## Gate 1 — Nguồn và phạm vi
Xác định mode, nguồn và mục tiêu. DEVELOP: đủ số tiết, mỗi tiết có kế hoạch và thời lượng hợp lý. MIGRATE: xác định invariant số slide, thứ tự, nội dung và tài nguyên.

## Gate 2 — Mẫu thiết kế
Nếu cần duyệt, tạo PPTX thử và ảnh từ cùng bản; chọn layout chứa nội dung khó nhất (title dài, cot/bảng, sơ đồ, bài tập). Dừng sau bàn giao nếu có yêu cầu duyệt.

## Gate 3 — Nội dung và thiết kế
Đối chiếu từng mục tiêu, hoạt động, dữ kiện, hình ảnh, câu hỏi/đáp án. Render tất cả slide từ bản lưu cuối; kiểm tra toàn bộ slide ở kích thước chiếu. Sửa lỗi clipping, overlap, sai dấu, thiếu tương phản, nhãn lệch hoặc hình méo rồi render lại. Kiểm tra bố cục thống nhất, slide section theo tiết. Rà visual storyboard và toàn bộ slide theo [visual-first.md](visual-first.md): VISUAL / TEXT-JUSTIFIED / REVISION. Yêu cầu sửa các slide dài chữ có cơ hội minh họa rõ và hình thiếu giá trị học tập trong phạm vi cho phép. Không đánh giá bằng số ảnh hoặc icon décor.

## Gate 4 — Tính toàn vẹn
Kiểm kê cấu trúc PPTX, tài nguyên, media, notes, animation, transition, hyperlinks. Với MIGRATE so sánh nguồn-đích và kiểm tra mọi sai khác chưa được duyệt. Khi có ứng dụng phù hợp, mở tệp và chạy thử slide có tương tác. Không giả định trình render tĩnh là PowerPoint.

## Báo cáo bàn giao
Phiên bản | số tiết | số slide | phạm vi | nguồn | thay đổi chính | checklist đã kiểm tra / một phần / chưa kiểm tra | giới hạn | liên kết file. Đánh dấu một phần hoặc chưa kiểm tra đối với các kiểm tra không thực hiện được.

## Gate Animation Show
Đối chiếu ANIM-01/02/03 và chạy Microsoft PowerPoint Slide Show trên đúng PPTX lưu cuối, xem mọi slide animation và từng trạng thái click. Kiểm tra animation native, trigger, hướng, nhãn, đáp án, slide advance và accessibility. XML/MP4 không thay thế playback; nếu môi trường thiếu PowerPoint ghi HOLD/CHƯA CHẠY THỬ, không báo PASS. Slide tĩnh có lý do được rà theo brief.

## Gate chiều sâu và thời lượng
Đối chiếu CUR-05/SUB-04/CUR-06 với lesson-depth-and-pacing.md. Rà từng mục tiêu/kiến thức và thời lượng theo beat, đủ lý giải, hình, ví dụ, hoạt động, đánh giá, mở rộng có nguồn và phù hợp lớp. Rà cả tiết hụt nội dung lẫn quá tải. Học sinh cần có thời gian phản hồi. Chạy walkthrough có mốc thời gian, ghi giả định; chưa đo thực thì nêu rõ. Đối chiếu số slide/hash tệp thật (không đếm animation state/appendix làm slide chính). Không PASS compact deck thiếu lý do/phê duyệt.

## Gate khóa tiết
Rà CUR-07/08 và period-closure.md: từng tiết (cả cuối bài) có slide tổng kết riêng rõ ranh giới, key points cô đọng bao phủ CORE đã học, exit check và đáp án đúng, kết nối tiết tiếp hoặc chốt/vận dụng. Kiểm tra thời gian, trạng thái click, summary thực tế trên PPTX/notes; không giảng nội dung mới sau khóa, không tự chuyển sang tiết sau, không dùng tổng kết cuối bài thay cho từng tiết.

## Gate cải tiến tự chủ (v0.5.3)
Theo autonomous-quality-loop.md, full workflow chỉ chuyển Owner review khi dossier và audit loop đạt, tự đánh giá và independent score đều 4 từng criterion, không required finding mở, optional có disposition, hash bundle hợp lệ, đủ evidence thực, consent đã yêu cầu và PLAN link. Sửa rồi reviewer recheck, không producer tự đóng. HOLD khi thiếu công cụ/nguồn/độc lập, không coi XML hoặc synthetic test là playback thật. Không chuyển draft chưa đạt chỉ vì đã chạy hết một lượt.
