# analyze.py
import pandas as pd
import os

def analyze_results(filename="benchmark_results_stress_test.csv"):
    """
    Đọc file CSV kết quả benchmark, tính toán giá trị trung bình,
    và in ra các bảng so sánh đã được sắp xếp ra terminal.
    """
    # --- 1. Đọc và kiểm tra file dữ liệu ---
    if not os.path.exists(filename):
        print(f" Lỗi: Không tìm thấy file '{filename}'.")
        print("Hãy chắc chắn rằng bạn đã chạy benchmark.py và file kết quả nằm cùng thư mục.")
        return

    try:
        df = pd.read_csv(filename)
    except pd.errors.EmptyDataError:
        print(f" Lỗi: File '{filename}' trống không có dữ liệu để phân tích.")
        return

    print(f" Đã đọc thành công dữ liệu từ '{filename}'. Bắt đầu phân tích...")

    # --- 2. Xử lý dữ liệu: Tính giá trị trung bình ---
    # Nhóm dữ liệu theo kích thước file và thuật toán, sau đó tính trung bình
    # của các lần chạy (runs) để có một con số đại diện duy nhất.
    aggregated_data = df.groupby(['file_size_mb', 'algorithm']).mean().reset_index()

    # Lấy danh sách các kích thước file đã được thử nghiệm
    file_sizes = sorted(aggregated_data['file_size_mb'].unique())

    # --- 3. In kết quả ra Terminal ---
    # Danh sách các tiêu chí chúng ta muốn so sánh và sắp xếp
    metrics = {
        'time_s': "Thời gian xử lý (giây)",
        'avg_cpu_percent': "CPU trung bình (%)",
        'peak_ram_mb': "Đỉnh RAM sử dụng (MB)"
    }

    for metric_key, metric_name in metrics.items():
        print("\n" + "="*80)
        print(f" PHÂN TÍCH SO SÁNH THEO: {metric_name.upper()} (TĂNG DẦN)")
        print("="*80)

        for size in file_sizes:
            print(f"\n--- Kết quả cho file {size} MB ---")

            # Lọc dữ liệu cho kích thước file hiện tại
            subset = aggregated_data[aggregated_data['file_size_mb'] == size]

            # Sắp xếp dữ liệu theo tiêu chí hiện tại (tăng dần)
            sorted_subset = subset.sort_values(by=metric_key)

            # In bảng kết quả đã được định dạng
            print(f"{'Thuật toán':<15} | {'Thời gian (s)':>15} | {'CPU TB (%)':>15} | {'Đỉnh RAM (MB)':>15}")
            print(f"{'-'*15} | {'-'*15} | {'-'*15} | {'-'*15}")

            for index, row in sorted_subset.iterrows():
                # Định dạng các con số để dễ đọc hơn
                time_str = f"{row['time_s']:.6f}"
                cpu_str = f"{row['avg_cpu_percent']:.2f}"
                ram_str = f"{row['peak_ram_mb']:.2f}"

                print(f"{row['algorithm']:<15} | {time_str:>15} | {cpu_str:>15} | {ram_str:>15}")

if __name__ == "__main__":
    try:
        analyze_results()
    except ImportError:
        print(" Lỗi: Thư viện 'pandas' chưa được cài đặt.")
        print("Vui lòng chạy lệnh: pip install pandas")
    except Exception as e:
        print(f"Đã có lỗi không mong muốn xảy ra: {e}")