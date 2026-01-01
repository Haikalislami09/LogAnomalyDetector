# trainmodel.py (versi update rules lebih spesifik dan masuk akal)
from datetime import datetime  # Built-in, kegunaan: Parse waktu dan hitung selisih (misal cek dalam 1 jam).

# Riwayat global untuk simpan data sebelumnya (dict dan list untuk efisiensi)
ip_failed_times = {}  # Dict: key IP, value list timestamp failed (untuk cek dalam 1 jam)
known_ips = set()     # Set: IP yang pernah success login (biar deteksi IP baru)
known_users = set(['root', 'user1', 'admin'])  # Set: User legitimate (tambah manual kalau tahu user mu)

def is_anomali(log, failed_counts):
    ip = log['ip']
    user = log['user']
    event_type = log['event_type']
    
    try:
        # Parse timestamp ke datetime object
        ts = datetime.strptime(log['timestamp'], "%b %d %H:%M:%S")
    except:
        ts = datetime.now()  # Default sekarang kalau format aneh
    
    # Update riwayat kalau success
    if event_type == 'SUCCESS_LOGIN':
        known_ips.add(ip)  # Tambah IP ke known kalau success
    
    # Rule 1: Failed >5 kali dari IP sama DALAM 1 JAM (brute force spesifik)
    if event_type == 'FAILED_LOGIN':
        if ip not in ip_failed_times:
            ip_failed_times[ip] = []  # Init list kosong
        ip_failed_times[ip].append(ts)  # Tambah timestamp ini
        
        # Cek berapa failed dalam 1 jam terakhir (loop list)
        recent_failed = 0
        one_hour_ago = ts.replace(hour=ts.hour - 1)  # Hitung 1 jam lalu
        for t in ip_failed_times[ip]:  # Perulangan list
            if t > one_hour_ago:  # Kondisi if selisih waktu
                recent_failed += 1
        
        if recent_failed > 5:  # Kondisi if
            return True, "Brute force: Failed login >5 kali dalam 1 jam dari IP ini"
    
    # Rule 2: Success login dari IP BARU dan jam SUBUH (kombinasi biar masuk akal)
    if event_type == 'SUCCESS_LOGIN' and ip not in known_ips and 0 <= ts.hour <= 5:
        return True, "Login dari IP baru di jam subuh (mungkin suspicious)"
    
    # Rule 3: Failed login dari IP LUAR dan user INVALID (bukan user luar saja)
    is_foreign_ip = not (ip.startswith('192.168.') or ip.startswith('10.') or ip.startswith('172.') or ip.startswith('127.'))
    if event_type == 'FAILED_LOGIN' and is_foreign_ip and user not in known_users:
        return True, "Failed login dari IP luar dengan user invalid"
    
    return False, "Normal"  # Default normal kalau tidak match rules