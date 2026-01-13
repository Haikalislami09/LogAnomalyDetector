# trainmodel.py (FIXED: Perbaikan bug datetime)
from datetime import datetime, timedelta  # ✅ Tambahkan timedelta!

# Riwayat global untuk simpan data sebelumnya
ip_failed_times = {}  # Dict: key IP, value list timestamp failed
known_ips = set()     # Set: IP yang pernah success login
known_users = set(['root', 'user1', 'admin'])  # User legitimate (sesuaikan dengan sistem kamu!)


def is_anomali(log, failed_counts):
    """
    Deteksi anomali berdasarkan 3 rules:
    1. Brute force (>5 failed dalam 1 jam dari IP sama)
    2. Login sukses dari IP baru di jam subuh (00:00-05:59)
    3. Failed login dari IP luar dengan user invalid
    
    Args:
        log (dict): Data log hasil parsing
        failed_counts (dict): Counter failed login per IP
    
    Returns:
        tuple: (is_anomali: bool, alasan: str)
    """
    ip = log['ip']
    user = log['user']
    event_type = log['event_type']
    
    # Parse timestamp
    try:
        # Tambahkan tahun current karena log Ubuntu tidak ada tahun
        current_year = datetime.now().year
        ts = datetime.strptime(f"{log['timestamp']} {current_year}", "%b %d %H:%M:%S %Y")
    except Exception as e:
        print(f" Error parse timestamp: {e}, pakai waktu sekarang")
        ts = datetime.now()
    
    # Update riwayat kalau success
    if event_type == 'SUCCESS_LOGIN':
        known_ips.add(ip)
    
    # ========== RULE 1: BRUTE FORCE ==========
    # Deteksi >5 failed login dalam 1 jam dari IP yang sama
    if event_type == 'FAILED_LOGIN':
        if ip not in ip_failed_times:
            ip_failed_times[ip] = []
        
        ip_failed_times[ip].append(ts)
        
        # ✅ PERBAIKAN: Gunakan timedelta untuk hitung 1 jam lalu
        one_hour_ago = ts - timedelta(hours=1)
        
        # Hitung berapa failed dalam 1 jam terakhir
        recent_failed = sum(1 for t in ip_failed_times[ip] if t > one_hour_ago)
        
        # Cleanup: Hapus timestamp lama (>1 jam) untuk efisiensi memori
        ip_failed_times[ip] = [t for t in ip_failed_times[ip] if t > one_hour_ago]
        
        if recent_failed > 5:
            return True, f"Brute force terdeteksi ({recent_failed}x failed dalam 1 jam)"
    
    # ========== RULE 2: IP BARU + JAM SUBUH ==========
    # Login sukses dari IP baru di jam tidak wajar (00:00-05:59)
    if event_type == 'SUCCESS_LOGIN' and ip not in known_ips:
        if 0 <= ts.hour <= 5:
            return True, f"Login dari IP baru di jam subuh ({ts.hour:02d}:{ts.minute:02d})"
    
    # ========== RULE 3: IP LUAR + USER INVALID ==========
    # Failed login dari IP luar (bukan private) dengan user tidak dikenal
    is_private_ip = (
        ip.startswith('192.168.') or  # Private Class C
        ip.startswith('10.') or        # Private Class A
        ip.startswith('172.16.') or    # Private Class B (172.16-31)
        ip.startswith('127.')          # Localhost
    )
    
    if event_type == 'FAILED_LOGIN' and not is_private_ip and user not in known_users:
        return True, f"Failed login dari IP publik dengan user tidak dikenal"
    
    return False, "Normal"


# ========== FUNGSI TAMBAHAN ==========

def tambah_user_legitimate(username):
    """Tambahkan user ke daftar legitimate (manual)"""
    known_users.add(username)
    print(f"✅ User '{username}' ditambahkan ke daftar legitimate")


def reset_riwayat():
    """Reset semua riwayat (untuk testing)"""
    global ip_failed_times, known_ips
    ip_failed_times.clear()
    known_ips.clear()
    print("🔄 Riwayat di-reset")


def lihat_statistik():
    """Lihat statistik IP yang sedang dipantau"""
    print("\n📊 STATISTIK MONITORING:")
    print(f"  - Known IPs: {len(known_ips)} IP")
    print(f"  - IPs dengan failed attempts: {len(ip_failed_times)} IP")
    
    if ip_failed_times:
        print("\n  Top 5 IP dengan failed terbanyak:")
        sorted_ips = sorted(ip_failed_times.items(), key=lambda x: len(x[1]), reverse=True)[:5]
        for i, (ip, times) in enumerate(sorted_ips, 1):
            print(f"    {i}. {ip}: {len(times)} failed attempts")
    print()


# Testing jika dijalankan langsung
if __name__ == "__main__":
    print("🧪 Testing trainmodel.py")
    
    # Test case 1: Normal login
    test_log1 = {
        'timestamp': 'Jan 05 14:30:45',
        'event_type': 'SUCCESS_LOGIN',
        'user': 'admin',
        'ip': '192.168.1.100'
    }
    result1, reason1 = is_anomali(test_log1, {})
    print(f"Test 1: {result1} - {reason1}")
    
    # Test case 2: Brute force simulation
    test_log2 = {
        'timestamp': 'Jan 05 02:15:30',
        'event_type': 'FAILED_LOGIN',
        'user': 'root',
        'ip': '8.8.8.8'
    }
    for i in range(7):
        result2, reason2 = is_anomali(test_log2, {'8.8.8.8': i+1})
        if result2:
            print(f"Test 2 (attempt {i+1}): {result2} - {reason2}")
    
    lihat_statistik()