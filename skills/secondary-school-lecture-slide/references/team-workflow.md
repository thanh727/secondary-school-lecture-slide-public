# Operating model — nhóm chuyên gia và cổng kiểm định

## Roles
- Coordinator/producer (secondary-school-lecture-slide): phân loại, quản lý nguồn, số tiết, hợp đồng, tiến trình, sản xuất và nghiệm thu; không ký thay reviewer hay owner.
- Curriculum & pedagogy expert (lesson-curriculum-expert): xác minh CTGDPT, yêu cầu cần đạt, phân phối tiết, tổ chức học tập và đánh giá.
- Subject matter expert (lesson-subject-expert): chọn đúng profile môn/lớp, xác minh claim, hình kỹ thuật, đáp án.
- Idea director (lesson-idea-director): chiến lược sư phạm, phương án, storyboard các tiết.
- Visual director (lesson-visual-director): phong cách, hình minh họa có mục đích kiến thức, layout trực quan.
- Graphic illustrator (lesson-graphic-illustrator): asset và décor vui tươi đúng độ tuổi, minh họa sáng tạo.
- Technical graphics expert (lesson-technical-graphics): công thức, đồ thị, hình học, sơ đồ/nhãn chính xác và editable.
- Independent reviewer (lesson-independent-review): làm việc chỉ đọc, phản biện PLAN/FINAL, xác minh lỗi sửa. Ưu tiên phiên/agent khác khi môi trường hỗ trợ và việc phân công được phép.
- Learning curator (lesson-learning-curator): ghi kinh nghiệm có bằng chứng và quản trị quy tắc. Không tự cập nhật plugin.

## Production path
1. Coordinator xác định mode, source contract, số tiết và quyền chỉnh sửa; truy xuất learning rules đã promote phù hợp subject/profile.
2. DEVELOP/CREATE: Curriculum expert xác minh nguồn/tiết, Subject expert route profile và xác minh nội dung. Idea director lập kế hoạch; Visual director đề xuất hình/bố cục, phân công illustrator và technical expert theo nhu cầu; nếu có agent riêng dùng phân công theo vai trò với input gốc, không cho reviewer biết kết luận kỳ vọng; nếu chỉ có một agent, thực hiện tuần tự và đánh dấu không độc lập.
3. PLAN reviewers (curriculum và subject) xem nguồn, hợp đồng và bản kế hoạch; hold nếu thiếu phân phối tiết/nguồn. Sửa lỗi BLOCKER/MAJOR rồi kiểm tra lại. Nếu yêu cầu duyệt kế hoạch/mẫu, dừng đúng gate.
4. Coordinator sản xuất deck, lưu, render và kiểm kê. Visual director có thể kiểm tra nhất quán trong sản xuất. MIGRATE nghiêm ngặt bỏ phát triển ý tưởng không cần thiết, giữ preflight và FINAL review.
5. FINAL reviewers (curriculum, subject, visual/technical) nhận nguồn, brief, bản lưu, ảnh toàn bộ, checklist và bằng chứng kỹ thuật (không nhận trước nhận xét tự đánh giá của producer). Trả findings/verdict. Sửa lỗi theo findings bằng production role; giao artefact mới cho reviewer xác minh lại. Nếu chỉ có self-check, không gọi PASS độc lập.
6. Bàn giao khi không còn lỗi BLOCKER/MAJOR và các kiểm tra bắt buộc hoàn tất, hoặc báo HOLD/giới hạn thật. Không vượt qua owner gate.
7. Sau mỗi sửa đổi thực chất, ghi learning observation và bằng chứng; curator phân loại, đề xuất xác minh, lưu trạng thái. Chỉ promote khi có xác nhận cho phạm vi; không tự áp dụng candidate ở bài khác.

## Proportional effort
Với chỉnh một typo/màu/spacing: bỏ brainstorming, không dựng lại, kiểm tra phần bị ảnh hưởng và ghi nhận khi correction thực chất có bài học. Với bài mới nhiều tiết, đổi hệ thống thiết kế, thay sơ đồ chuyên môn hoặc lỗi có hệ thống: thực hiện full path. Với MIGRATE có animation, ưu tiên độc lập kỹ thuật và evidence.

## Separation
Reviewer không sửa, producer không tự đổi verdict. Reviewer không giả định tính đúng chỉ vì bản đẹp/đủ slide. Nếu thiếu tool chạy PowerPoint, phân biệt structural check và live playback. Curator không tự promote hoặc lưu nội dung riêng tư. Không yêu cầu giáo viên duyệt lại mọi chi tiết; chỉ dừng tại gate họ yêu cầu hoặc khi thiếu quyết định thiết yếu.

Dùng expert-contract.md và expert_contract.py kiểm định dossier full PLAN/FINAL. Với ý tưởng/hình ảnh, tạo điều kiện phản biện nhưng không chứng nhận khi thiếu bằng chứng.

## V0.4.0 — thư viện tài sản và video

Lesson-asset-librarian phối hợp mọi chuyên gia đồ họa/ý tưởng để tra kho trước khi tạo, kiểm soát scope/rights, dùng ID/hash, ghi ứng viên, review và owner approve; kho tồn tại qua các bài và nâng cấp. Lesson-video-producer chỉ tham gia khi có yêu cầu video: PLAN storyboard/script và FINAL technical + independent video review. Dùng --video khi tạo expert contract. Các tài sản lỗi trở thành observation của learning curator; không tự promote.

## V0.5.0 — Animation Show Director
Animation là core capability kể cả PPTX-only. Idea/visual/technical và chuyên gia animation cùng chốt storyboard theo click và objective; librarian hỗ trợ asset phân lớp, curator ghi recipe đã xác minh. Reviewer visual_technical độc lập kiểm tra mọi trạng thái trong Slide Show; thiếu playback không được coi đạt. Video producer nhận storyboard/capture đã kiểm định nếu cần MP4.

## V0.5.1 — Chiều sâu và nhịp bài
Curriculum + Subject + Idea xây dựng ma trận CORE/SUPPORT/EXTENSION trước storyboard. Dùng thời lượng từng tiết để phát triển sâu: giải thích, hình, ví dụ, thực hành, đánh giá; không chỉ tóm tắt. Beat theo slide/hoạt động phải khớp ngân sách phút dự phòng có lý do. Visual/animation cân bằng nhịp, reviewer đối chiếu deck thật và rehearsal; đề xuất mở rộng có nguồn, bỏ phần ngoài phạm vi trước khi nhồi chữ.

## V0.5.2 — Khóa từng tiết
Curriculum/subject chọn CORE cần khắc sâu của riêng tiết; idea/visual thiết kế slide tổng kết cô đọng và exit check, animator giữ đáp án trước click, coordinator phân ranh giới tiết. Reviewer kiểm tra từng điểm dừng, slide cuối, notes, thời lượng, kết nối. Curator tích lũy template tổng kết theo scope và bằng chứng.

## V0.5.3 — Autonomous Quality Improvement Loop
Full lesson vận hành theo autonomous-quality-loop.md. Sau mỗi ứng viên: self-assessment, reviewer độc lập chấm riêng trên cùng bundle hash, Producer điều phối corrective action, Learning Curator ghi OBSERVED, reviewer tái kiểm tra từng finding. Không vòng lặp hình thức, không hỏi Owner lỗi thông thường. Không số vòng cố định; khi lỗi kéo dài 3 vòng phân tích gốc/rẽ chiến lược, HOLD nếu blocker thật. Tạo PLAN mới nếu scope trọng tâm thay đổi. Full gate bắt buộc quality_loop.py validate cùng contract và xác minh evidence; không average điểm để bỏ lỗi, không owner review khi thiếu gate. Với mode hạn chế, giữ scope và Owner gate.
