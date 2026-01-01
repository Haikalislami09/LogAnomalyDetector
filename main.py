# main.py (untuk test parsing log asli)
from parse import parse_line  # Import fungsi.

LOG_PATH = 'auth.log'  # Path log.

print("=== TESTING PARSING LOG ASLI ===")
parsed_logs = []  # List kosong untuk simpan hasil.

try:  # Coba buka file.
    with open(LOG_PATH, 'r') as f:
        for line in f:  # Loop tiap baris.
            result = parse_line(line)  # Parse.
            if result:  # Jika valid, tambah ke list.
                parsed_logs.append(result)
except PermissionError:  # Error izin.
    print("❌ Tidak punya izin. Jalankan: sudo usermod -aG adm $USER")
    exit()  # Keluar program.

if parsed_logs:  # Jika ada data.
    print(f"Berhasil parse {len(parsed_logs)} baris")  # Print jumlah.
    print("Contoh 5 terakhir:")  # Print 5 terakhir.
    for log in parsed_logs[-5:]:  # Loop 5 akhir (slicing list).
        print(f"{log['timestamp']} | {log['event_type']} | {log['user']} | {log['ip']}")
else:  # Jika kosong.
    print("Tidak ada baris SSH yang terdeteksi")