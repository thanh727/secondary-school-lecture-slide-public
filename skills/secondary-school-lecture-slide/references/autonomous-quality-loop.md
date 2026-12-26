# Autonomous Quality Improvement Loop — v0.5.3

**Chuẩn điều hành mặc định của studio cho CREATE/DEVELOP/OPTIMIZE lớn.** Không gửi bản nháp chỉ để hỏi Owner cách xử lý lỗi thông thường mà chuyên gia có thể tự giải quyết. Với REVIEW-only, MIGRATE bảo toàn nguyên trạng, sửa nhỏ hoặc yêu cầu duyệt từng mốc, tôn trọng phạm vi và cổng duyệt được giao; thực hiện vòng kiểm tra tương xứng, không mở rộng nội dung hoặc tự ý sửa. Đây là quy trình agent-driven có công cụ audit, không phải daemon tự gọi model/chuyên gia hay tự sửa PPTX.

## 1. Ownership

Giữ 12 chuyên gia và tiêu chuẩn trong expert-standards.json. Production Director phân công chuyên gia có chuyên môn THCS theo scope, điều phối, bảo toàn nguồn và phiên bản. Mỗi chuyên gia tự kiểm tra tiêu chí của mình; Producer tổng hợp scorecard (có thể tự kiểm tra bằng chứng của role review, không ký thay reviewer). Independent Educational Review Board review riêng trên cùng bundle; không nhận trước kết luận mong muốn/điểm tự đánh giá. Khi môi trường hỗ trợ và được phép, dùng agent/phiên khác cho lane review. Nếu không có độc lập thật, HOLD, không giả chia vai. Register **mọi actor đã tham gia sản xuất** (cả illustrator, author, sửa PPTX/script) để người sản xuất không được ký review.

Không tự coi vai trò AI là người có bằng cấp/chứng chỉ. Không xin Owner duyệt thiết kế thông thường khi đã giao quyền. Cổng Owner bắt buộc vẫn giữ: thiếu nguồn/số tiết/permission, nhận diện cá nhân, script/voice/asset approval khi yêu cầu, hành động ngoài scope, quyền chạy macro, model download, chi phí, hoặc mốc duyệt do giáo viên chỉ định. Hỏi đúng quyết định thiết yếu, tiếp tục phần không phụ thuộc. Không giả approval để vượt cổng.

## 2. Vòng lặp ở PLAN và FINAL

1. Lưu ứng viên mới và material evidence, không ghi đè bản trước. PLAN là storyboard/knowledge map/timed plan; FINAL là PPTX lưu, render, asset manifest, animation playback evidence, notes, rehearsal; nếu video yêu cầu, video/script/report/SRT/audio đúng bản. Hash từng artifact và contract snapshot. Các ảnh/notes/clip liên quan phải được kiểm kê trong manifest và hash riêng khi cần.
2. Production roles lập self-assessment cho tất cả criterion ID của expert contract, gồm kỳ vọng, evidence thật, điểm 0–4; reviewer lane độc lập nhận cùng bundle, tự xem/chấm **trước khi** nhận score tự đánh giá. Lưu hai bảng, không lấy trung bình.
3. Reviewer nêu finding có ID ổn định, criterion, severity, required, slide/tiết/vị trí, evidence, trạng thái cần đạt và action. Lỗi không đạt chuẩn (kể cả MINOR) là required; BLOCKER/MAJOR luôn required. Optional SUGGESTION/MINOR chỉ khi tiêu chuẩn đã đạt, có thể không triển khai với lý do và independent disposition.
4. Producer tự phân công specialist sửa đúng thẩm quyền. Lưu candidate tiếp, ghi trước/sau, delta, hash và test hồi quy. Không ghi đè lịch sử. Learning Curator ghi ngay sau sửa thực chất, liên kết observation ID; nếu chỉ bổ sung evidence (không sửa artefact), nói rõ EVIDENCE_ONLY và tạo contract/evidence snapshot mới, không gọi là sửa nội dung.
5. Reviewer kiểm tra issue đã được sửa trên **bundle mới**, xác nhận từng finding RESOLVED. Cả self và independent score của criterion phải đạt 4. Chưa đạt giữ OPEN; regression dùng ID mới, dẫn ID cũ trong evidence. Không xóa finding, hạ required, tự đổi verdict, giả learning record, dùng render/OOXML thay playback. Optional DEFERRED chỉ khi đạt chuẩn, reviewer giải trình.
6. Lặp đến khi mọi tiêu chí đạt. Không cứng số vòng, không sửa lặp vô ích. Nếu finding kéo dài 3 vòng trong scope chưa đóng, dẫn root cause + phương án khác + bằng chứng (ngưỡng điều phối nội bộ, không phải dừng cứng sau 3 vòng). Nếu chiến lược mới không giải quyết được, giữ trạng thái thật; dừng có lý do khi thiếu nguồn, quyết định Owner, kỹ thuật hoặc ngân sách được phép. Không tự giảm chuẩn, tăng chi phí, thay plugin production hay tự promote để qua.
7. PLAN PASS cho phép sản xuất FINAL (trừ gate Owner thật). Nếu thay đổi CORE, nguồn chương trình/SGK, mục tiêu hoặc số tiết/phân bổ mục tiêu, tạo PLAN mới và review độc lập trước FINAL. Refinement layout/timing nhỏ dùng FINAL review; hạch toán thời lượng và slide thật. FINAL liên kết PLAN PASS gần nhất.
8. Chỉ gửi ứng viên Owner duyệt chất lượng khi FINAL đạt; gửi báo cáo nếu HOLD thật/cổng Owner thiết yếu. Sau Owner review, phản hồi thành vòng mới nếu cần, giữ lịch sử approval. Không tự duyệt thay Owner.

## 3. Quality scorecard

Dùng criterion ID từ expert_contract.py (cộng tiêu chí môn, video khi requested), không tạo bộ điểm thay chuẩn. Điểm nội bộ:
- 0: không có sản phẩm/bằng chứng (HOLD);
- 1: không đạt;
- 2: đạt một phần, sửa đáng kể;
- 3: gần đạt, còn phải cải tiến;
- 4: đáp ứng đầy đủ tiêu chí có bằng chứng.

Mỗi score có criterion ID, role, actor ID, score và evidence cụ thể. 1–3 là REVISE (phải có required finding); 0 là HOLD và cũng ghi finding. Không điểm trung bình bù gate. FINAL kiểm tra nguồn/slide/notes, đúng scope, depth, pacing, visual-first, asset rights, animation/playback, period closure, video nếu yêu cầu, technical/editability, reviewer và learning. Lane PLAN curriculum: điều phối, sư phạm, ý tưởng, visual/asset/animation/video plan; PLAN subject: subject. FINAL curriculum: điều phối, sư phạm/idea/review/learning; FINAL subject: subject/profile môn; FINAL visual_technical: visual/illustrator/technical/assets/animation; FINAL video: video. Các lane phối hợp kiểm chứng; score chỉ là bằng chứng khai báo, không chứng minh người thực hiện có năng lực thật.

## 4. Audit tool dùng thật

Lưu ledger/snapshot ở workspace riêng (không cache, không commit tài sản cá nhân). Tool scripts/quality_loop.py dùng stdlib Python 3.11+ và expert_contract.py. Hợp đồng hiện có vẫn phải kiểm định, nhưng STRUCTURALLY_COMPLETE chỉ là dossier đơn lẻ, **không** phải gate bàn giao. Với full workflow, bắt buộc chạy quality_loop.py validate.

Ví dụ lệnh (thay đường dẫn skill thực và tạo hồ sơ thật):

    python /path/to/skills/secondary-school-lecture-slide/scripts/quality_loop.py template --subject "Công nghệ 6" --grade 6 --video > quality-loop.json
    # điền case_id và production_actors (tất cả ID thật tham gia sản xuất)
    python /path/to/skills/secondary-school-lecture-slide/scripts/quality_loop.py round-template quality-loop.json --stage PLAN > round-R0.json
    python /path/to/skills/secondary-school-lecture-slide/scripts/quality_loop.py fingerprint plan-R0.md
    python /path/to/skills/secondary-school-lecture-slide/scripts/quality_loop.py bundle round-R0.json --base /path/to/project
    # Điền artifact refs, contract, scorecards và findings theo schema.
    python /path/to/skills/secondary-school-lecture-slide/scripts/quality_loop.py append quality-loop.json round-R0.json
    python /path/to/skills/secondary-school-lecture-slide/scripts/quality_loop.py validate quality-loop.json

Append sử dụng lock và cập nhật JSON atomic, không sửa round trước. Round có primary candidate/contract snapshot hợp lệ nhưng còn thiếu bằng chứng có thể append HOLD rồi bổ sung bằng round mới. File snapshot mất/sai hash thì chặn append/validate: phục hồi đúng bản, không sửa hash lịch sử. Append thành công không có nghĩa gate PASS; đọc status. Round-template đọc ledger hiện tại.

Chỉ dùng --video nếu thực tế yêu cầu video. Mỗi round:
- round_id,stage,previous_round_sha256,plan_round_id,revision_note do template cung cấp (điền note, FINAL điền ID PLAN PASS gần nhất). Hash chain kiểm tra record trước không đổi ngoài ý muốn. Không phải chữ ký số/chống sửa đối kháng, không chứng minh ai đã review. Append-only theo quy ước; không chỉnh round cũ để sửa score.
- artifacts: [{id,path,sha256}], path tương đối theo thư mục ledger (hoặc absolute local); snapshot thực, hash đúng. PLAN cần plan; FINAL cần deck (.pptx), render_manifest, asset_manifest, animation_evidence (slide tĩnh có lý do và/hoặc playback thật). FINAL nếu video_requested cần video (.mp4), video_script, video_report, video_captions, video_audio. Thêm evidence file quan trọng nếu được phép; manifest liệt kê hash tài nguyên. Tool kiểm file đăng ký, không kiểm file bên trong manifest hoặc chức năng media.
- contract: {path,sha256} full expert dossier đúng stage/version. FINAL validator đối chiếu deck/hash/count và PLAN review receipt; CORE/phạm vi thay đổi cần PLAN mới.
- self_assessment và independent_assessment: {bundle_sha256,items:[{id,role,actor_id,score,evidence}]}. Bundle hash gồm ID/hash tất cả artifact; dùng bundle CLI. Independent actor phải là đúng current-stage lane trong contract, khác mọi production actor.
- findings: chỉ finding mới, ID unique; {id,criterion_id,severity,required,location,evidence,expected,action}. Giữ cùng ID qua vòng, không tạo lại để bỏ vấn đề cũ. Dossier phản ánh open required finding trong scope.
- actions: {finding_id,actor_id,kind:SUBSTANTIVE|EVIDENCE_ONLY,before,after,evidence,learning_ref}. SUBSTANTIVE cần bundle thay đổi và learning observation thật (ID/locator); EVIDENCE_ONLY cần contract hoặc bundle snapshot mới, ghi evidence thay đổi. Chỉ finding mở ở round trước; sửa một phần vẫn record, không tự đóng.
- resolutions: {finding_id,actor_id,bundle_sha256,status:RESOLVED|DEFERRED,evidence,reason}. RESOLVED cần action, cả hai điểm 4 và đúng reviewer. DEFERRED chỉ optional và tiêu chí đạt, lý do cụ thể (có thể cùng round phát hiện); dossier giữ optional OPEN nếu chưa sửa, ledger ghi disposition DEFERRED. Không đẩy lỗi bắt buộc thành optional.
- recovery: [{finding_id,root_cause,alternative_strategy,evidence}] khi lỗi tồn tại từ 3 vòng; ghi nguyên nhân và bước khác biệt, không ghi cho đủ hồ sơ.
- halt: null mặc định, hoặc {kind:MISSING_SOURCE|OWNER_DECISION|TECHNICAL_BLOCKER|RESOURCE_LIMIT,reason,evidence,next_action}. HOLD không phải Owner-ready; tiếp tục phần độc lập.

Validate trả:
- CONTINUE: PLAN đạt cấu trúc, chuyển FINAL (tôn trọng Owner gate).
- REVISE: còn tiêu chí/finding cần sửa.
- HOLD: thiếu/mâu thuẫn evidence, độc lập, scope hoặc blocker; không đóng finding trên round invalid.
- OWNER_REVIEW_PENDING: FINAL qua PLAN/FINAL, dossier structural complete, mọi tiêu chí 4 ở cả hai bảng, required finding đóng độc lập và optional có disposition; **chỉ gate audit cấu trúc**. Producer phải xác minh evidence thật và approval bên ngoài trước khi dùng trạng thái này trong bàn giao. Không nghĩa Owner đã duyệt.

Tool không tự chấm bài, tự phát hiện lỗi nghệ thuật, tự spawn agent, tự sửa slideshow, tự xác thực tác giả/approval hoặc tự huấn luyện model. Thiếu PowerPoint actual playback với slide animated thì HOLD; synthetic test chỉ test cơ chế, không tuyên bố sản phẩm lớp học đạt.
