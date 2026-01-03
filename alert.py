# alert.py (versi aman dengan anti-spam kuat biar WA tidak diblokir)
import requests
from datetime import datetime, timedelta

# Anti-spam: simpan waktu terakhir kirim alert per jenis anomali + per IP
last_alert_time = {}  # key: "ip_alasan" (string unik), value: waktu datetime

def kirim_alert(pesan, use_wa=False):
    print(f"\nPERINGATAN NIH! ALERT: {pesan}\n")
    
    # Simpan ke alerts.txt untuk website
    with open('alerts.txt', 'a') as file:
        file.write(pesan + '\n')
    
    if use_wa:
        # Buat key unik: gabung IP + alasan (biar beda jenis anomali beda limit)
        ip = "unknown"
        alasan = "unknown"
        if "IP:" in pesan:
            parts = pesan.split("IP:")
            if len(parts) > 1:
                ip_part = parts[1].strip().split()[0]
                ip = ip_part
        if "|" in pesan:
            alasan = pesan.split("|")[0].strip()
        
        key = f"{ip}_{alasan}"  # Contoh: "203.0.113.1_Brute force"
        
        now = datetime.now()
        # Anti-spam: 1 alert per key setiap 10 menit
        if key in last_alert_time:
            if now - last_alert_time[key] < timedelta(minutes=10):
                print(f"Anti-spam: Skip kirim WA untuk {key} (baru kirim <10 menit lalu)")
                return  # Skip kirim
        
        # Update waktu terakhir
        last_alert_time[key] = now
        
        # Kirim WA pakai instance yang berhasil di code lama
        url = "https://api.ultramsg.com/instance157775/messages/chat"  # Instance yang berhasil
        data = {
            "token": "5yr8ksu9xxng6rl5",
            "to": "+6282386228327",
            "body": "🚨 " + pesan
        }
        try:
            response = requests.post(url, data=data)
            print(f"WA Status: {response.status_code}")
            print(f"WA Response: {response.text}")
        except Exception as e:
            print(f"Gagal kirim WA: {e}")