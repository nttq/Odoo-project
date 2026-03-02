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

def export_website():
    try:
        conn = psycopg2.connect(dbname=DB_NAME, user=DB_USER, password=DB_PASS, host=DB_HOST, port=DB_PORT)
        cur = conn.cursor()

        # Export Views
        cur.execute("SELECT key, arch_db, name FROM ir_ui_view WHERE website_id = %s", (WEBSITE_ID,))
        views = cur.fetchall()

        xml_content = '<?xml version="1.0" encoding="utf-8"?>\n<odoo>\n'
        for key, arch_db, name in views:
            if not key: continue
            
            # arch_db is often a dict in Odoo 17+ (JSONB) or string
            if isinstance(arch_db, dict):
                arch = arch_db.get('en_US', '') or arch_db.get('en_GB', '') or next(iter(arch_db.values()))
            else:
                try:
                    data = json.loads(arch_db)
                    arch = data.get('en_US', '') or next(iter(data.values()))
                except:
                    arch = arch_db

            # Clean up the arch string for XML
            arch = arch.replace('<?xml version="1.0"?>', '')
            
            # Determine inheritance
            base_key = key.split('.')[1] if '.' in key else key
            inherit_id = key if '.' in key else f"website.{key}"

            xml_content += f"    <!-- View: {name} ({key}) -->\n"
            xml_content += f"    <template id=\"custom_{base_key.replace('-', '_')}\" name=\"{name}\" inherit_id=\"{inherit_id}\">\n"
            xml_content += f"        <xpath expr=\".\" position=\"replace\">\n"
            xml_content += f"            {arch}\n"
            xml_content += f"        </xpath>\n"
            xml_content += f"    </template>\n\n"

        xml_content += "</odoo>"

        output_path = r"C:\Odoo\odoo\addons\custom_website\views\website_templates.xml"
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(xml_content)

        # Export Menus
        cur.execute("SELECT name, url, sequence FROM website_menu WHERE website_id = %s ORDER BY sequence", (WEBSITE_ID,))
        menus = cur.fetchall()

        menu_xml = '<?xml version="1.0" encoding="utf-8"?>\n<odoo>\n    <data noupdate="1">\n'
        for name_json, url, sequence in menus:
            if isinstance(name_json, dict):
                name = name_json.get('en_US', '') or next(iter(name_json.values()))
            else:
                try:
                    name_data = json.loads(name_json)
                    name = name_data.get('en_US', '') or next(iter(name_data.values()))
                except:
                    name = name_json
            
            clean_name = "".join(c for c in name if c.isalnum() or c==' ').strip().replace(' ', '_').lower()
            menu_id = f"menu_{clean_name}_{sequence}"
            menu_xml += f"        <record id=\"{menu_id}\" model=\"website.menu\">\n"
            menu_xml += f"            <field name=\"name\">{name}</field>\n"
            menu_xml += f"            <field name=\"url\">{url}</field>\n"
            menu_xml += f"            <field name=\"sequence\">{sequence}</field>\n"
            menu_xml += f"            <field name=\"website_id\" ref=\"website.default_website\"/>\n"
            menu_xml += f"        </record>\n\n"
        menu_xml += "    </data>\n</odoo>"

        menu_output_path = r"C:\Odoo\odoo\addons\custom_website\data\website_data.xml"
        os.makedirs(os.path.dirname(menu_output_path), exist_ok=True)
        with open(menu_output_path, "w", encoding="utf-8") as f:
            f.write(menu_xml)

        cur.close()
        conn.close()
        print("Export completed successfully!")
    except Exception as e:
        print(f"Error during export: {e}")

if __name__ == "__main__":
    export_website()
