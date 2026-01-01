# alert.py
import requests  

def kirim_alert(pesan, use_wa=False):  
    print(f"\n🚨 ALERT: {pesan}\n")  
    
    # --- BARU: Simpan ke file alerts.txt (append mode) ---
    with open('alerts.txt', 'a') as file:  # Buka file, 'a' berarti append (tambah di akhir).
        file.write(pesan + '\n')  # Tulis pesan ke file, tambah newline.
    
    if use_wa:  # Jika use_wa True, kirim WA.
        url = "https://api.ultramsg.com/instance156027/messages/chat"  # URL API.
        data = {  # Dict data untuk request.
            "token": "96vhxl3vbus8jpre",   # Ganti jika punya token sendiri.
            "to": "+6282386228327",        # Ganti nomor WA mu.
            "body": "🚨 " + pesan
        }
        try:  # Coba kirim.
            response = requests.post(url, data=data)  # POST request.
            print(f"WhatsApp terkirim: {response.status_code}")  # Print status.
        except Exception as e:  # Jika error, print pesan error.
            print(f"Gagal kirim WA: {e}")