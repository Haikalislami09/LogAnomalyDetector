import random  
import time   
from datetime import datetime, timedelta 

LOG_PATH = 'auth.log'

known_users = ['root', 'user1', 'admin']  
invalid_users = ['hacker', 'invaliduser', 'test123']  


ip_lokal = ['192.168.1.100', '10.0.0.5', '172.16.0.10', '127.0.0.1']
ip_luar = ['8.8.8.8', '203.0.113.1', '104.244.42.1']  
sim_known_ips = set(ip_lokal)  

open(LOG_PATH, 'w').close()

print("Menulis ke:", LOG_PATH)
print("Tekan Ctrl+C untuk berhenti\n")

anomali_terakhir = time.time()
interval_anomali_baru = random.randint(25, 30) 


ip_jahat = random.choice(ip_luar)
failed_burst_count = 0 

while True:  
    current_time = time.time()
    trigger_new_rule = (current_time - anomali_terakhir > interval_anomali_baru)
    if trigger_new_rule:
        anomali_terakhir = current_time
        interval_anomali_baru = random.randint(25, 30)  
    
    if random.random() < 0.2 or trigger_new_rule: 
        now = datetime.now().replace(hour=random.randint(0, 5), minute=random.randint(0, 59))  
    else:
        now = datetime.now()  
    timestamp = now.strftime("%b %d %H:%M:%S") 
    
    if random.random() < 0.3:
        user = random.choice(invalid_users) 
    else:
        user = random.choice(known_users) 
    
    if random.random() < 0.4 or trigger_new_rule:
        ip = random.choice(ip_luar) if random.random() < 0.5 else ip_jahat  
        is_new_ip = ip not in sim_known_ips  
    else:
        ip = random.choice(ip_lokal)  # Lokal known
        is_new_ip = False
    

    if random.random() < 0.4 or (trigger_new_rule and random.random() < 0.5):  
        event_type = 'failed password'
        message = f"Failed password for {user} from {ip} port 12345 ssh2"
    else:
        event_type = 'accepted password'
        message = f"Accepted password for {user} from {ip} port 12345 ssh2"
        sim_known_ips.add(ip) 
    
    line = f"{timestamp} hostname sshd[1234]: {message}\n"
    
    with open(LOG_PATH, 'a') as f:
        f.write(line)
    
    print(f"Baru tambah log: {line.strip()}")  # Print untuk kamu lihat
    
    # Kalau trigger rule 1 baru (burst failed >5 dalam 1 jam): Buat sequence cepat
    if trigger_new_rule and event_type == 'failed password' and failed_burst_count < 6:
        failed_burst_count += 1
        time.sleep(random.randint(1, 2))  # Sleep pendek biar "dalam 1 jam" tapi cepat
        continue  # Loop lagi langsung untuk tambah failed berikutnya
    elif failed_burst_count >= 6:
        failed_burst_count = 0  # Reset setelah burst
    
    # Tunggu normal 5-15 detik
    time.sleep(random.randint(5, 15))