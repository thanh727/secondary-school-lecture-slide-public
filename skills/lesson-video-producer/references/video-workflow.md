# Video cục bộ, kế thừa APS

## Năng lực đã nhúng

`scripts/narrated_media.py` được sao nguyên từ repo riêng của Owner `thanh727/academic-presentation-studio`, đường dẫn `plugins/academic-presentation-studio/tools/narrated_media.py`, Git tree `0741183a259649eae6541ef8cc76fe9fec4e0c68`, blob `bd2383b3a32f2c064ee0061f66a613fa7725da5e`. Không phụ thuộc vào import APS. Cần Python 3.11+, Pillow, FFmpeg/FFprobe (libx264, AAC). Không gửi dữ liệu lên mạng. Adapter giáo dục tự dựng từ ảnh slide + đoạn âm thanh local, overlay highlight/pointer tĩnh đã duyệt; 1920×1080, 25fps, 48kHz mono, H.264/AAC, SRT rời và nhúng, kiểm tra số frame, stream, duration, phụ đề và decode. Không có TTS tích hợp riêng; không giả lập animation native.

Tạo script JSON (các hash ví dụ PLACEHOLDER phải thay bằng SHA-256 thật):
```json
{"status":"APPROVED","approval_evidence":"Owner approval receipt","deck_sha256":"PLACEHOLDER","segments":[{"slide":1,"text":"Hãy quan sát các loại trang phục.","overlays":[]}]}
```
Manifest JSON cùng thư mục với input:
```json
{"deck":{"path":"lesson.pptx","sha256":"PLACEHOLDER"},"approved_script":{"path":"script.json","sha256":"PLACEHOLDER"},"language":"vie","segments":[{"slide":1,"text":"Hãy quan sát các loại trang phục.","overlays":[],"image":{"path":"slide1.png","sha256":"PLACEHOLDER"},"audio":{"path":"clip1.wav","sha256":"PLACEHOLDER"}}]}
```
Mỗi caption ngắn (tối đa 160 ký tự, không ngắt dòng), có một đoạn audio khớp; có thể nhiều segment/slide. Overlay optional `{"kind":"highlight","rect":[0.15,0.20,0.30,0.40],"color":"#346C61"}` tọa độ chuẩn hóa x,y,w,h đúng ảnh nguồn. Đặt cùng overlay trong script và manifest. Có thể dùng pointer thay highlight. Không dùng hình che nội dung hoặc chuyển động thuần suy diễn. Render đã xác nhận đúng PPTX do quy trình owner cung cấp; adapter chỉ kiểm tra hash không xác minh ảnh thực sự được render từ deck. Audio cần nghe kiểm định để xác nhận nội dung nói khớp script.

```bash
python scripts/lesson_video.py produce manifest.json output-video
python scripts/lesson_video.py verify output-video
```
Không ghi đè output; nếu lỗi, không phát hành thư mục delivery. Report sinh tự động luôn HOLD_PENDING_INDEPENDENT_LISTENING_AND_VISUAL_REVIEW cho QC sư phạm. Lưu bằng chứng review riêng, không sửa báo cáo kỹ thuật.

## Tái sử dụng APS đầy đủ nếu cần giọng và motion

Nếu APS đã cài, đọc skill narrated-presentation-production và standards/narrated-media.md của đúng bản được cài. Dùng khả năng duyệt Presenter Script, render, speech backend, narration execution và verify có sẵn. Quy trình APS tham khảo (điều chỉnh theo CLI --help bản cài):
```bash
python /path/to/aps.py verify-presenter --delivery approved
python /path/to/aps.py render --deck lesson.pptx --out rendered --evidence
python /path/to/aps.py narrate --delivery approved --render-dir rendered --spec execution.json --out narrated
python /path/to/aps.py verify-narration --delivery narrated
```
VieNeu giọng Việt/Trúc Ly theo APS nếu đã cài và owner phê duyệt, không tự download model hoặc đổi giọng khi lỗi. Ghi âm giáo viên là phương án local. Khi yêu cầu native slide animation, dùng capture được kiểm định trong APS và/hoặc PowerPoint, không thay bằng still mà tuyên bố giống hệt. Tính năng APS phụ thuộc môi trường, không vendored toàn bộ pipeline, không yêu cầu APS cho video từ ghi âm + ảnh tĩnh.
