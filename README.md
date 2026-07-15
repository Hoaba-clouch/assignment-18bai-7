# Quản lý Lớp học và Sinh viên

Đây là một hệ thống API đơn giản để quản lý lớp học và sinh viên, được xây dựng bằng FastAPI và SQLAlchemy. Bài tập này tập trung vào việc sửa các lỗi logic và thiếu sót trong việc quản lý quan hệ một-nhiều và kiểm tra ràng buộc nghiệp vụ.

## Các chức năng đã làm:

1.  **Tạo Lớp học (Create Classroom)**:
    *   `POST /classrooms`
    *   Tạo một lớp học mới với tên, trạng thái (OPEN/CLOSED) và sức chứa.

2.  **Tạo Sinh viên (Create Student)**:
    *   `POST /students`
    *   Tạo một sinh viên mới và gán vào một lớp học.
    *   **Cải tiến**: Đã thêm kiểm tra để đảm bảo lớp học tồn tại, lớp học đang OPEN, và lớp học chưa đủ sức chứa. Đã thêm kiểm tra mã sinh viên duy nhất.

3.  **Xem chi tiết Lớp học (Get Classroom Detail)**:
    *   `GET /classrooms/{classroom_id}`
    *   Trả về thông tin chi tiết của một lớp học, bao gồm danh sách **chỉ các sinh viên thuộc về lớp học đó**.
    *   **Sửa lỗi**: Đã khắc phục lỗi hiển thị tất cả sinh viên thay vì chỉ sinh viên của lớp đang xem.

4.  **Chuyển lớp cho Sinh viên (Transfer Student)**:
    *   `PUT /students/{student_id}/transfer`
    *   Chuyển một sinh viên từ lớp học hiện tại sang một lớp học khác.
    *   **Sửa lỗi và cải tiến**:
        *   Kiểm tra sinh viên có tồn tại hay không (trả về 404).
        *   Kiểm tra lớp học đích có tồn tại hay không (trả về 404).
        *   Kiểm tra trạng thái lớp học đích (không cho phép chuyển vào lớp `CLOSED`, trả về 400).
        *   Kiểm tra sức chứa của lớp học đích (không cho phép chuyển vào lớp đã đủ sinh viên, trả về 400).
        *   Nếu sinh viên đã ở trong lớp đích, không thực hiện chuyển mà trả về thông tin sinh viên hiện tại.

## Hướng dẫn chạy chương trình:

1.  **Cài đặt các thư viện cần thiết:**
    ```bash
    pip install fastapi uvicorn sqlalchemy pydantic
    ```

2.  **Lưu mã nguồn:**
    Lưu nội dung của file Python đã cung cấp vào một file có tên `app.py`.

3.  **Chạy ứng dụng FastAPI:**
    Mở terminal trong thư mục chứa `app.py` và chạy lệnh sau:
    ```bash
    uvicorn app:app --reload
    ```

4.  **Truy cập API:**
    Ứng dụng sẽ chạy trên `http://127.0.0.1:8000`.
    Bạn có thể truy cập tài liệu API tự động sinh tại `http://127.0.0.1:8000/docs` hoặc `http://127.0.0.1:8000/redoc` để kiểm tra và tương tác với các endpoint.
