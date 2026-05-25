# create_test_files.py
import os

def create_dummy_file(filename, size_in_mb):
    """
    Tạo một file giả với nội dung ngẫu nhiên và kích thước cho trước (tính bằng MB).
    
    Args:
        filename (str): Tên file sẽ được tạo.
        size_in_mb (int): Kích thước của file tính bằng Megabyte.
    """
    # Tính toán kích thước chính xác bằng byte
    size_in_bytes = size_in_mb * 1024 * 1024
    
    print(f"Đang tạo file '{filename}' với dung lượng {size_in_mb} MB...")
    
    try:
        # Mở file ở chế độ ghi nhị phân ('wb')
        with open(filename, 'wb') as f:
            # Ghi các byte ngẫu nhiên vào file
            f.write(os.urandom(size_in_bytes))
        print(f"==> Đã tạo thành công '{filename}'.")
    except MemoryError:
        print(f"Lỗi: Không đủ bộ nhớ để tạo file {size_in_mb} MB trong một lần.")
        print("Thử tạo file với kích thước nhỏ hơn.")
    except Exception as e:
        print(f"Đã xảy ra lỗi khi tạo file: {e}")

if __name__ == "__main__":
    # Danh sách các file cần tạo với kích thước tương ứng
    files_to_create = {
        "test_1MB.bin": 1,
        "test_10MB.bin": 10,
        "test_100MB.bin": 100,
        "test_500MB.bin": 500,
    }
    
    print("Bắt đầu quá trình tạo file dữ liệu thử nghiệm...")
    for filename, size in files_to_create.items():
        create_dummy_file(filename, size)
    print("\nHoàn tất việc tạo file.")