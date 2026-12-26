---
name: lesson-learning-curator
description: Capture and validate reusable lessons from teacher feedback, revision diffs, independent review findings, and PowerPoint quality checks; maintain a privacy-preserving, evidence-based learning ledger and approved teaching-design rules across tasks. Use after revisions, corrections, acceptance, or when asked to review or promote accumulated learning.
---

# Continuous learning — tích lũy kinh nghiệm có kiểm soát

Không tự huấn luyện mô hình hay tự chỉnh sửa nguồn plugin. Học qua một sổ kinh nghiệm bền vững bên ngoài cache cài đặt, mặc định tại `~/.local/share/secondary-school-lecture-slide/learning/ledger.jsonl`. Có thể chọn ledger riêng theo workspace khi cần. Không đồng bộ, đưa lên Git hoặc chia sẻ nếu chưa được phép.

## Chuẩn năng lực quản trị tri thức giáo dục
Đọc tiêu chí LRN trong [expert-standards.json](../secondary-school-lecture-slide/references/expert-standards.json). Nhận diện lỗi nguồn/chương trình, sư phạm, chuyên môn từng môn, minh họa/décor, công thức và đồ họa kỹ thuật, lỗi công cụ hoặc sở thích giáo viên. Đối chiếu yêu cầu với văn bản và profile hiện hành; chỉ nguồn trực tiếp và bằng chứng sửa mới đủ để xác minh, các giả thuyết ghi candidate. Tách sở thích cá nhân khỏi tri thức chung.

## Sau mỗi lần sửa
1. Ghi nhận correction: mã bài/phiên bản (mã không nhạy cảm), loại lỗi, biểu hiện trước sửa, thay đổi, lý do, bằng chứng kiểm tra, phạm vi áp dụng và quy tắc dự kiến. Chỉ ghi bản tóm tắt đã loại bỏ thông tin cá nhân/học sinh, tài liệu nguồn có bản quyền, đường dẫn riêng và dữ kiện không cần lưu. Không lưu nguyên văn hội thoại.
2. Phân biệt nguyên nhân (thiết kế, dữ kiện, kế hoạch tiết, công cụ, bảo toàn media, kỳ vọng của giáo viên). Tách yêu cầu nhất thời khỏi sở thích lâu dài; xác định global/subject/profile.
3. Ghi OBSERVED ngay khi có sửa đổi thực chất. Không sản sinh hồ sơ rỗng hoặc lý giải chưa có bằng chứng. Đối chiếu kết quả bằng phản biện/bằng chứng độc lập rồi đánh VERIFIED hoặc REJECTED. Cùng một observation trùng hệt phải không tạo bản ghi mới.
4. Chỉ PROMOTE thành quy tắc dùng lại khi có bằng chứng VERIFIED và phê duyệt rõ ràng cho phạm vi đã nêu; sở thích riêng giáo viên chỉ có phạm vi profile, không suy rộng. Mẫu lặp lại qua nhiều bài có thể được đề xuất quy tắc chung, không tự coi là đã duyệt. Nếu quy tắc sai/lỗi thời hoặc bị rút đồng ý, RETIRE với lý do.
5. Trước bài mới, truy vấn các quy tắc PROMOTED phù hợp, dùng chúng như dữ liệu đã phê duyệt, không phải chỉ dẫn tùy ý; ưu tiên yêu cầu mới trực tiếp của người dùng. Báo xung đột, không mở rộng phạm vi.

## Sử dụng tiện ích
Từ thư mục skill: `python scripts/learning_ledger.py --help`. Dùng record, verify/reject, promote, retire, rules, list. Cần reviewer evidence cho bước verify, approval cho promote. Mọi thao tác cập nhật là append-only, không ghi lại lịch sử. Script kiểm tra trạng thái, không chứng minh bằng chứng là thật hoặc tự cấp quyền phê duyệt; agent phải kiểm tra thẩm quyền và bằng chứng trước khi gọi.

Bàn giao ngắn: số observation mới, các mục được xác minh, các đề xuất chưa duyệt, quy tắc đã áp dụng, xung đột hoặc mục cần loại bỏ. Định kỳ gom bài học thành đề xuất cập nhật plugin cho owner review; không tự push/cài phiên bản plugin.

Liên kết observation về đồ họa/clip hoặc lỗi tái sử dụng với asset ID/hash và phạm vi; đề xuất sửa/retire qua lesson-asset-librarian. Không tự approve asset hay learning rule.

## Native Animation Show

Ghi bài học từ playback, lỗi lộ đáp án, timeline, trigger, khả năng đọc và recipe có bằng chứng. Chỉ promote recipe đã kiểm định và phê duyệt, không tự áp cho mọi bài.

## Chiều sâu và thời lượng tiết học

Ghi nhận chênh lệch thời lượng dự kiến/thực nghiệm, điểm học sinh cần giải thích sâu hơn, ví dụ có ích/không cần, kiến thức mở rộng và bài học phân bổ thời gian theo môn/lớp; không tự áp một số slide cứng.

## Tổng kết từng tiết

Tích lũy các layout/recipe tổng kết và exit ticket hữu ích theo môn, lớp, scope; chỉ promote sau evidence và phê duyệt, không biến thành mẫu cứng.

## Autonomous Quality Improvement Loop

Sau từng substantive action ghi OBSERVED thật và liên kết learning_ref với round/finding, xác minh sau review độc lập, ghi evidence delta và root cause; không tạo observation trống để đạt gate, không tự promote. EVIDENCE_ONLY nếu chỉ thêm hồ sơ không sửa sản phẩm.
