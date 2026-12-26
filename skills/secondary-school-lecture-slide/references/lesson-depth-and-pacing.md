# Phát triển chiều sâu và thời lượng thực của một tiết THCS

Đây là chuẩn sản xuất của plugin, không phải định mức số slide của Bộ GDĐT. Áp dụng CREATE/DEVELOP/OPTIMIZE lớn, tôn trọng phạm vi MIGRATE và chỉnh sửa nhỏ. Xác nhận số tiết, thời lượng mỗi tiết từ kế hoạch giáo viên/trường; không mặc định mỗi bài chỉ một tiết.

## 1. Nội dung trước, slide sau

Một bài giảng dùng để dạy trọn 45 phút không nên chỉ là bản tóm lược 9–10 slide. Với tiết thiên về hình thành kiến thức, dùng mốc thiết kế khởi đầu **khoảng 20–30 slide thực có vai trò dạy học/45 phút** (có thể rộng hơn nếu cần các trạng thái quan sát, ví dụ, bài tập; không phải chỉ tiêu bắt buộc hay định mức thời gian/slide). Tiết thực hành, đọc văn bản, thảo luận hoặc kiểm tra có thể ít hơn vì học sinh dành thời gian làm việc ngoài slide. Nếu tiết >=40 phút chỉ có <=10 slide được sử dụng, cần lý giải hoạt động thực chất và phê duyệt ngoại lệ của giáo viên. Không tính tương tác click, animation state, slide trùng và phụ lục là slide mới để đạt số lượng. Reviewer kiểm tra thiếu chiều sâu kể cả với 20–30 slide, và kiểm tra nhồi quá nhiều slide.

Chuyên gia chương trình/subject/idea phân rã mỗi ý trọng tâm: mục tiêu, nội dung nguồn, mạch kiến thức nền, giải thích bản chất (vì sao/cách thức), minh họa có nhãn, tình huống hoặc ví dụ cụ thể, so sánh/phản ví dụ/hiểu lầm nếu cần, hoạt động áp dụng, kiểm tra hiểu, kết luận. Không ép mọi ý phải có đủ tất cả thành phần; chọn mức độ phù hợp lớp, môn, thời lượng. Dùng nguồn đáng tin cho kiến thức mở rộng, phân biệt:
- CORE: nội dung/yêu cầu cần đạt theo chương trình, SGK và phạm vi.
- SUPPORT: ví dụ, giải thích nền, hình/tình huống giúp đạt CORE.
- EXTENSION: kiến thức bổ sung phù hợp lứa tuổi, liên hệ đời sống, kết nối bài sau, phân hóa; không thay thế CORE, không đưa kiến thức sai hoặc quá lớp. Có nguồn và lý do cần bổ sung.
- Không đẩy nội dung bắt buộc ra phụ lục hoặc làm học sinh quá tải chỉ để tăng số slide. Khi thiếu thời gian, ưu tiên CORE và đánh giá, chọn mở rộng có ích nhất. Tài liệu tùy chọn/backup phải được đánh dấu rõ và không cộng vào thời lượng dạy chính.

Mỗi mục tiêu có ít nhất một CORE, mỗi knowledge item có nguồn + locator + mục tiêu + teaching_intent (giải thích sâu gì, hình/hoạt động gì, giới hạn). Tạo đủ ví dụ, câu hỏi, phản hồi và hình minh họa có giá trị để giáo viên dạy trọn tiết, không chỉ bullet.

## 2. Storyboard và ngân sách thời gian

Lập đầy đủ agenda từ đầu đến cuối từng tiết, theo hoạt động. Mỗi hoạt động phân chia thành các beat (giải thích, quan sát, câu hỏi, thực hành, thảo luận, kiểm tra, chuyển tiếp, video), mỗi beat có số giây **bao gồm** thao tác click/animation, lời dẫn, thời gian học sinh làm việc, chờ trả lời, feedback nếu cùng beat. Không cộng hai lần với animation/video chạy cùng lúc. Có thể dùng cùng slide cho nhiều beat; không tính là nhiều slide. Hoạt động không chiếu slide được phép nếu có lý do và mục đích. Chừa dự phòng thời gian rõ, không cộng dự phòng hai lần. Tổng giây beat của activity khớp minutes của activity; tổng phút hoạt động + reserve_minutes khớp toàn bộ thời lượng tiết.

Ví dụ minh họa nội bộ (một tiết 45 phút thiên về hình thành kiến thức, không phải kế hoạch bắt buộc):
| Giai đoạn | Phút | Slide dự kiến |
| --- | ---: | ---: |
| Khởi động, vấn đề cần khám phá | 4 | 3 |
| Hình thành kiến thức, quan sát và giải thích sâu | 19 | 11 |
| Ví dụ trực quan và liên hệ/mở rộng phù hợp | 8 | 5 |
| Luyện tập, hỏi đáp và phản hồi | 8 | 5 |
| Tổng kết tiết, exit check, kết nối | 4 | 3 |
| Dự phòng/chuyển tiếp chưa phân vào hoạt động | 2 | 0 |
| Tổng | 45 | 27 |

Thời gian là ước lượng của thiết kế, không phải đo lường thực tế; cập nhật sau rehearsal/feedback. Với bài 2–3 tiết, phân phối kiến thức, luyện tập và dự án rõ theo từng tiết, không nhân cứng số slide hay lặp nội dung chỉ để đủ trang. Dùng hình minh họa, animation có mục đích và hỏi đáp theo chuẩn visual-first/animation-show. Lời dẫn chi tiết, câu hỏi, thời gian, đáp án và kiến thức bổ sung có thể đặt trong speaker notes; slide chiếu vẫn dễ đọc.

## 3. Hồ sơ máy kiểm tra

Trong full dossier v0.5.1, bổ sung:
- `knowledge_items`: danh sách `{id, depth:CORE|SUPPORT|EXTENSION, statement, source_id, locator, objective_ids, teaching_intent}`.
- `planned_slide_count`: tổng slide PPTX dự kiến kể cả phụ lục; `appendix_slides`: danh sách `{slide, purpose, knowledge_ids}`, nếu có, xếp cuối và không nằm trong lịch dạy chính.
- `periods[*].reserve_minutes` (int không âm), `reserve_reason` nếu >0.
- `activities[*].beats`: `{slide: positive integer hoặc null, seconds: positive integer, kind: EXPLAIN|OBSERVE|DISCUSS|PRACTICE|ASSESS|TRANSITION|MEDIA, purpose, knowledge_ids}`; slide null chỉ dành cho hoạt động không chiếu; purpose giải thích việc đang diễn ra. Mỗi beat có thời lượng thật. Mọi knowledge item CORE phải có beat trong lịch chính; SUPPORT/EXTENSION phải nằm trong beat hoặc phụ lục. Mỗi objective có CORE. Các slide chính theo thứ tự xuất hiện lần đầu, có thể quay lại slide trước. Phụ lục tách cuối.
- Với tiết >=40 phút và <=10 slide chính sử dụng, `compact_plan_reason` và `compact_plan_approval` ghi lý do cụ thể + biên nhận giáo viên đồng ý ngoại lệ. Không tự tuyên bố đồng ý.
- FINAL: `actual_slide_count` khớp storyboard cuối, `deck_sha256` của PPTX cuối. Dùng `expert_contract.py validate dossier.json --deck lesson.pptx` để đối chiếu hash và số slide thực. Cập nhật plan nếu phát sinh slide sau sản xuất; giữ plan cũ trong evidence.

Depth/Pacing gate: CUR-05 PLAN kiểm tra kế hoạch theo thời lượng và slide; SUB-04 PLAN kiểm tra ma trận chiều sâu/nguồn/mức độ; CUR-06 FINAL kiểm tra actual vs planned và khả năng dạy, rehearsal, không hụt/nhồi. Validator chỉ kiểm tra cấu trúc, không xác thực phương pháp giáo dục hoặc phê duyệt; reviewer xem trực tiếp lesson notes/slide, thực hiện walkthrough và ghi giả định. Không tự chấm PASS khi không có evidence.

## 4. Khóa tiết — v0.5.2
Đọc [period-closure.md](period-closure.md). Lập closure cho từng period, chừa khoảng 3–5 phút nằm trong activity minutes đã tính, không ngoài tổng tiết. Beat kinds bổ sung SYNTHESIS/EXIT_CHECK/NEXT_ACTION (theo thứ tự ở cuối period), summary slide riêng với key points bao phủ CORE đã học, exit check và nối tiết kế/final action. Không giảng kiến thức mới sau khóa tiết. Không dùng tổng kết cuối bài thay cho từng tiết.
