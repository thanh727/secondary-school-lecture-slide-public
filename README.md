# Secondary School Lecture Slide

**Phiên bản 0.6.4** · [Giấy phép MIT](LICENSE) · [Lịch sử thay đổi](CHANGELOG.md)

Plugin Codex hỗ trợ giáo viên thiết kế và kiểm định bài giảng THCS Việt Nam. Plugin lập kế hoạch theo từng tiết, tạo PowerPoint chỉnh sửa được, giữ nhận diện giáo viên trong hồ sơ cục bộ và ghi lại bằng chứng sửa bài qua hai cổng PLAN và FINAL.

## Cài đặt và cập nhật

Cần Codex CLI có lệnh `codex plugin` và Python 3.11 trở lên. Các lệnh Codex dùng được trong PowerShell, Terminal macOS và shell Linux.

```sh
# Tag công khai gần nhất
codex plugin marketplace add thanh727/secondary-school-lecture-slide-public --ref v0.6.3
codex plugin add secondary-school-lecture-slide@secondary-school-lecture-tools
codex plugin list --marketplace secondary-school-lecture-tools --json
```

Có thể thay nguồn GitHub bằng đường dẫn tuyệt đối có dấu ngoặc kép tới thư mục đã clone hoặc giải nén chứa `.agents/plugins/marketplace.json`. Nếu máy đã đăng ký marketplace từ GitHub, làm mới nguồn theo cấu hình hiện có bằng `codex plugin marketplace upgrade secondary-school-lecture-tools` rồi chạy lại lệnh cài và kiểm tra ở trên. Nguồn được ghim vào tag thì chọn lại tag đích trước khi cập nhật. Mở phiên Codex mới để nạp đúng skill. Giữ bản cũ và hồ sơ giáo viên để khôi phục khi cần.

Ví dụ: “Dùng skill secondary-school-lecture-slide để lập bài Khoa học tự nhiên lớp 7 theo 3 tiết từ tài liệu tôi cung cấp và gửi 4 slide mẫu để duyệt.”

## Khả năng và yêu cầu theo hệ điều hành

| Công việc | macOS và Windows | Linux |
| --- | --- | --- |
| Lập kế hoạch, kiểm kê OOXML, cổng PLAN/FINAL, sổ kinh nghiệm | Python 3.11+ | Python 3.11+ |
| Kiểm tra tệp ảnh render trong hồ sơ minh họa | Pillow và Python 3.11+ | Cùng phụ thuộc |
| Soạn hiệu ứng Appear, kiểm kê và tạo VBA | Python 3.11+ và `lxml` | Python 3.11+ và `lxml` để xử lý tệp cục bộ |
| Trình chiếu PowerPoint, thực thi VBA được cho phép, kiểm định playback | Microsoft PowerPoint trên máy kiểm định | Kiểm định playback trên máy macOS hoặc Windows có PowerPoint |
| Dựng video từ ảnh và audio đã duyệt | Pillow, FFmpeg và FFprobe, gồm H.264 `libx264` và AAC | Cùng phụ thuộc |

Các kiểm thử tự động xác minh mã Python và tệp mẫu, còn bố cục trình chiếu, hiệu ứng và nội dung sư phạm cần kiểm tra riêng. APS và backend giọng nói chỉ cần cho các quy trình nâng cao tương ứng. Xem [Animation Show](skills/lesson-animation-director/references/animation-show.md), [video](skills/lesson-video-producer/references/video-workflow.md) và [quy trình Review–Revise](skills/secondary-school-lecture-slide/references/edrp-supervisor.md).

## Kiểm thử

```sh
python -m pip install lxml python-pptx Pillow
python -X utf8 -B -m unittest discover -s tests -v
python -X utf8 skills/secondary-school-lecture-slide/scripts/pptx_inventory.py lesson.pptx
```

Dùng `python3` nếu máy đặt tên trình chạy như vậy, hoặc `py -3` trên Windows. Đưa `ffmpeg` và `ffprobe` vào `PATH` để chạy kiểm thử media. [GitHub Actions](https://github.com/thanh727/secondary-school-lecture-slide-public/actions/workflows/compatibility.yml) kiểm tra ba hệ điều hành với Python 3.11 và 3.13.

## Chuyên môn, tài sản và giấy phép

- Tổ chức bài theo số tiết, có mục tiêu, minh họa phục vụ kiến thức, tổng kết và kiểm tra cuối tiết. Xem [cơ sở giáo dục Việt Nam](skills/secondary-school-lecture-slide/references/vietnam-education-basis.md) và [hợp đồng chuyên môn](skills/secondary-school-lecture-slide/references/expert-contract.md).
- Giữ nguyên tài liệu nguồn, media và tương tác khi chuyển mẫu. Lưu hồ sơ nhận diện, sách, slide, ghi âm và tài sản giáo viên ngoài repository. Duyệt quyền dùng ảnh trước khi đưa vào bài.
- Cổng PLAN/FINAL áp dụng [SciRIC Review–Revise Standard v1.0](docs/SCIRIC-REVIEW-REVISE-STANDARD-v1.0.md). Chỉ chuyên gia được phân công xác minh bằng chứng và chỉ giáo viên có quyền duyệt bài giảng để sử dụng hoặc công bố.
- Giấy phép [MIT](LICENSE) áp dụng cho mã và tài liệu kèm repository. Xem [ghi nhận nguồn mã](THIRD-PARTY-NOTICES.md). Tài liệu học tập và tài sản do giáo viên cung cấp giữ quyền sử dụng riêng.
