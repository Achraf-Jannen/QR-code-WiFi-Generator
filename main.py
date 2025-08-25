import subprocess
import segno
import re
import os

def get_current_wifi():
    """Get the currently connected WiFi SSID"""
    try:
        ssid = subprocess.check_output(
            "nmcli -t -f active,ssid dev wifi | egrep '^yes' | cut -d: -f2",
            shell=True, text=True
        ).strip()
        return ssid if ssid else None
    except Exception as e:
        print("⚠️ Could not detect WiFi SSID:", e)
        return None

def get_wifi_password(ssid):
    """Get WiFi password for a given SSID (needs sudo for protected connections)"""
    try:
        cmd = f"nmcli -s -g 802-11-wireless-security.psk connection show '{ssid}'"
        password = subprocess.check_output(cmd, shell=True, text=True).strip()
        return password if password else None
    except Exception as e:
        print("⚠️ Could not retrieve password (need sudo?):", e)
        return None

def sanitize_filename(name):
    """Remove invalid characters from SSID to create a safe filename"""
    return re.sub(r'[<>:"/\\|?*]', '_', name)

def generate_wifi_qr(ssid, password, auth="WPA"):
    """Generate a QR code for WiFi and save with SSID as filename"""
    wifi_string = f"WIFI:T:{auth};S:{ssid};P:{password};;"
    qr = segno.make(wifi_string)

    safe_ssid = sanitize_filename(ssid)
    filename = f"{safe_ssid}.png"

    scale = 260 // qr.symbol_size()[0]  # fit to 260px
    qr.save(filename, scale=scale, border=1, dpi=300)
    print(f"✅ QR code generated for WiFi '{ssid}' → {filename}")


if __name__ == "__main__":
    ssid = get_current_wifi()
    if not ssid:
        print("❌ No active WiFi found.")
        exit(1)

    password = get_wifi_password(ssid)
    if not password:
        print(f"⚠️ No password found for '{ssid}'. Maybe it’s an open network or needs sudo.")
        exit(1)

    generate_wifi_qr(ssid, password)
