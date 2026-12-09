# AI Critique (200–300 từ)

<!-- TODO(student): bản nháp do Claude Code soạn từ các bảng audit trong REPORT.md. Viết lại bằng lời của bạn, kiểm tra từng ý, rồi xoá dòng này. -->

**AI sai ở đâu.** Một số TC khẳng định quy tắc không có trong spec. R-28 mong đợi 400 khi thiếu `confirmPassword`, nhưng trường này thuộc form đăng ký trên UI, không thuộc `POST /api/register`. R-04 kiểm tra giới hạn 255 ký tự cho tên người dùng, thực chất mượn từ quy tắc tên sản phẩm (FR-15). Cả hai trông hợp lý; lỗi chỉ lộ ra khi truy ngược từng kết quả mong đợi về requirement.

**AI thiên lệch ở đâu.** AI lấp chỗ trống của spec bằng mặc định "REST thông thường" thay vì ghi là giả định: mong đợi 429 cho rate limit, 415 cho sai content type, dù spec không định nghĩa. Vì vậy 28/141 TC bị đánh giá INCOMPLETE. Dữ liệu sai cũng chỉ là giá trị "sách giáo khoa": chuỗi rỗng, thiếu @, số âm.

**AI bỏ sót gì.** AI xét từng endpoint riêng lẻ nên không nối tài khoản tự đăng ký `role=admin` với việc tạo sản phẩm (P-51), không kiểm tra token của user đã bị xoá có còn dùng được cho giỏ hàng (C-51), và không xem `GET /api/users/me` trả về gì sau khi đăng ký (R-50). Nó cũng bỏ qua biên đặc thù JavaScript như 2^53, khoá `__proto__` và tràn số nguyên.

**Tại sao.** Mô hình chỉ thấy prompt: một endpoint, không có runtime, dữ liệu seed hay hiểu biết về Node/Express. Nó tối ưu độ phủ theo kỹ thuật được yêu cầu, không theo cách hệ thống cụ thể này có thể hỏng.

**Bài học.** Output của AI chỉ là giả thuyết nháp. Mỗi kết quả mong đợi phải dẫn về requirement hoặc ghi rõ là giả định. Test giá trị nhất đến từ tư duy xuyên endpoint và theo công nghệ, việc đó vẫn cần con người.
