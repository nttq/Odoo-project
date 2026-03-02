
import psycopg2
import json

# Database connection details
DB_NAME = "odoo"
DB_USER = "odoo"
DB_PASS = "odoo"
DB_HOST = "localhost"
DB_PORT = "5432"

def patch_homepage():
    try:
        conn = psycopg2.connect(dbname=DB_NAME, user=DB_USER, password=DB_PASS, host=DB_HOST, port=DB_PORT)
        cur = conn.cursor()

        new_arch = """<t name="Homepage" t-name="website.homepage">
    <t t-call="website.layout" pageName.f="homepage">
        <div id="wrap" class="oe_structure"><section class="s_cover parallax s_parallax_is_fixed o_cc o_cc5 pt232 pb232" data-scroll-background-ratio="1" data-snippet="s_cover">
        <span class="s_parallax_bg oe_img_bg" style="background-image: url('/web/image/website.s_cover_default_image'); background-position: 50% 75%;"/>
        <div class="o_we_bg_filter bg-black-50"/>
        <div class="container s_allow_columns">
            <h1 class="display-3" style="text-align: center;">Mỗi ngày một chút yêu thương dành cho làn da.</h1>
            <p class="lead" style="text-align: center;">Chúng tôi chuyên cung cấp mỹ phẩm chính hãng, cập nhật xu hướng mới nhất với mức giá hợp lý.<br/> Từ skincare đến makeup, tất cả đều được chọn lọc kỹ càng để mang đến trải nghiệm tốt nhất cho bạn.</p>
            <p style="text-align: center;">Theo đuổi phong cách nào cũng được – miễn là bạn cảm thấy tự tin!</p>
        </div>
    </section></div>
    </t>
</t>"""
        
        # Update Database directly
        cur.execute("UPDATE ir_ui_view SET arch_db = jsonb_set(arch_db, '{en_US}', %s::jsonb), active = TRUE WHERE key = '0_website.homepage_configurator_pages_landing' AND website_id = 1", (json.dumps(new_arch),))
        conn.commit()
        
        print("Successfully patched Homepage in Database!")
        cur.close()
        conn.close()
    except Exception as e:
        print(f"Error patching database: {e}")

if __name__ == "__main__":
    patch_homepage()
