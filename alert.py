# alert.py (FIXED: Real-time tanpa delay!)
import requests
from datetime import datetime, timedelta
import threading  # Untuk kirim async

# Anti-spam: simpan waktu terakhir kirim alert per jenis anomali + per IP
last_alert_time = {}  # key: "ip_alasan", value: datetime

def kirim_alert(pesan, use_wa=False):
    """
    Kirim alert ke console, file, dan WhatsApp (opsional)
    
    Args:
        pesan (str): Pesan alert
        use_wa (bool): Kirim ke WA atau tidak
    """
    print(f"\nALERT: {pesan}\n")
    
    # Simpan ke alerts.txt untuk website
    try:
        with open('alerts.txt', 'a') as file:
            file.write(pesan + '\n')
    except Exception as e:
        print(f"❌ Gagal tulis ke alerts.txt: {e}")
    
    if use_wa:
        # Jalankan pengiriman WA di thread terpisah (non-blocking)
        threading.Thread(target=_kirim_wa_async, args=(pesan,), daemon=True).start()


def _kirim_wa_async(pesan):
    """
    Fungsi internal untuk kirim WA secara asynchronous.
    Dijalankan di thread terpisah agar tidak blocking program utama.
    """
    # Parse IP dan alasan dari pesan
    ip = "unknown"
    alasan = "unknown"
    
    try:
        if "IP:" in pesan:
            parts = pesan.split("IP:")
            if len(parts) > 1:
                ip_part = parts[1].strip().split()[0]
                ip = ip_part
        
        if "|" in pesan:
            alasan = pesan.split("|")[0].strip()
        
        key = f"{ip}_{alasan}"  # Contoh: "8.8.8.8_Brute force"
        
        # Cek anti-spam (10 menit per key)
        now = datetime.now()
        if key in last_alert_time:
            selisih = now - last_alert_time[key]
            if selisih < timedelta(minutes=10):
                print(f"⏸️  Anti-spam: Skip WA untuk {key} (cooldown: {10 - selisih.seconds//60} menit lagi)")
                return  # Skip tapi tidak blocking
        
        # Update waktu terakhir SEBELUM kirim (biar tidak spam kalau ada delay)
        last_alert_time[key] = now
        
        # Kirim WA dengan timeout agar tidak hang
        url = "https://api.ultramsg.com/instance158725/messages/chat"
        data = {
            "token": "pqn9x797rvrqy5hk",
            "to": "+6282386228327",
            "body": f" ANOMALI TERDETEKSI \n\n{pesan}\n\n Waktu: {now.strftime('%Y-%m-%d %H:%M:%S')}"
        }
        
        print(f"📤 Mengirim WA untuk: {key}...")
        response = requests.post(url, data=data, timeout=30)  # Timeout 10 detik
        
        if response.status_code == 200:
            print(f"✅ WA Terkirim! Status: {response.status_code}")
        else:
            print(f"⚠️  WA Status: {response.status_code} | Response: {response.text[:200]}")
            
    except requests.Timeout:
        print(f"❌ WA Timeout setelah 10 detik")
    except requests.RequestException as e:
        print(f"❌ Error kirim WA: {e}")
    except Exception as e:
        print(f"❌ Error parsing pesan: {e}")


# Fungsi tambahan untuk testing
def test_alert():
    """Fungsi test untuk coba kirim alert"""
    test_pesan = "Brute force: Failed login >5 kali dalam 1 jam dari IP ini | Jan 05 04:33:30 | User: admin | IP: 8.8.8.8"
    print("🧪 Testing alert system...")
    kirim_alert(test_pesan, use_wa=True)
    print("✅ Test selesai! Cek console dan WA kamu.")


if __name__ == "__main__":
    # Jalankan test jika file dieksekusi langsung
    test_alert()