import psycopg2
import os
import json
import re

# Database connection details
DB_NAME = "odoo"
DB_USER = "odoo"
DB_PASS = "odoo"
DB_HOST = "localhost"
DB_PORT = "5432"
WEBSITE_ID = 1

def clean_and_export_menus():
    try:
        conn = psycopg2.connect(dbname=DB_NAME, user=DB_USER, password=DB_PASS, host=DB_HOST, port=DB_PORT)
        cur = conn.cursor()

        cur.execute("""
            SELECT name, url, sequence 
            FROM website_menu 
            WHERE website_id = %s AND url != '#'
            ORDER BY sequence
        """, (WEBSITE_ID,))
        menus = cur.fetchall()

        seen_urls = set()
        unique_menus = []
        for name_json, url, sequence in menus:
            if url not in seen_urls:
                if isinstance(name_json, dict):
                    name = name_json.get('en_US', '') or next(iter(name_json.values()))
                else:
                    try:
                        name_data = json.loads(name_json)
                        name = name_data.get('en_US', '') or next(iter(name_data.values()))
                    except:
                        name = name_json
                
                unique_menus.append((name, url, sequence))
                seen_urls.add(url)

        menu_xml = '<?xml version="1.0" encoding="utf-8"?>\n<odoo>\n    <data noupdate="1">\n'
        for name, url, sequence in unique_menus:
            clean_id = re.sub(r'[^a-zA-Z0-9]', '_', name.lower()).strip('_')
            menu_xml += f'        <record id="menu_{clean_id}_{sequence}" model="website.menu">\n'
            menu_xml += f'            <field name="name">{name}</field>\n'
            menu_xml += f'            <field name="url">{url}</field>\n'
            menu_xml += f'            <field name="sequence">{sequence}</field>\n'
            menu_xml += f'            <field name="website_id" ref="website.default_website"/>\n'
            menu_xml += f'        </record>\n\n'
        
        menu_xml += '    </data>\n</odoo>'

        output_path = r"C:\Odoo\odoo\addons\custom_website\data\website_data.xml"
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(menu_xml)

        print("Cleaned menu export completed successfully!")
        cur.close()
        conn.close()
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    clean_and_export_menus()
