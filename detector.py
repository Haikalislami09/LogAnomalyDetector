# detector.py
import time  # Built-in, kegunaan: Delay (sleep) dan waktu.
from parse import parse_line  # Import fungsi dari parse.py.
from trainmodel import is_anomali  # Import dari trainmodel.py.
from alert import kirim_alert  # Import dari alert.py.

# PATH LOG ASLI UBUNTU
LOG_PATH = 'auth.log'

print("🚀 SISTEM DETEKSI ANOMALI REALTIME DIMULAI")
print("Memantau:", LOG_PATH)
print("Tekan Ctrl+C untuk berhenti\n")

# Simpan baris yang sudah diproses (set untuk cepat cek duplikat).
last_lines = set()

# Hitung login gagal per IP (dict: key IP, value jumlah gagal).
failed_counts = {}

# --- BARU: Kosongkan file simpanan di awal ---
open('parsed_logs.txt', 'w').close()  # Buat/kosongkan file parsed_logs.txt.
open('alerts.txt', 'w').close()  # Buat/kosongkan alerts.txt.

while True:  # Loop tak terbatas (realtime).
    try:
        with open(LOG_PATH, 'r') as f:  # Buka log file.
            for line in f:  # Loop tiap baris.
                line_stripped = line.strip()  # Bersihkan.
                if line_stripped in last_lines:  # Jika sudah proses, skip.
                    continue
                last_lines.add(line_stripped)  # Tambah ke set.
                
                log = parse_line(line)  # Parse baris.
                if log:  # Jika valid.
                    # --- BARU: Simpan parsed log ke file (append) ---
                    with open('parsed_logs.txt', 'a') as plog:  # Buka file.
                        plog.write(f"{log['timestamp']} | {log['event_type']} | {log['user']} | {log['ip']}\n")  # Tulis format sederhana.
                    
                    # Update counter login gagal.
                    if log['event_type'] == 'FAILED_LOGIN':
                        ip = log['ip']
                        if ip not in failed_counts:  # Jika IP baru, init 0.
                            failed_counts[ip] = 0
                        failed_counts[ip] += 1  # Tambah 1.
                    
                    # Cek anomali.
                    is_anom, alasan = is_anomali(log, failed_counts)
                    if is_anom:  # Jika ya, kirim alert.
                        pesan = f"{alasan} | {log['timestamp']} | User: {log['user']} | IP: {log['ip']}"
                        kirim_alert(pesan, use_wa=True)  # Ubah False jika tidak mau WA.
    
    except PermissionError:  # Error izin.
        print("❌ ERROR: Tidak punya izin baca /var/log/auth.log")
        print("   Solusi: sudo usermod -aG adm $USER  → lalu logout & login lagi")
        time.sleep(30)  # Tunggu 30 detik.
        continue
    except FileNotFoundError:  # File hilang.
        print(f"❌ File {LOG_PATH} tidak ditemukan!")
        time.sleep(30)
        continue
    except Exception as e:  # Error lain.
        print(f"❌ Error lain: {e}")
        time.sleep(30)
        continue
    
    time.sleep(10)  # Cek ulang setiap 10 detik.