"""Small, dated pilot. Edits are scoped by language and relative path."""
from html import escape
import re

UPDATED = '2026-12-26'
LEAD_FORM = re.compile(r'<form\b[^>]*class="[^"]*\blead-form\b[^"]*"[^>]*>.*?</form>', re.S)
MTC_PAGE = 'products/mold-temperature-controller.html'
# Reuse the contact fields without adding guide or calculator tracking.
CONTACT_ONLY = {('en', MTC_PAGE): '2026-12-27'}

# Place the next step directly after a relevant section. Keep the full title
# supplied by the editor (Thai words do not have reliable space boundaries).
GUIDE_ACTIONS = {
    ('th', 'resources/mtc-heating-power-calculation-guide.html'): (
        'คำนวณกำลังฮีตเตอร์แม่พิมพ์ (kW) พร้อมตัวอย่าง | BoYuan',
        'คำนวณกำลังฮีตเตอร์จากน้ำหนักแม่พิมพ์ วัสดุ อุณหภูมิเริ่มต้นและเป้าหมาย พร้อมตัวอย่างและเครื่องมือประเมินขนาดเครื่องควบคุมอุณหภูมิ',
        2, 'แม่พิมพ์ของคุณต้องใช้ฮีตเตอร์กี่ kW?',
        'ใส่น้ำหนักและวัสดุของแม่พิมพ์ อุณหภูมิเริ่มต้น อุณหภูมิเป้าหมาย และเวลาอุ่นแม่พิมพ์ เมื่อได้ผลแล้ว กดขอใบเสนอราคาเพื่อส่งข้อมูลให้วิศวกรตรวจสอบรุ่นและกำลังที่เหมาะสม',
        [('tool', 'คำนวณกำลังฮีตเตอร์', '../tools/mtc-power-calculator.html'),
         ('quote', 'สอบถามวิศวกร', 'เลือกเครื่องควบคุมอุณหภูมิแม่พิมพ์ตามกำลังฮีตเตอร์')]),
    ('th', 'resources/mtc-common-alarms-troubleshooting.html'): (
        'วิธีตรวจสอบสัญญาณเตือนเครื่องควบคุมอุณหภูมิแม่พิมพ์',
        'เทียบอาการและสาเหตุของสัญญาณเตือนเรื่องแรงดัน ปั๊ม และอุณหภูมิ พร้อมรายการข้อมูลที่ใช้แจ้งช่างหรือเลือกเครื่องทดแทน',
        2, 'ต้องการตรวจสอบเครื่องเดิมหรือหาเครื่องทดแทน?',
        'สำหรับเครื่องเดิม โปรดระบุรุ่น รหัสเตือน และอาการที่พบในช่องข้อความ หากต้องการเครื่องใหม่ ให้ระบุน้ำหนักแม่พิมพ์ อุณหภูมิเป้าหมาย และเวลาอุ่นที่ต้องการ',
        [('service', 'แจ้งปัญหาเครื่องเดิม', 'บริการหลังการขาย · ตรวจสอบรหัสเตือนเครื่องควบคุมอุณหภูมิแม่พิมพ์'),
         ('tool', 'คำนวณขนาดเครื่องใหม่', '../tools/mtc-power-calculator.html')]),
    ('es', 'resources/granulator-blade-sharpening-gap-maintenance.html'): (
        'Afilado y ajuste de cuchillas en molinos de plástico',
        'Consulta cómo revisar la holgura entre cuchillas fijas y móviles, cuándo afilarlas y qué datos enviar para cotizar repuestos o un molino nuevo.',
        2, '¿Necesitas cuchillas de repuesto o un molino nuevo?',
        'Para repuestos, indica el modelo del molino y las medidas de la cuchilla. Para elegir un equipo nuevo, indica el tipo de plástico, el tamaño de la pieza más grande y los kg/h que necesitas procesar.',
        [('parts', 'Cotizar cuchillas', 'Repuestos · Cuchillas para molino de plástico'),
         ('quote', 'Cotizar un molino nuevo', 'Equipo nuevo · Molino de plástico')]),
    ('tr', 'resources/industrial-voltage-frequency-export-guide.html'): (
        'Makine siparişinde voltaj, faz ve frekans kontrolü',
        '380 V, 415 V ve 440 V şebekeler için makine etiketini tesis verileriyle karşılaştırın. Teklif alırken ülke, gerilim, faz ve frekansı belirtin.',
        1, 'Makinenin etiketi tesisinizle uyumlu mu?',
        'Mesajınıza kurulum ülkesini, makine tipini, hat gerilimini, faz sayısını ve frekansı yazın. Örneğin, “Türkiye, plastik kırma makinesi, 400 V, 3 faz, 50 Hz”. Varsa etiketteki değerleri de ekleyin.',
        [('quote', 'Elektrik uyumunu kontrol ettirin', 'Teklif öncesi kontrol · Gerilim, faz ve frekans')]),
    ('th', 'resources/injection-molding-chiller-sizing-formula.html'): (
        'สูตรคำนวณและตารางเลือกขนาดชิลเลอร์สำหรับงานฉีดพลาสติก',
        'ดูตัวอย่างการคำนวณภาระความเย็นของเครื่องฉีดพลาสติก แล้วลองประเมินขนาดชิลเลอร์จากปริมาณการผลิตหรือแรงปิดแม่พิมพ์',
        2, 'ลองคำนวณจากข้อมูลเครื่องฉีดของคุณ',
        'เลือกวิธีคำนวณจากปริมาณการผลิตหรือแรงปิดแม่พิมพ์ ระบุอุณหภูมิน้ำที่ต้องการ หากต้องการระบายความร้อนน้ำมันไฮดรอลิกด้วย โปรดแจ้งในช่องข้อความเพื่อให้วิศวกรตรวจสอบภาระเพิ่มเติม',
        [('tool', 'ประเมินขนาดชิลเลอร์', '../tools/chiller-sizing-calculator.html')]),
    ('th', 'resources/air-cooled-vs-water-cooled-chiller-guide.html'): (
        'ชิลเลอร์ระบายความร้อนด้วยอากาศหรือน้ำ แบบไหนคุ้มกว่า?',
        'เปรียบเทียบค่าไฟ ค่าน้ำ ค่าดูแลรักษา และต้นทุนรวม 5 ปีของชิลเลอร์ระบายความร้อนด้วยอากาศและด้วยน้ำ พร้อมเครื่องมือประเมินขนาด',
        2, 'เทียบชิลเลอร์ทั้งสองแบบที่ภาระความเย็นเท่ากัน',
        'ใช้ข้อมูลการผลิตและอุณหภูมิน้ำชุดเดียวกันในการเปรียบเทียบ แจ้งอุณหภูมิบริเวณติดตั้งและระบุว่าโรงงานมีหอหล่อเย็นอยู่แล้วหรือไม่เมื่อขอใบเสนอราคา',
        [('tool', 'คำนวณขนาดชิลเลอร์', '../tools/chiller-sizing-calculator.html')])
}

TH_SELECTION_DATE = '2026-12-31'
TH_SELECTION = {('th', MTC_PAGE), ('th', 'resources/water-vs-oil-mtc-guide.html')}
PILOT = set(GUIDE_ACTIONS) | TH_SELECTION | {
    ('th', 'tools/mtc-power-calculator.html'),
    ('th', 'tools/chiller-sizing-calculator.html'),
    ('ko', MTC_PAGE),
}

CONTACT = {
    'vi': ('Nhập số điện thoại hoặc email để nhận phản hồi.', 'WhatsApp / Điện thoại (kèm mã quốc gia)', 'Email'),
    'id': ('Isi nomor telepon atau alamat email agar kami bisa membalas.', 'WhatsApp / Telepon (dengan kode negara)', 'Email'),
    'ms': ('Masukkan nombor telefon atau alamat e-mel untuk dihubungi.', 'WhatsApp / Telefon (dengan kod negara)', 'E-mel'),
    'hi': ('फ़ोन नंबर या ईमेल में से कोई एक भरें।', 'WhatsApp / फ़ोन (देश कोड सहित)', 'ईमेल'),
    'ar': ('أدخل رقم الهاتف أو البريد الإلكتروني لنتمكن من الرد.', 'واتساب أو الهاتف مع رمز الدولة', 'البريد الإلكتروني'),
    'en': ('Enter your email address or phone number with country code.', 'WhatsApp / Phone', 'Email address'),
    'th': ('กรอกเบอร์โทรศัพท์หรืออีเมลอย่างน้อยหนึ่งช่อง', 'WhatsApp / โทรศัพท์ (พร้อมรหัสประเทศ)', 'อีเมล'),
    'tr': ('Telefon veya e-posta bilgilerinden en az birini girin.', 'WhatsApp / Telefon (ülke koduyla)', 'E-posta'),
    'es': ('Indica al menos un teléfono o un correo electrónico.', 'WhatsApp / Teléfono con prefijo internacional', 'Correo electrónico'),
    'ko': ('전화번호와 이메일 중 하나 이상을 입력해 주세요.', 'WhatsApp / 전화번호 (국가번호 포함)', '이메일'),
}


def render_action(spec):
    _, _, _, heading, prompt, choices = spec
    buttons = []
    for index, (action, label, target) in enumerate(choices):
        cls = 'btn-outline' if index else 'btn-primary'
        attrs = f'data-action="{action}" class="btn {cls}"'
        if action == 'tool':
            buttons.append(f'<a {attrs} href="{escape(target)}">{escape(label)}</a>')
        else:
            buttons.append(f'<button type="button" {attrs} data-quote="{escape(target)}">{escape(label)}</button>')
    return f'''        <aside class="callout-box" data-guide-action aria-labelledby="guide-next">
          <h3 id="guide-next" style="margin-top:0">{escape(heading)}</h3>
          <p style="margin:8px 0 16px">{escape(prompt)}</p>
          <div style="display:flex;gap:10px;flex-wrap:wrap">{' '.join(buttons)}</div>
        </aside>'''


def english_contact_choice(match):
    # Only a second contact field in this same form can replace the phone.
    form = match[0]
    if 'name="email"' not in form:
        return form
    return re.sub(r'(<input\b[^>]*\bname="whatsapp"[^>]*) required\b', r'\1', form)


def pilot_forms(source, lang):
    page = re.search(r'<meta name="kt-page" content="([^"]+)"', source)
    if not page:
        return source
    key = (lang, page[1])
    if key not in PILOT and key not in CONTACT_ONLY:
        return source
    hint, phone, email = CONTACT[lang]

    def contact(match):
        form = match[0]
        phone_field = re.search(r'<div class="field"><input [^>]*name="whatsapp"[^>]*></div>', form)
        assert phone_field, page[1]
        wide = ' field-full' if 'form-grid' in form else ''
        help_text = f'<div class="text-sm{wide}" data-contact-hint>{escape(hint)}</div>'
        phone_input = f'<div class="field"><input type="tel" name="whatsapp" autocomplete="tel" aria-label="{escape(phone)}" placeholder="{escape(phone)}"></div>'
        email_input = f'<input type="email" name="email" autocomplete="email" aria-label="{escape(email)}" placeholder="{escape(email)}">'
        replacement = help_text + phone_input
        if wide and (lang == 'en' or key in TH_SELECTION):
            # Keep name and phone together on the first row of the desktop grid.
            form = form.replace('<div class="field">', help_text + '<div class="field">', 1)
            replacement = phone_input
        if 'name="email"' in form:
            form = re.sub(r'<input [^>]*name="email"[^>]*>', email_input, form, count=1)
        else:
            # The inline MTC card in the shared template has only a phone field.
            assert page[1] == MTC_PAGE and wide
            replacement += f'<div class="field field-full">{email_input}</div>'
        if key in TH_SELECTION and 'name="message"' not in form:
            # The shared compact dialog has no way to describe the mold.
            prompt = 'อุณหภูมิและจุดวัด น้ำหนักแม่พิมพ์ เวลาอุ่น หรืออัตราการไหล (ถ้าทราบ)'
            note = f'<div class="field"><textarea name="message" rows="2" aria-label="{prompt}" placeholder="{prompt}"></textarea></div>'
            assert '<button type="submit"' in form
            form = form.replace('<button type="submit"', note + '<button type="submit"', 1)
        return form.replace(phone_field[0], replacement, 1)

    result, count = LEAD_FORM.subn(contact, source)
    assert count == (2 if page[1] == MTC_PAGE else 1), page[1]
    if key in CONTACT_ONLY:
        return result
    root = re.search(r'<meta name="kt-root" content="([^"]+)"', result)[1]
    return result.replace('</body>', f'  <script defer src="{root}assets/js/buyer-actions.js?v=20261226"></script>\n</body>', 1)
