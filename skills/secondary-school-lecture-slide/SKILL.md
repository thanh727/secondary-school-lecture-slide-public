---
name: secondary-school-lecture-slide
description: Develop curriculum-aligned editable PowerPoint lessons and reusable teaching templates for secondary-school classrooms, especially Vietnamese THCS. Use for lesson development across prescribed teaching periods, original educational illustrations, classroom projection, activities, teacher identity, strict PPTX migration, redesign, optimization and quality review.
---

# Thiết kế và phát triển bài giảng số THCS

Ưu tiên chính xác kiến thức, hiệu quả sư phạm, khả năng quan sát trong lớp học, khả năng chỉnh sửa, rồi thẩm mỹ. Dùng ngôn ngữ và thuật ngữ theo nguồn của giáo viên. Đọc skill trình chiếu bắt buộc của môi trường trước khi thao tác PPTX.

## 0. Điều phối chuyên gia và học liên tục

Đọc [team-workflow.md](references/team-workflow.md), [expert-contract.md](references/expert-contract.md) và [cơ sở giáo dục Việt Nam](references/vietnam-education-basis.md). Chuẩn năng lực của từng chuyên gia nằm trong skill tương ứng và [expert-standards.json](references/expert-standards.json). Không coi các vai trò AI là con người có chứng chỉ/hạng nghề nghiệp. Với bài mới hoặc thay đổi nội dung lớn, xác minh chương trình môn/lớp và nguồn, phân công lesson-curriculum-expert, lesson-subject-expert đúng profile, lesson-idea-director, lesson-visual-director, lesson-graphic-illustrator, lesson-technical-graphics, lesson-independent-review và lesson-learning-curator, lesson-asset-librarian, lesson-animation-director và (khi yêu cầu video) lesson-video-producer theo nhu cầu thực tế. Đồ họa sáng tạo và kỹ thuật là hai năng lực khác nhau; chọn phong cách sinh động, dễ thương vừa phải phù hợp tuổi 11–15, nhưng không che nội dung hoặc làm sai công thức. Với bài mới/OPTIMIZE lớn, dùng script expert_contract.py tạo và kiểm định hồ sơ bằng chứng PLAN/FINAL. HOLD khi thiếu chương trình môn, SGK, phân phối số tiết xác nhận hoặc phản biện độc lập bắt buộc; chỉ bàn giao bản nháp có điều kiện. Không tự xác nhận chuẩn nghề nghiệp hoặc chất lượng thực tế dựa trên kết quả kiểm định cấu trúc. Người sản xuất không tự ký phản biện độc lập. Nếu môi trường hỗ trợ và được phép, phản biện dùng phiên/agent riêng chỉ đọc artefact và nguồn; nếu không, thực hiện self-check và báo độc lập chưa xác minh.

**Autonomous Quality Improvement Loop (v0.5.3)**: đọc [autonomous-quality-loop.md](references/autonomous-quality-loop.md) bắt buộc cho full lesson. Tạo ledger và snapshot PLAN/FINAL, self-assessment + independent scorecard 0–4 theo mọi criterion, artifact hash, findings giữ ID, action/evidence/learning_ref, independent closure và root-cause khi lỗi kéo dài. Tự điều phối sửa và phản biện lại đến khi tiêu chuẩn đều đạt; không gửi draft lỗi thông thường cho Owner. Dùng quality_loop.py validate và xác minh bằng chứng thật trước OWNER_REVIEW_PENDING. STRUCTURALLY_COMPLETE của một dossier không đủ. Không tự sửa plugin, tự giả approval, hoặc vượt gate Owner thiết yếu. Với lỗi không thể giải quyết báo HOLD có nguyên nhân/next action.

Thực hiện PLAN review trước sản xuất và FINAL review sau render. Sửa lỗi có bằng chứng và kiểm tra lại. Với chỉnh sửa nhỏ, thu gọn công việc theo rủi ro, không tạo thêm gate không cần thiết. Tuân thủ mốc duyệt của giáo viên.

Trước bài mới, đọc quy tắc đã phê duyệt, đúng phạm vi môn/giáo viên từ learning ledger bền vững. Sau mỗi lần sửa thực chất, dùng lesson-learning-curator ghi nhận bài học có căn cứ. Không tự promote quy tắc chưa được duyệt, không tự thay đổi mã nguồn plugin, không đưa thông tin cá nhân vào ledger.

## 1. Chọn chế độ

- **DEVELOP** (mặc định khi phát triển bài giảng từ giáo trình hoặc PPTX tham khảo): lập kế hoạch và xây dựng đủ số tiết, phát triển nội dung và hoạt động, thiết kế lại hình minh họa; không cố định số slide.
- **CREATE**: biên soạn bài mới từ nguồn đã xác định; áp dụng cùng nguyên tắc phân phối tiết.
- **TEMPLATE**: xây dựng theme, Slide Master và layout tái sử dụng.
- **MIGRATE**: chuyển sang mẫu mới mà giữ nguyên số lượng, thứ tự, nội dung slide, tài nguyên và chức năng tương tác; chỉnh trên bản sao.
- **REDESIGN**: đổi bố cục/hình thức, mặc định giữ phạm vi kiến thức và thứ tự; nếu chỉ đổi giao diện thì giữ số slide. Tổ chức lại nếu được giao.
- **OPTIMIZE**: cải thiện phương pháp trình bày và học tập trong phạm vi giáo viên cho phép.
- **PERSONALIZE**: áp dụng nhận diện đã phê duyệt.
- **REVIEW**: kiểm định và đề xuất, không sửa trừ khi được yêu cầu.

Nếu câu chữ mâu thuẫn (ví dụ giữ nguyên tuyệt đối nhưng phát triển thêm tiết), xác nhận ranh giới trước khi thay đổi. Không hỏi lại điều đã có trong nguồn.

## 2. Khảo sát và lập kế hoạch

Đọc giáo trình, SGK, kế hoạch bài dạy, phân phối chương trình, bài PPTX tham khảo; xem ảnh chiếu đại diện nếu có. Xác định môn, lớp, chủ đề, mục tiêu và **tổng số tiết được quy định**. Kiểm kê các nội dung, công thức, hình ảnh chuyên môn, dữ kiện và hoạt động cần giữ.

Trong DEVELOP/CREATE, đọc [lesson-development.md](references/lesson-development.md). Lập bản đồ nguồn → mục tiêu → nội dung → tiết → hoạt động → slide. Bao phủ toàn bộ số tiết, không tự suy diễn số tiết nếu nguồn thiếu. Hỏi giáo viên khi không thể xác định. Dùng thời lượng mỗi tiết được cung cấp; nếu thiếu, ghi rõ giả định trước khi xây dựng thời lượng. Phân bố hợp lý theo kiến thức và hoạt động, không ép số slide cố định. Ưu tiên một PPTX có section/ranh giới rõ ràng theo từng tiết, hoặc tách file khi được yêu cầu.

**Phát triển chiều sâu tương xứng thời lượng:** đọc [lesson-depth-and-pacing.md](references/lesson-depth-and-pacing.md). Với tiết 45 phút thiên về hình thành kiến thức, lấy khoảng 20–30 slide thực có mục đích làm mốc lập kế hoạch, mở rộng giải thích, hình/so sánh, ví dụ/hiểu lầm, thực hành, hỏi đáp và củng cố phù hợp nguồn, không chỉ tóm tắt 9–10 slide. Với tiết >=40 phút sử dụng <=10 slide, cần lý do cụ thể và phê duyệt ngoại lệ của giáo viên. Không đếm slide giả/backup, không ép tỷ lệ cứng, không nhồi kiến thức quá lớp. Lập knowledge map CORE/SUPPORT/EXTENSION và timed beats từng hoạt động (giây, slide, mục tiêu, nguồn, thời gian học sinh), thời gian dự phòng để tổng khớp toàn tiết. Bao phủ kiến thức bắt buộc trước mở rộng; độ sâu phụ thuộc số tiết, môn, mục tiêu và lớp. FINAL kiểm tra số slide thật, hash, storyboard và rehearsal bằng evidence, không chỉ số slide. Dùng expert_contract.py validate dossier.json --deck lesson.pptx.

Mỗi tiết có mục tiêu, tiến trình, hoạt động quan sát/thảo luận/luyện tập phù hợp, củng cố và liên kết với tiết tiếp theo. **Tổng kết từng tiết là bắt buộc cho bài phát triển đầy đủ**, kể cả bài nhiều tiết: đọc [period-closure.md](references/period-closure.md). Dành khoảng 3–5 phút cuối trong ngân sách tiết, slide riêng cô đọng ý CORE đã học, exit check có đáp án và hành động nối sang tiết kế/chốt bài; đánh dấu rõ ranh giới tiết và không giảng nội dung mới sau khóa tiết. CUR-07/08, closure cùng timed beats SYNTHESIS/EXIT_CHECK/NEXT_ACTION. Không thay tổng kết từng tiết bằng một tổng kết cuối cả bài. Không bắt buộc cùng một bố cục sư phạm cho mọi môn. Không tự tạo dữ kiện, công thức hoặc trích dẫn không kiểm chứng.

## 3. Thiết kế trực quan và học liệu

Đọc [classroom-design.md](references/classroom-design.md) trước khi chọn theme. Mẫu mới mặc định 16:9, bài MIGRATE giữ tỷ lệ gốc nếu không có yêu cầu khác. Ưu tiên chữ tiếng Việt lớn, tương phản, vùng an toàn, bố cục phân cấp rõ, hình ảnh đủ diện tích, không trang trí dư thừa. Mỗi slide có một trọng tâm hoặc nhiệm vụ học tập. Cho phép mascot, icon, khung thân thiện, màu nhấn và chi tiết trang trí áp dụng theo hệ thống, không lấn vùng kiến thức. Chuyển công thức, sơ đồ và hình kỹ thuật sang lesson-technical-graphics khi cần; chuyển minh họa/decorate item sang lesson-graphic-illustrator.

**Visual-first là mặc định với bài phát triển mới hoặc cải tiến nội dung.** Đọc [visual-first.md](references/visual-first.md): bám SGK về kiến thức, không giới hạn ở nguyên văn/hình có sẵn trong SGK. Ưu tiên hình thật, sơ đồ, so sánh, quy trình, đồ thị và ví dụ trực quan có giá trị dạy học; tìm ngoài SGK có nguồn/quyền hoặc tự vẽ, tra kho trước khi tạo. Kết hợp hình có diện tích đủ quan sát với từ khóa/ngữ liệu cần thiết; chuyển lời dẫn dài sang notes, không bỏ kiến thức. Storyboard PLAN và audit từng slide FINAL; lý do rõ cho slide chủ yếu chữ, không tính décor là hình kiến thức. Không áp phần trăm ảnh cứng; giữ hợp đồng MIGRATE.

**Rà ảnh theo lời thoại và nhiệm vụ.** Khi tạo hoặc sửa minh họa, ghi chính xác vật, thao tác và điều kiện học sinh phải nhìn thấy trên slide. Giữ kín kết quả cần để học sinh tự suy luận. Phân biệt cảnh tình huống, diễn tập và hình dạy thao tác. Đối chiếu khung chiếu cuối theo [quy trình rà minh họa](references/visual-first.md), kể cả chỉnh ảnh phạm vi hẹp.

**Hình ảnh gốc thường là tham khảo minh họa, không phải tài sản buộc giữ trong DEVELOP.** Đọc [illustration-policy.md](references/illustration-policy.md). Được vẽ lại hoặc thay bằng minh họa chính xác hơn, đẹp hơn, dễ quan sát hơn; có thể phát triển sơ đồ từng bước, so sánh, tình huống, infographic, nhân vật. Giữ trực tiếp hoặc đối chiếu đặc biệt hình ảnh là chứng cứ, tư liệu, đối tượng bài tập hoặc được yêu cầu giữ. Không làm giả dữ kiện để đạt thẩm mỹ; không thay hình chuyên môn bằng hình AI tương tự nhưng sai. Ưu tiên đối tượng PPTX chỉnh sửa được; hình minh họa raster được phép khi phù hợp.

Khi tạo mẫu dùng lại, ưu tiên Slide Master/theme/placeholders nếu có khả năng; chỉ tạo layout cần thiết: mở đầu, kiến thức, hình/sơ đồ lớn, so sánh, quy trình, câu hỏi, đáp án, hoạt động nhóm, tổng kết. Đọc [teacher-profile.md](references/teacher-profile.md) khi cá nhân hóa. Không áp dụng nhận diện của một giáo viên cho người khác hay tự dựng yếu tố chưa được duyệt.

### Kho tài sản dùng chung

Đọc skill lesson-asset-librarian. Bắt buộc tra kho đúng phạm vi trước khi tạo minh họa, icon, décor, diagram, template hoặc video element; ghi truy vấn và ID/hash các tài sản thực sự dùng. Không sao chép nhận diện riêng sang người khác. Chỉ nhập ứng viên mới có nguồn/quyền/phạm vi, không tự duyệt; dùng parent khi cải tiến. Kho local bền vững ngoài cache, không commit tài sản riêng. Sau bài, kiểm tra asset manifest và nối với correction/learning ledger.

### Native Animation Show (năng lực cốt lõi, khác video)

Đọc skill lesson-animation-director và [quy trình](../lesson-animation-director/references/animation-show.md). Với DEVELOP/CREATE/OPTIMIZE, lập storyboard animation từng slide ngay PLAN; ưu tiên hiệu ứng có mục đích nhận thức: reveal từng hình/nhãn/bước, emphasis, theo dõi chuyển động, câu hỏi rồi giáo viên bấm đáp án. Không mặc định chạy tự động, không nhấp nháy hay animation dư. Slide tĩnh có lý do. Dùng native PowerPoint editability, giữ riêng đối tượng để animatable; `animation_show.py` thêm Appear theo click vào slide chưa timing hoặc sinh mã VBA cho hiệu ứng nâng cao chạy trong PowerPoint nếu được phép. Trigger/Morph/motion path qua PowerPoint thực. Với MIGRATE giữ timing cũ trừ khi rõ phạm vi sửa. Rà trình chiếu trạng thái trước/sau từng click, đúng file lưu cuối; ANIM-01/02/03 trong contract. HOLD nếu thiếu playback với slide animated, không đánh PASS bằng XML, still render hoặc video.

### Video bài giảng (tùy chọn)

Khi giáo viên yêu cầu video, kích hoạt lesson-video-producer, thêm `--video` khi tạo PLAN/FINAL expert contract. Chốt PPTX, script, render và audio local; dùng APS-derived lesson_video.py hoặc APS đầy đủ nếu cần TTS/native motion. Không tự chuyển toàn bộ tiết thành video. Kiểm định kỹ thuật không thay thế nghe/xem độc lập. Không yêu cầu video gate với PPTX-only.

## 4. Chuyển đổi nguyên trạng

Khi MIGRATE hoặc cần giữ hiệu ứng, đọc [powerpoint-migration.md](references/powerpoint-migration.md). Sửa bản sao, giữ nguyên slide, text, hình ảnh chuyên môn, bảng, biểu đồ, công thức, notes, media, liên kết, action, trigger, animation và transition. Không flatten slide thành ảnh. Không tái dựng đối tượng có hiệu ứng nếu công cụ không đảm bảo quan hệ và timing. Báo giới hạn trước thay đổi có nguy cơ mất chức năng.

Nếu có Python, dùng `python scripts/pptx_inventory.py input.pptx` (đường dẫn từ thư mục skill) để kiểm kê; dùng `--compare original.pptx` cho bản chuyển đổi. Kết quả cấu trúc không chứng minh chạy đúng animation hoặc tính chính xác sư phạm.

## 5. Sản xuất và phê duyệt

1. Khảo sát nguồn; lập kế hoạch các tiết hoặc hợp đồng bảo toàn.
2. Chọn hệ thống thiết kế, thử layout đại diện (nếu yêu cầu duyệt thì gửi PPTX + ảnh preview từ đúng bản và dừng).
3. Khi được phép triển khai, phát triển toàn bộ bài giảng, từng tiết và từng slide.
4. Lưu bản cuối rồi render ảnh của chính bản đó; xem toàn bộ slide và sửa lỗi.
5. Bàn giao PPTX chỉnh sửa được; POTX chỉ khi cần mẫu, PDF khi yêu cầu; báo cáo trạng thái kiểm định.

Dùng Academic Presentation Studio hoặc công cụ tương đương nếu có; dùng ImageGen cho minh họa mới khi cần và được phép. Không coi công cụ này là phụ thuộc bắt buộc. Không tuyên bố có khả năng không được kiểm chứng.

## 6. Kiểm định và bàn giao

Đọc [quality-gates.md](references/quality-gates.md). Kiểm tra kiến thức, bao phủ đủ số tiết, mục tiêu, thời lượng, khả năng đọc, hình minh họa, bố cục, tiếng Việt, tính chỉnh sửa, khả năng mở file, media và tương tác. Với MIGRATE đối chiếu bản gốc và bản cuối.

Phân biệt ĐÃ KIỂM TRA / KIỂM TRA MỘT PHẦN / CHƯA KIỂM TRA. Kiểm tra XML và render tĩnh không thay thế kiểm tra animation trực tiếp trong Microsoft PowerPoint. Báo rõ giả định, số tiết, số slide, thay đổi và giới hạn. Không ghi đè nguồn. Không đưa thông tin học sinh hoặc tài sản cá nhân vào mẫu dùng chung.

## EDRP review receipts

New quality loops bind a local edrp-journal.json. Record exact findings, assign slide-specific work, and carry approved evidence with the actual PLAN or FINAL artifact. The native quality loop and the EDRP independent gate both apply. For an unchanged Presenter and a visual claim, register an exact source screenshot or reveal image, slide/action locator and independent comparison. Keep all identities and lesson assets in the teacher’s authorized local scope. Run the adjacent edrp.py --help for the local journal operations.

### Supervisor thực thi cho PLAN và FINAL

Dùng lecture_supervisor.py trong thư mục scripts của skill để mở và tiếp tục các lượt duyệt. Chuyển packet do supervisor tạo cho reviewer độc lập được phân quyền. Nộp lại receipt đúng packet, lời nhận xét và định vị slide/nguồn. Supervisor tự phân làn theo loại kiểm tra, khóa phiên bản đang duyệt và chỉ cho gửi lại khi có kết quả xử lý. Gửi chuyên gia biên nhận giao việc có yêu cầu sửa nguyên văn, vị trí, bản ứng viên, nguồn nhận xét và tiêu chí nghiệm thu. Chuyên gia dùng tệp nguồn trong thư mục được phép của bài giảng. Reviewer xác minh từng phát hiện trước khi khai báo PASS. Với sản xuất video khai báo lecture_review.journal trong spec và kiểm tra bản bàn giao bằng lesson_video.py release-check. Giữ riêng duyệt của giáo viên và quyền công bố.
