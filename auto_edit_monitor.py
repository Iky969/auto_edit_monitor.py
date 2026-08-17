import time
import subprocess
import requests
import os

# ===== KONFIGURASI =====
WEBHOOK_URL = "https://discord.com/api/webhooks/1538540860969582767/kqTbq-K9ONkRXX3KMbbGdM0uJnPD58xEhz7C_-CLcTbg-qekj21S1zG-XL0H9W_OGuIL"
TG_TOKEN = "8841483304:AAHEM3bqQGLiKt_EnCSiZOuhAuNdcJ-JmDo"
TG_CHAT_ID = "5605947035"

BOT_NAME_1 = "Fahmytanpan (Bot 1)"
CHECK_INTERVAL = 60
MESSAGE_ID = None
cycle_count = 0

def send_telegram(text):
    if TG_CHAT_ID:
        try:
            url = f"https://api.telegram.org/bot{TG_TOKEN}/sendMessage"
            requests.post(url, data={"chat_id": TG_CHAT_ID, "text": text, "parse_mode": "Markdown"}, timeout=5)
        except:
            pass

def get_mod_status():
    if os.path.exists("mod_status.txt"):
        try:
            with open("mod_status.txt", "r") as f:
                content = f.read().strip()
                if content == "WARNING":
                    return "🚨 ADA MOD! (Auto Exit)"
        except:
            pass
    return "🟢 Safe / No Mod"

def get_system_metrics():
    try:
        ram_total = int(subprocess.check_output("free -m | awk '/Mem:/ {print $2}'", shell=True))
        ram_used = int(subprocess.check_output("free -m | awk '/Mem:/ {print $3}'", shell=True))
        ram_usage = int((ram_used * 100) / ram_total)
    except:
        ram_usage, ram_used, ram_total = 0, 0, 4096
    try:
        cpu_idle = subprocess.check_output("top -n 1 | grep -i 'cpu' | head -n 1 | awk '{print $8}'", shell=True).decode().strip().replace('%', '')
        cpu_usage = 100 - int(float(cpu_idle))
    except:
        cpu_usage = 0
    try:
        ping_out = subprocess.check_output("ping -c 1 8.8.8.8 2>/dev/null", shell=True).decode()
        ping_ms = ping_out.split('time=')[1].split(' ms')[0].split('.')[0]
        ping_disp = f"{int(ping_ms)}ms"
    except:
        ping_disp = "Timeout"
    try:
        ps_out = subprocess.check_output("ps -ef | grep -i grow", shell=True).decode()
        is_running = len(ps_out.split('\n')) > 3
    except:
        is_running = False
    status_str = "🟢 Online" if is_running else "🔴 Offline"
    return ram_usage, ram_used, ram_total, cpu_usage, ping_disp, status_str

def build_embed():
    ram_usage, ram_used, ram_total, cpu_usage, ping_disp, status_str = get_system_metrics()
    mod_status = get_mod_status()
    color = 3066993 if ram_usage <= 50 and cpu_usage <= 70 else 15158332
    return {
        "embeds": [{
            "title": "⚡ Live Dashboard Monitor",
            "color": color,
            "fields": [
                {"name": "🤖 Account Status", "value": f"`{BOT_NAME_1}`: {status_str}", "inline": False},
                {"name": "🛡️ Mods Status", "value": f"`{mod_status}`", "inline": False},
                {"name": "⚡ CPU Usage", "value": f"`{cpu_usage}%`", "inline": True},
                {"name": "📟 RAM Usage", "value": f"`{ram_usage}%`", "inline": True},
                {"name": "🌐 Ping Jaringan", "value": f"`{ping_disp}`", "inline": True}
            ],
            "footer": {"text": f"Update: {time.strftime('%H:%M:%S')}"}
        }]
    }

def main():
    global MESSAGE_ID, cycle_count
    print(f"🚀 Monitor {BOT_NAME_1} Aktif...")
    send_telegram(f"🚀 *Monitor {BOT_NAME_1} Started*")
    while True:
        payload = build_embed()
        cycle_count += 1
        try:
            if MESSAGE_ID is None:
                res = requests.post(f"{WEBHOOK_URL}?wait=true", json=payload, timeout=5)
                if res.status_code in [200, 201]: MESSAGE_ID = res.json().get("id")
            else:
                requests.patch(f"{WEBHOOK_URL}/messages/{MESSAGE_ID}", json=payload, timeout=5)
        except Exception as e: print(f"Discord Error: {e}")
        
        if cycle_count >= 5:
            ram_usage, ram_used, ram_total, cpu_usage, ping_disp, status_str = get_system_metrics()
            tg_msg = f"📊 *REPORT*\nStatus: {status_str}\nMod: {get_mod_status()}\nCPU: {cpu_usage}%\nRAM: {ram_usage}%\nPing: {ping_disp}"
            send_telegram(tg_msg)
            cycle_count = 0
        time.sleep(CHECK_INTERVAL)

if __name__ == "__main__":
    main()
