
import threading  
import time       
from parse import parse_line
from trainmodel import is_anomali
from alert import kirim_alert
from web import app

LOG_PATH = 'auth.log'


last_lines = set()
failed_counts = {}

print("🚀 Memulai Sistem Deteksi Anomali + Website")

def run_detector():
    print("Detector mulai memantau:", LOG_PATH)
    
    # Kosongkan file simpanan
    open('parsed_logs.txt', 'w').close()
    open('alerts.txt', 'w').close()
    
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
                        # Simpan parsed log
                        with open('parsed_logs.txt', 'a') as plog:
                            plog.write(f"{log['timestamp']} | {log['event_type']} | {log['user']} | {log['ip']}\n")
                        
                    
                        if log['event_type'] == 'FAILED_LOGIN':
                            ip = log['ip']
                            if ip not in failed_counts:
                                failed_counts[ip] = 0
                            failed_counts[ip] += 1
                        
                        # Cek anomali
                        is_anom, alasan = is_anomali(log, failed_counts)
                        if is_anom:
                            pesan = f"{alasan} | {log['timestamp']} | User: {log['user']} | IP: {log['ip']}"
                            kirim_alert(pesan, use_wa=True)  # ubah False kalau tidak mau WA
        
        except PermissionError:
            print("❌ Tidak punya izin baca log.")
            time.sleep(30)
        except FileNotFoundError:
            print("❌ File log tidak ditemukan!")
            time.sleep(30)
        except Exception as e:
            print(f"❌ Error: {e}")
            time.sleep(30)
        
        time.sleep(10)

# Jalankan detector di background
detector_thread = threading.Thread(target=run_detector)
detector_thread.start()

# Jalankan web server Flask
if __name__ == '__main__':
    # Print pesan utama DI SINI biar muncul setelah Flask siap
    print("\n🌐 WEBSITE SUDAH SIAP!")
    print("   Buka di browser laptop yang sama: http://127.0.0.1:5000")
    print("   Atau dari HP/laptop lain: http://IP_KAMU:5000")
    print("   Cek IP kamu dengan perintah: ip addr show")
    print("   Tekan Ctrl+C untuk berhenti\n")
    
    app.run(host='0.0.0.0', port=5000, debug=False)