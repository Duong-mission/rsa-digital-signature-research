import hashlib
import time
import psutil
import threading
import os
import csv

# Kết quả giám sát
monitoring_results = {'cpu': [], 'ram_mb': []}

def monitor_resources(process, stop_event):
    """
    Luồng theo dõi CPU và RAM.
    Dùng interval=0.1s để psutil kịp đo CPU usage (tránh avg=0).
    """
    process.cpu_percent(interval=None)  # reset đo CPU lần đầu
    while not stop_event.is_set():
        cpu_usage = process.cpu_percent(interval=0.1)
        ram_usage = process.memory_info().rss / (1024 * 1024)

        monitoring_results['cpu'].append(cpu_usage)
        monitoring_results['ram_mb'].append(ram_usage)

def hash_file_with_monitoring(filename, algorithm, stress_factor=1):
    """
    Thực hiện băm một file, đồng thời theo dõi hiệu năng.
    Dùng stress_factor để lặp lại nhiều lần, ép CPU chạy lâu hơn.
    """
    # Reset dữ liệu giám sát
    monitoring_results['cpu'] = []
    monitoring_results['ram_mb'] = []

    current_process = psutil.Process(os.getpid())
    stop_monitoring = threading.Event()
    monitor_thread = threading.Thread(
        target=monitor_resources,
        args=(current_process, stop_monitoring)
    )

    # Đọc file 1 lần duy nhất (tránh phụ thuộc tốc độ ổ cứng)
    with open(filename, 'rb') as f:
        file_content = f.read()

    # Bắt đầu đo
    start_time = time.perf_counter()
    monitor_thread.start()

    # Stress test: băm đi băm lại nội dung
    for _ in range(stress_factor):
        hasher = hashlib.new(algorithm)
        hasher.update(file_content)
        hasher.hexdigest()

    # Kết thúc đo
    end_time = time.perf_counter()
    stop_monitoring.set()
    monitor_thread.join()

    # Tính toán kết quả
    actual_time_per_hash = (end_time - start_time) / stress_factor
    valid_cpu_readings = [c for c in monitoring_results['cpu'] if c > 0]
    avg_cpu = sum(valid_cpu_readings) / len(valid_cpu_readings) if valid_cpu_readings else 0
    peak_ram = max(monitoring_results['ram_mb']) if monitoring_results['ram_mb'] else 0

    return {
        "time_s": actual_time_per_hash,
        "avg_cpu_percent": avg_cpu,
        "peak_ram_mb": peak_ram
    }

def main():
    # --- Cấu hình ---
    algorithms_to_test = ['md5', 'sha1', 'sha256', 'sha512']
    files_and_stress = {
        'test_1MB.bin': 100,
        'test_10MB.bin': 10,
        'test_100MB.bin': 1,
        'test_500MB.bin': 1
    }
    runs_per_test = 50
    output_filename = "benchmark_results_stress_test.csv"

    print(" Bắt đầu Stress Test...")

    with open(output_filename, 'w', newline='', encoding='utf-8') as csvfile:
        fieldnames = ['file_size_mb', 'algorithm', 'run', 'time_s', 'avg_cpu_percent', 'peak_ram_mb']
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()

        for filename, stress_factor in files_and_stress.items():
            if not os.path.exists(filename):
                print(f" Cảnh báo: Bỏ qua '{filename}'. Hãy chạy create_test_files.py trước.")
                continue

            file_size_mb = int(filename.split('_')[1].replace('MB.bin', ''))
            print(f"\n===== File: {filename} (Stress Factor: {stress_factor}x) =====")

            for algo in algorithms_to_test:
                print(f"  --- Thuật toán: {algo} ---")
                for i in range(runs_per_test):
                    print(f"     Lần chạy {i+1}/{runs_per_test}...")
                    stats = hash_file_with_monitoring(filename, algo, stress_factor)

                    writer.writerow({
                        'file_size_mb': file_size_mb,
                        'algorithm': algo,
                        'run': i + 1,
                        'time_s': stats['time_s'],
                        'avg_cpu_percent': stats['avg_cpu_percent'],
                        'peak_ram_mb': stats['peak_ram_mb']
                    })

    print(f"\n HOÀN TẤT! Kết quả đã được lưu vào file '{output_filename}'")

if __name__ == "__main__":
    # Mẹo: Trước khi chạy, vào Control Panel -> Power Options ->
    # Chọn "High performance" để CPU chạy ở hiệu năng cao nhất.
    main()
