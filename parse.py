# parse.py
import re  # Library built-in untuk regex (pencocokan pola teks). Kegunaan: Mencari pola seperti timestamp, user, IP di string.

def parse_line(line):  # Fungsi utama, input: satu baris string dari log.
    line = line.strip()  # Hapus spasi depan/belakang agar bersih.
    if not line:  # Jika baris kosong, return None (tidak proses).
        return None
    
    # Cocokkan pola utama: Timestamp (bulan tgl jam), lalu pesan sshd.
    match = re.match(r'(\w+\s+\d+\s+\d+:\d+:\d+)\s+\S+\s+sshd\[\d+\]:\s+(.*)', line)
    if not match:  # Jika tidak cocok, return None.
        return None
    
    timestamp = match.group(1)  # Ambil bagian timestamp dari pola.
    message = match.group(2).lower()  # Ambil pesan, ubah ke huruf kecil untuk mudah cek.
    
    event_type = 'OTHER'  # Default tipe event.
    user = 'unknown'  # Default user.
    ip = 'unknown'  # Default IP.
    
    # Perkondisian: Cek tipe event berdasarkan kata kunci di message.
    if 'failed password' in message or 'invalid user' in message:
        event_type = 'FAILED_LOGIN'  # Jika ada failed/invalid, tipe failed.
    elif 'accepted password' in message or 'accepted publickey' in message:
        event_type = 'SUCCESS_LOGIN'  # Jika accepted, tipe success.
    else:
        return None  # Jika bukan keduanya, abaikan.
    
    # Cari user dengan regex: Ambil kata setelah 'for' atau 'invalid user'.
    user_match = re.search(r'for (?:invalid user )?(\w+)', message)
    if user_match:  # Jika ketemu, update user.
        user = user_match.group(1)
    
    # Cari IP dengan regex: Ambil pola IP (4 angka dipisah titik).
    ip_match = re.search(r'from (\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})', message)
    if ip_match:  # Jika ketemu, update IP.
        ip = ip_match.group(1)
    
    # Return dict dengan data yang diparse.
    return {
        'timestamp': timestamp,
        'event_type': event_type,
        'user': user,
        'ip': ip,
        'raw_line': line
    }