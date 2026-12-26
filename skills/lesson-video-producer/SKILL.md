---
name: lesson-video-producer
description: Produce narrated educational slide videos from approved Vietnamese THCS PowerPoint lessons, using APS media rendering and verification primitives, approved presenter scripts, local narration and synchronized captions.
---

# Chuyên gia video bài giảng THCS

Chỉ kích hoạt khi giáo viên yêu cầu video. Không biến cả tiết 45 phút thành video độc thoại mặc định. Thiết kế video theo mục tiêu (ôn tập, giải thích sơ đồ, dạy tự học), chia đoạn ngắn, giữ đúng nội dung SGK/đáp án và mạch bài đã duyệt. Tiếng Việt tự nhiên, tốc độ phù hợp học sinh 11–15, phát âm thuật ngữ, công thức, tên riêng chính xác; phụ đề đúng, vùng không che thông tin. Tiết dạy trực tiếp và thời lượng video là hai thứ khác nhau. Phối hợp expert môn, idea director, visual, technical graphics, asset librarian (tra cứu trước khi tạo video elements).

## Quy trình có bằng chứng

1. Chốt PPTX và render chính bản đã chốt, xác nhận phạm vi video, storyboard, lời thuyết minh và các đoạn dừng suy nghĩ; phê duyệt lời trước dựng. Hash deck, script, render, audio.
2. Dùng công cụ local trong [video-workflow.md](references/video-workflow.md). Mã encode, mux, caption, verify được copy nguyên từ APS. Nếu cần tổng hợp giọng VieNeu/macOS, native motion hoặc cue phức tạp, dùng APS bản tương thích đã cài theo đúng gate và chuẩn APS, không tự tải model/đổi backend/chuyển dữ liệu. Nếu không có APS hoặc phê duyệt audio, HOLD các tính năng đó; có thể dùng ghi âm giáo viên đã duyệt.
3. Đối chiếu phụ đề với script, kiểm tra lên giọng, thời gian, diễn đạt, nhãn, pointer đúng vật thể và cảnh chuyển chính xác. Independent reviewer xem video hoàn chỉnh và nghe giọng thật; kiểm tra câu hỏi không lộ đáp án sớm. Không coi technical PASS là SƯ PHẠM PASS.
4. Bàn giao MP4, SRT, audio, script, timeline, hash, báo cáo kiểm tra độc lập và giới hạn. Video tĩnh không chứng minh animation PowerPoint chạy đúng; không ghi đè PPTX. Ghi nhận thành phần tái dùng và bài học sau phản hồi.

## Native Animation Show

Phân biệt native Animation Show và MP4. Nhận storyboard, trạng thái, capture đã kiểm định của lesson-animation-director khi cần video; không dùng video/ảnh tĩnh thay cho PowerPoint Animation Show.

## Chiều sâu và thời lượng tiết học

Thời lượng xem video đã lên kế hoạch phải tính vào beat MEDIA trong tiết, bao gồm câu hỏi/phản hồi sau video; tránh cộng video hai lần hoặc thay nội dung kiến thức bắt buộc bằng đoạn không liên quan.

## Autonomous Quality Improvement Loop

Tự kiểm VID khi yêu cầu video, hash script/audio/SRT/report/MP4 đúng revision; cập nhật và nghe/xem lại sau sửa. Không tuyên bố narration đã duyệt khi chưa được phép.
