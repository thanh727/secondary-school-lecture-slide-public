# Kho tài sản đồ họa THCS

Kho mặc định: `~/.local/share/secondary-school-lecture-slide/assets/` (override bằng THCS_ASSET_HOME hoặc --root). Sao lưu cả thư mục khi không có tiến trình ghi. SQLite catalog + blobs theo SHA-256; không xóa khi update/uninstall. Không tự sync cloud, không đẩy tài sản riêng lên repo. Catalog là local single-owner, không phải phân quyền bảo mật cấp người dùng.

Từ thư mục skill, chạy:
```bash
python scripts/asset_library.py seed --actor artist
python scripts/asset_library.py search observe --include-candidates
# Chủ sở hữu duyệt từng tài sản sau khi xem SVG và kiểm tra quyền:
python scripts/asset_library.py approve ASSET_ID --actor owner --evidence "Owner approval + review receipt"
python scripts/asset_library.py search observe --subject technology --profile teacher-a
python scripts/asset_library.py reuse ASSET_ID work/observe.svg --lesson CN6-B07 --actor illustrator --subject technology --profile teacher-a
python scripts/asset_library.py usage ASSET_ID
python scripts/asset_library.py add work/new.svg --title "Sơ đồ mới" --kind diagram --tags "clothing textile" --style "rounded pastel" --scope subject --key technology --provenance "Original drawing, subject review ref" --rights "Owner permission ref" --editable "SVG vector" --actor technical
```

Seed bốn icon tự vẽ (quan sát, thảo luận, thực hành, ý tưởng) chỉ CANDIDATE, không tự duyệt. Các trạng thái CANDIDATE → APPROVED → RETIRED; ứng viên cũng có thể retired. Chỉ APPROVED được lấy dùng; tìm ứng viên chỉ để xem xét. Dùng --parent ASSET_ID khi cải tiến. Asset cũ vẫn tồn tại có hash. Tránh nhập lại trùng; reuse ghi nhận danh tính tài sản và bài học, nhưng cần đối chiếu slide cuối để xác nhận thật sự được sử dụng. Tag tiếng Việt/Anh, subject theo ID profile chuẩn, profile theo ID giáo viên được phép. Global chỉ cho tài sản không riêng tư và được quyền tái sử dụng.

Định dạng: ưu tiên SVG sạch (không script, tài nguyên ngoài), shape/PPTX/POTX chỉnh sửa được, PNG alpha cho minh họa raster; chỉ sử dụng file đã kiểm tra an toàn, không mở active content không tin cậy. Với công thức lưu source biểu thức và đối tượng chỉnh sửa trong PPTX; tra nguồn môn học trước khi tái sử dụng. CLI không phân tích nội dung hay chứng nhận bản quyền.

Checklist: truy vấn trước khi tạo; ID/hash trên asset manifest của slide; nguồn/quyền; kiểm định (môn học, thẩm mỹ, readability, khả năng chỉnh sửa); owner duyệt; phạm vi; lý do tạo mới; gắn parent và ghi learning observation sau sửa. Xem lại kho sau mỗi bài, không promote hàng loạt hay tạo biến thể vô ích.
