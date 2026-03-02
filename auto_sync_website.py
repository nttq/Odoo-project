
import psycopg2
import os
import json
import time
from datetime import datetime

# Cấu hình Database
DB_NAME = "odoo"
DB_USER = "odoo"
DB_PASS = "odoo"
DB_HOST = "localhost"
DB_PORT = "5432"
WEBSITE_ID = 1
CHECK_INTERVAL = 5 # Kiểm tra mỗi 5 giây

def get_last_modified():
    conn = psycopg2.connect(dbname=DB_NAME, user=DB_USER, password=DB_PASS, host=DB_HOST, port=DB_PORT)
    cur = conn.cursor()
    cur.execute("SELECT MAX(write_date) FROM ir_ui_view WHERE website_id = %s", (WEBSITE_ID,))
    res = cur.fetchone()[0]
    cur.close()
    conn.close()
    return res

def run_export():
    print(f"[{datetime.now().strftime('%H:%M:%S')}] PULLING changes from DB to XML...")
    # Gọi lại hàm export đã viết ở script trước
    from export_website import export_website
    export_website()

def start_watching():
    print(f"[*] Starting Auto-Sync for Website ID: {WEBSITE_ID}")
    print(f"[*] Monitoring changes every {CHECK_INTERVAL} seconds...")
    
    last_known_mod = get_last_modified()
    
    while True:
        try:
            current_mod = get_last_modified()
            if current_mod and (last_known_mod is None or current_mod > last_known_mod):
                run_export()
                last_known_mod = current_mod
            time.sleep(CHECK_INTERVAL)
        except Exception as e:
            print(f"Error: {e}")
            time.sleep(CHECK_INTERVAL)

if __name__ == "__main__":
    start_watching()
