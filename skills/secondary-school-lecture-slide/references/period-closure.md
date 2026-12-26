# Tổng kết từng tiết và điểm dừng trong bài nhiều tiết

Áp dụng CREATE/DEVELOP/OPTIMIZE lớn, theo từng tiết đã xác nhận (thường 45 phút nếu giáo viên xác nhận). Một bài có thể dài nhiều tiết, nhưng mỗi tiết là một đơn vị dạy học hoàn chỉnh, có mở đầu, khám phá/kiến thức, luyện tập và **điểm chốt kiến thức riêng** trước khi sang tiết tiếp theo. Không chờ tới hết cả chương/bài nhiều tiết mới tổng kết. Không tự thay đổi phạm vi MIGRATE hoặc chỉnh sửa nhỏ.

## 1. Tiết học dài, slide kết thúc cô đọng

- Chừa khoảng 3–5 phút cuối tiết làm mốc lập kế hoạch (điều chỉnh theo môn/thời lượng). Đây là thời gian đã tính trong agenda; không cộng vào ngoài 45 phút và không dùng reserve thay toàn bộ phần tổng kết.
- Dành ít nhất một slide rõ ràng mang nhãn "Tổng kết tiết N" (tiết cuối có thể dùng "Tổng kết tiết N – Chốt bài"). Dùng 1–2 slide cô đọng làm mặc định tham khảo, số lượng linh hoạt nếu nhiều mục tiêu. Tóm tắt những gì **thực sự học trong tiết vừa kết thúc**, không dồn mọi chữ hay lặp toàn bộ slide. Chọn 3–5 ý chính khi phù hợp; dùng sơ đồ tư duy, nhóm biểu tượng/hình so sánh, bảng tổng hợp hoặc takeaways ngắn, chú thích rõ, nội dung chính xác.
- Tất cả nội dung CORE của tiết cần xuất hiện dưới dạng chốt ý, trực tiếp hoặc được nhóm có ý nghĩa; không bỏ phần bắt buộc, không dạy kiến thức mới tại đoạn khóa tiết. SUPPORT/EXTENSION chỉ nhắc nếu giúp ghi nhớ mục tiêu. Giữ định nghĩa/công thức cần chính xác; lời dẫn, đáp án và hướng đánh giá đặt notes khi thích hợp.
- Sau tổng kết, kiểm tra nhanh (exit ticket, một câu hỏi, bài tập nhận biết/vận dụng ngắn, hoặc vấn đáp) về ít nhất một mục tiêu của tiết; ghi câu hỏi và đáp án/kỳ vọng. Có thời gian học sinh trả lời và phản hồi; đáp án có thể hiện theo click, không hiện sớm. Không ép học sinh làm bài kiểm tra hình thức khi có thể thu nhận bằng chứng qua thực hành.
- Kết nối tiết kế: nhắc việc chuẩn bị/đặt câu hỏi dẫn nhập cho tiết sau, không giảng trước cả chủ đề mới. Tiết cuối có hành động kết thúc, liên hệ/vận dụng hoặc nhiệm vụ chuẩn bị bài sau phù hợp. Có thể cùng slide tổng kết/kiểm tra, không cần slide "Cảm ơn" rỗng.
- Phân section/range rõ theo Tiết 1, Tiết 2... và đầu tiết tiếp theo có nhắc lại ngắn nếu hữu ích. Giáo viên có thể dừng tại đây và tiếp tục ở buổi khác. Native animation, notes và video theo đúng ranh giới tiết. Không tự chạy tự động vào tiết mới hoặc lộ đáp án trước yêu cầu.

## 2. Ví dụ tiến trình

Bài 2 tiết (mỗi tiết 45 phút, số slide chỉ minh họa mốc thiết kế):
- Tiết 1: slide 1–23 khám phá, học và luyện tập; slide 24–25 tổng kết ý trọng tâm, kiểm tra nhanh, kết nối Tiết 2.
- Tiết 2: slide 26–48 ôn nối tiếp/khai thác nội dung mới/vận dụng; slide 49–50 tổng kết tiết 2, đánh giá và chốt toàn bài.
- Nếu còn tiết 3 hoặc buổi thực hành, lặp lại cách khóa tiết. Một nội dung cần tranh/animation nhiều vẫn có thể dùng nhiều slide; không giới hạn độ sâu chỉ để vừa một trang tổng kết. Tổng kết cuối bài không thay cho tổng kết từng tiết.

## 3. Hồ sơ kiểm định cấu trúc v0.5.2

Mỗi `periods[*].closure`:
```json
{
  "summary_slides": [24],
  "key_points": [{"knowledge_ids":["k1","k2"],"takeaway":"Ý chốt cô đọng của tiết"}],
  "check": {"question":"Câu hỏi kiểm tra nhanh","expected_response":"Đáp án/kỳ vọng","objective_ids":["o1"]},
  "next_action": "Câu dẫn chuẩn bị tiết tiếp theo hoặc vận dụng cuối bài",
  "next_period": 2
}
```
Với tiết cuối, `next_period: null`. Dùng ID CORE thực trong knowledge map và ID objective đã được đánh giá trong tiết. Không gán ID giả; mỗi key point có ít nhất một mục kiến thức thuộc phần body của chính tiết. Nhóm key point phải bao phủ tất cả CORE thật sự học trong tiết. Slide tổng kết riêng theo số slide thật, không tái dùng slide body/tiết trước (có thể tái dùng layout/asset).

Bổ sung ba `activities[*].beats[*].kind`:
- `SYNTHESIS`: dùng slide tổng kết, knowledge_ids thuộc nội dung đã học trong tiết; toàn bộ key point phải có trong nhóm beat tổng kết.
- `EXIT_CHECK`: đã có câu hỏi/kỳ vọng và objective_ids từ closure.check; beat knowledge_ids bao phủ mục tiêu được kiểm tra; có thể vấn đáp không slide. Giữ điều khiển reveal đáp án.
- `NEXT_ACTION`: dẫn nối/chuẩn bị hoặc hành động chốt bài; có thể cùng slide hoặc off-screen, không thêm kiến thức mới.

Cả ba nằm ở **đuôi** agenda từng tiết theo thứ tự trên (có thể xen TRANSITION và nhiều beat cùng kind). Sau khi bắt đầu khóa tiết, không quay lại EXPLAIN/OBSERVE/DISCUSS/PRACTICE/ASSESS/MEDIA của nội dung chính; nếu đó là kiểm tra cuối tiết, dùng EXIT_CHECK. Không dạy CORE chỉ trong đoạn tổng kết. Chuẩn bị chuyển tiếp có thể nhắc tên phần tiếp theo trong next_action, nhưng không gắn kiến thức chưa dạy vào danh sách knowledge_ids của closure. Đưa số giây cho tất cả beat trong thời lượng tiết.

Gate CUR-07 PLAN: kiểm tra điểm chốt từng tiết, kế hoạch tóm tắt đúng CORE, exit check/đáp án, kết nối, thời lượng. CUR-08 FINAL: kiểm tra từng slide tổng kết thật, khả năng tổng hợp dễ nhìn/ghi nhớ/học lại, đáp án không lộ, section/range đúng và kết thúc độc lập. Kiểm tra trực tiếp notes/slide show theo version đã lưu, đối chiếu plan/tệp cuối; validator chỉ xác minh cấu trúc không chứng nhận chất lượng tổng kết hay đúng đáp án. Dossier cũ cần bổ sung dữ liệu/bằng chứng thật.
