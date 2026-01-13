import time 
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

while True: 
    try:
        with open(LOG_PATH, 'r') as f: 
            for line in f:  
                line_stripped = line.strip()  
                if line_stripped in last_lines:  
                    continue
                last_lines.add(line_stripped)  
                
                log = parse_line(line)  
                if log:  
                    
                    with open('parsed_logs.txt', 'a') as plog:
                        plog.write(f"{log['timestamp']} | {log['event_type']} | {log['user']} | {log['ip']}\n")
                    
                    if log['event_type'] == 'FAILED_LOGIN':
                        ip = log['ip']
                        if ip not in failed_counts:  
                            failed_counts[ip] = 0
                        failed_counts[ip] += 1 
                    
                    is_anom, alasan = is_anomali(log, failed_counts)
                    if is_anom: 
                        pesan = f"{alasan} | {log['timestamp']} | User: {log['user']} | IP: {log['ip']}"
                        kirim_alert(pesan, use_wa=True) 
    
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