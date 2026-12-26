# Native PowerPoint Animation Show — THCS

## Phương pháp

Animation mặc định được xem xét và áp dụng ở các đoạn có giá trị nhận thức, không mặc định mỗi slide phải chuyển động. Thiết kế theo điểm học sinh cần quan sát, dự đoán hoặc tương tác. Tiết chế với văn bản cần đọc đầy đủ, câu hỏi đang trả lời, tài liệu chứng cứ và đối tượng kỹ thuật cần đứng yên. Không dùng âm thanh bất ngờ, nháy nhanh/nhấp nháy, chuyển động liên tục không mục đích. Giữ vị trí, nhãn, tương phản và readability ở mọi trạng thái. Chuyển động ngắn vừa đủ nhìn; thử với thiết bị thật.

| Mục tiêu | Hiệu ứng gợi ý |
| --- | --- |
| Khơi gợi tò mò | Hình ảnh lần lượt xuất hiện Fade hoặc Appear |
| Quan sát và so sánh | Hiện nhóm hình theo cú bấm, nhấn chi tiết, giữ đối tượng cùng tỷ lệ |
| Cấu tạo, công thức, quy trình | Reveal từng thành phần, Wipe theo hướng đúng, nhãn xuất hiện đúng lúc |
| Vật lý, hình học, kỹ thuật | Motion path đúng quan hệ/hệ tọa độ, nhiều bước; ưu tiên đối tượng chỉnh sửa được |
| Câu hỏi/đáp án | Dừng suy nghĩ, giáo viên bấm hiện đáp án/giải thích; trigger trên đối tượng khi được hỗ trợ |
| Tình huống kể chuyện, mascot | Chuyển động ngắn thu hút, không che hình hay lấn nội dung |
| Kết nối phần bài | Fade/Morph tùy công cụ và playback thực, không ép hiệu ứng chuyển slide |

Ví dụ Bài 7: đầu tiên cho học sinh quan sát hình tình huống về trang phục, chờ thảo luận rồi hiện nhóm vai trò theo lần bấm; với nhãn quần áo nếu thuộc bài, lần lượt hiện con trỏ/khung và chú thích từng ký hiệu sau khi học sinh trả lời. Không hiện đáp án sớm. Luôn kiểm tra phạm vi SGK/số tiết thực. Các ảnh dùng đúng nguồn/quyền.

## Animation storyboard và recipe

Mỗi slide có slide ID, mục tiêu, trạng thái đầu, action/click, đối tượng, hiệu ứng, đồng bộ (click / with previous / after previous / object click), thời lượng, điều học sinh sẽ thấy, trạng thái cuối và checkpoint. Slide tĩnh ghi lý do. Đối tượng kế hoạch có tên ổn định, top-level shape ID; giữ ảnh/ký hiệu/nhãn riêng nếu cần reveal. Asset librarian quản lý asset visual; learning curator lưu recipe/nhận xét có căn cứ được phê duyệt. Không dùng animation recipe đã duyệt máy móc nếu đổi ngữ cảnh.

Ví dụ kịch bản nhiều hình: click 1 hiện ảnh tình huống; click 2 hiện nhãn/chi tiết liên quan; click 3 hiện kết luận. Nếu slide chứa câu hỏi phải có thời gian học sinh trả lời, không dùng After Previous để tự lộ đáp án.

## Công cụ authoring local

Cần Python 3.11+ và lxml. Từ đường dẫn skill:

```bash
python scripts/animation_show.py inspect working.pptx
python scripts/animation_show.py validate working.pptx storyboard.json --backend native
python scripts/animation_show.py compile-native working.pptx storyboard.json animated.pptx
python scripts/animation_show.py inspect animated.pptx
```

Manifest JSON, thay hash và ID bằng giá trị thật từ inspect. Bao phủ tất cả slide theo thứ tự; mỗi effect có mục đích. Ví dụ:
```json
{
  "deck_sha256": "SHA256_THAT",
  "slides": [
    {"slide":1,"mode":"static","purpose":"Mở đầu","reason":"Tiêu đề và ảnh cùng hiện"},
    {"slide":2,"mode":"animate","purpose":"Quan sát rồi chốt kiến thức","effects":[
      {"shape_id":4,"effect":"appear","trigger":"click","purpose":"Hiện hình tình huống"},
      {"shape_id":6,"effect":"appear","trigger":"click","purpose":"Chốt sau khi học sinh trả lời"}
    ]}
  ]
}
```

Portable backend chỉ tạo native Appear một đối tượng/một cú bấm trên slide chưa có timing. Không auto-advance, không hidden slide, không sửa animation có sẵn, không ghi đè, không chuyển slide thành ảnh. Chỉ thêm timing XML và kiểm chứng các part không liên quan không thay đổi. `preserve` cho slide có timing; `static` cho slide cố ý không animation. Đây là structural PASS, cần thử Slide Show trên PowerPoint.

Với Fade/Wipe/Fly/Zoom/emphasize và trigger click/with_previous/after_previous, tạo mã VBA sử dụng PowerPoint object model (không chạy tự động):
```bash
python scripts/animation_show.py validate working.pptx storyboard.json --backend vba
python scripts/animation_show.py generate-vba working.pptx storyboard.json THCS_Animation_Show.bas
```
Ví dụ effect `{"shape_id":7,"effect":"fade","trigger":"with_previous","duration_ms":450,"delay_ms":0,"purpose":"Hiện nhãn cùng hình"}`. Hỗ trợ click, with_previous và after_previous; hiệu ứng xuất hiện đầu tiên phải click. Duration tối đa 2 giây trong compiler, delay tối đa 1 giây; nếu cần mô phỏng dài hơn dùng PowerPoint UI có kiểm soát.

Chỉ thực thi nếu người dùng đã cho phép và Microsoft PowerPoint/VBA khả dụng. Kiểm tra hash PPTX theo manifest; mở bản sao được đổi tên (không phải source), import module vào PowerPoint VBA, xem mã rồi chạy ApplyTHCSAnimationShow. Macro chỉ thêm hiệu ứng qua API; không save, không xóa, không tự bật quyền macro, không ghi dữ liệu ngoài. Có preflight slide/shape ID và timing; nếu lỗi giữa chừng bỏ bản sao và làm lại. Lưu kết quả dưới dạng PPTX không macro, mở lại, kiểm tra native timing và slideshow. Không khuyến khích giảm thiết lập bảo mật. Khi không thể chạy VBA, dùng portable Appear cho phần phù hợp và ghi rõ các phần nâng cao HOLD; không tuyên bố đã tạo hiệu ứng nâng cao từ mã chưa chạy.

Với object click triggers, motion path, Morph và các cơ chế nâng cao, dùng trực tiếp PowerPoint/ứng dụng tương thích và duyệt playback; không có compiler tự động trong bản này. Cần giữ source/copy, ghi rõ ứng dụng/phiên bản.

Nguồn kỹ thuật kiểm tra API: Microsoft Learn [Sequence.AddEffect](https://learn.microsoft.com/en-us/office/vba/api/powerpoint.sequence.addeffect), [MsoAnimEffect](https://learn.microsoft.com/office/vba/api/powerpoint.msoanimeffect), [MsoAnimTriggerType](https://learn.microsoft.com/office/vba/api/powerpoint.msoanimtriggertype), [StartConditionList](https://learn.microsoft.com/en-us/dotnet/api/documentformat.openxml.presentation.startconditionlist), [NextConditionList](https://learn.microsoft.com/en-us/dotnet/api/documentformat.openxml.presentation.nextconditionlist). Kiểm tra lại API/khả năng của PowerPoint bản cài trên máy.

## Gate và video

ANIM-01 PLAN: đầy đủ storyboard; ý đồ theo mục tiêu, click và trạng thái, biết khi nào nên đứng yên, thiết bị/phương án fallback.
ANIM-02 FINAL: native timing, bảo toàn, chạy thật slide show theo kế hoạch và ghi bằng chứng; nếu không chạy được, HOLD/giới hạn chưa kiểm tra.
ANIM-03 FINAL: kiểm định sư phạm trạng thái trước/sau click, tính đúng của chuyển động, readability, mức độ thu hút, accessibility, không lộ đáp án và không thao túng tốc độ tiết học.
Independent review xem bản thật, không tự xác nhận bằng XML. Với yêu cầu video, chuyển storyboard và capture đã kiểm định cho video producer (APS). Không coi xuất MP4 hay tạo các slide tĩnh nhân bản là native animation. Chuẩn kiểm định animation vẫn áp dụng khi không yêu cầu video.
