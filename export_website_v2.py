import psycopg2
import os
import json

# Database connection details
DB_NAME = "odoo"
DB_USER = "odoo"
DB_PASS = "odoo"
DB_HOST = "localhost"
DB_PORT = "5432"
WEBSITE_ID = 1

def export_website_force_vi():
    try:
        conn = psycopg2.connect(dbname=DB_NAME, user=DB_USER, password=DB_PASS, host=DB_HOST, port=DB_PORT)
        cur = conn.cursor()

        # Export Views
        cur.execute("SELECT key, arch_db, name FROM ir_ui_view WHERE website_id = %s OR (key = 'website.homepage' AND website_id IS NULL)", (WEBSITE_ID,))
        views = cur.fetchall()

        xml_content = '<?xml version="1.0" encoding="utf-8"?>\n<odoo>\n'
        for key, arch_db, name in views:
            if not key: continue
            
            arch = ""
            if isinstance(arch_db, dict):
                arch = arch_db.get('vi_VN') or arch_db.get('en_US') or next(iter(arch_db.values()))
            else:
                try:
                    data = json.loads(arch_db)
                    arch = data.get('vi_VN') or data.get('en_US') or next(iter(data.values()))
                except:
                    arch = arch_db

            arch = arch.replace('<?xml version="1.0"?>', '')
            
            base_key = key.split('.')[1] if '.' in key else key
            clean_id = base_key.replace('-', '_').replace('0_', '').replace('1_', '')
            inherit_id = key if '.' in key else f"website.{key}"

            xml_content += f"    <!-- View: {name} ({key}) -->\n"
            xml_content += f'    <template id="custom_{clean_id}" name="{name}" inherit_id="{inherit_id}">\n'
            xml_content += f'        <xpath expr="." position="replace">\n'
            xml_content += f"            {arch}\n"
            xml_content += f"        </xpath>\n"
            xml_content += f"    </template>\n\n"

        xml_content += "</odoo>"

        output_path = r"C:\Odoo\odoo\addons\custom_website\views\website_templates.xml"
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(xml_content)

        print("Forced Export completed successfully!")
        cur.close()
        conn.close()
    except Exception as e:
        print(f"Error during export: {e}")

if __name__ == "__main__":
    export_website_force_vi()
