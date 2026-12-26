# Hợp đồng năng lực và hồ sơ chuyên gia

Áp dụng đầy đủ cho CREATE/DEVELOP hoặc OPTIMIZE lớn. Với MIGRATE và chỉnh sửa nhỏ, chỉ áp tiêu chí phù hợp rủi ro; không tuyên bố kiểm tra chương trình nếu chỉ đổi giao diện. Đọc [căn cứ giáo dục Việt Nam](vietnam-education-basis.md), [expert-standards.json](expert-standards.json); mỗi role skill định nghĩa phương pháp, giới hạn và bàn giao.

- Chọn profile môn: `python scripts/expert_contract.py route --subject "Công nghệ" --grade 6`.
- Tạo dossier: `python scripts/expert_contract.py template --subject "Công nghệ" --grade 6 --stage PLAN`. Điền bằng chứng thực, lưu ngoài cache. Kiểm tra `python scripts/expert_contract.py validate dossier.json`.
- PLAN kiểm tra đúng chương trình môn, SGK, phân phối tiết, mục tiêu/hoạt động/đánh giá, tiêu chí PLAN và hai review lane curriculum/subject. FINAL kiểm tra thêm toàn bộ tiêu chí FINAL, profile môn, lane visual/technical, QA thực tế.
- Nguồn gồm ID, kind, reference, locator, checked_on, verified. Chương trình tổng thể không thay thế chương trình môn; số tiết cần nguồn school_plan hoặc teacher_confirmation; khi có đánh giá chính thức, truy xuất quy định hiện hành.
- Mục tiêu có ID, statement, source_id, locator. Tiết có number, minutes, activities, assessed_objective_ids; tổng thời gian hoạt động không vượt thời lượng. Hoạt động gắn objective_ids, kể cả chuyển tiếp nếu thích hợp.
- Check mỗi mã tiêu chí phải có role, result PASS/FAIL/UNVERIFIED, evidence. Thiếu bằng chứng → HOLD. Finding BLOCKER/MAJOR chưa đóng → REVISE; đóng finding phải có resolution_evidence.
- Review có stage, lane, actor_id, independence, verdict, evidence. Producer không phải reviewer độc lập; các lane của cùng stage có reviewer riêng. Nếu chỉ có self-review, không đạt gate độc lập; có thể bàn giao draft với giới hạn, không gán PASS độc lập.
- Kết quả STRUCTURALLY_COMPLETE xác nhận hồ sơ có cấu trúc/bằng chứng khai báo, không chứng minh bằng chứng đúng, tính độc lập thực, chất lượng sư phạm hay live playback. Người thực hiện phải kiểm tra thực tế; chỉ giáo viên/Owner phê duyệt.

Chuẩn nội bộ lấy cảm hứng từ các chức năng chuyên môn phù hợp CTGDPT và TT 30/2026; không chứng nhận hạng nghề, bằng cấp hay tư cách chuyên gia con người.

V0.4.0: LIB-01/02 áp dụng cho full contract. Nếu video được yêu cầu, dùng `template --video ...` (video_requested=true); bổ sung VID-01/02 và lane FINAL/video độc lập. Không có video_requested thì không bắt buộc video. Việc khai báo phải khớp phạm vi thật; validator không biết yêu cầu ngoài hồ sơ.

V0.4.1 bổ sung VIS-03 (PLAN: visual storyboard theo mục tiêu/cơ hội minh họa, tìm/tra/vẽ có nguồn; ngoại lệ chữ) và VIS-04 (FINAL: audit slide render, xử lý REVISION, lý do TEXT-JUSTIFIED). Xem visual-first.md. Dossier cũ phải cập nhật bằng chứng thật để dùng chuẩn mới.

V0.5.0 bổ sung ANIM-01 (PLAN), ANIM-02/03 (FINAL) cho full contract, độc lập với video_requested; slide tĩnh có lý do theo brief. Lane FINAL visual_technical phải có bằng chứng phản biện native animation/slide tĩnh. Chưa chạy PowerPoint playback cho slide animated thì không PASS.

V0.5.1: đọc lesson-depth-and-pacing.md. Full dossier yêu cầu knowledge_items (CORE/SUPPORT/EXTENSION có source/locator/mục tiêu/teaching_intent), planned_slide_count, appendix_slides, reserve_minutes và reason, activity beats với slide/purpose/kind/seconds/knowledge_ids. Tổng beat seconds bằng activity minutes*60, activity+reserve bằng duration tiết. Tiết >=40 phút <=10 slide phải có compact_plan_reason và compact_plan_approval từ giáo viên. FINAL yêu cầu actual_slide_count và deck_sha256, đối chiếu tệp thật bằng --deck. CUR-05, SUB-04, CUR-06 là tiêu chí thực chất; kiểm tra cấu trúc không thay phản biện chuyên môn, không ghi evidence giả.

V0.5.2: đọc period-closure.md. Mỗi period có closure {summary_slides, key_points[{knowledge_ids,takeaway}], check{question,expected_response,objective_ids}, next_action,next_period}; next_period=N+1, hoặc null ở tiết cuối. Timed beats SYNTHESIS/EXIT_CHECK/NEXT_ACTION theo thứ tự cuối tiết; không đưa kiến thức mới sau khóa. Summary slide riêng, bao phủ CORE thực học trong tiết; exit check khớp mục tiêu đánh giá. CUR-07/08 yêu cầu PLAN/FINAL evidence thật; validator kiểm tra cấu trúc, không thay reviewer nội dung và playback.

V0.5.3: full dossier PLAN/FINAL là input mỗi revision của quality_loop.py. Đọc autonomous-quality-loop.md: audit cả chuỗi round, artifact SHA, scorecards từng criterion, findings/actions/resolutions, learning ref, root cause, accepted PLAN link. Không coi dossier STRUCTURALLY_COMPLETE là đủ OWNER_REVIEW_PENDING; chạy quality_loop.py validate quality-loop.json và chứng minh bằng chứng/độc lập thực. Dossier cũ vẫn đọc được để kiểm tra cấu trúc nhưng không bàn giao theo gate mới khi chưa có history thật.
