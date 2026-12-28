"""Guide assumptions, numerical examples and calculator copy. Temperatures are °C."""
from html import escape
from decimal import Decimal, ROUND_HALF_UP

GUIDE = 'resources/mtc-heating-power-calculation-guide.html'
TOOL = 'tools/mtc-power-calculator.html'
MODIFIED = '2026-12-28'
# Limits from section 1 of the guide. Gaps require engineering review.
BANDS = [
    dict(lo=40, hi=99, default=1.35, choices=[1.30, 1.35]),
    dict(lo=100, hi=180, default=1.45, choices=[1.45, 1.50]),
    dict(lo=200, hi=320, default=1.60, choices=[1.60, 1.65, 1.70, 1.75]),
]
EXAMPLES = {'a': [1200, 25, 95, 30], 'b': [800, 25, 220, 60]}
STEEL = 0.46

# Automatic mode, link text, FAQ question, explanation, range disclaimer, table title.
COPY = {
    'zh': ('按指南自动选择', '复算示例', '热损失系数 K 如何选择？',
           'K 与指南中的 S 相同。默认值分别用于带隔热板的水温模具、加压水和导热油。选择对应温区内的系数即可复算。',
           '表中为估算热负荷。自动推荐仅覆盖部分标准档位，超范围或多区方案请工程师核实。', '模具预热负荷估算'),
    'en': ('Auto · guide', 'Recalculate example', 'How is the heat-loss factor K selected?',
           'K is the guide’s S. The three defaults cover insulated water molds, pressurized water and thermal oil respectively. Choose a factor within the applicable band.',
           'Loads are estimates. Automatic selection covers a subset of standard sizes. Ask an engineer to check larger or multi-zone systems.', 'Estimated mold heating load'),
    'ko': ('가이드 자동 설정', '예제 다시 계산', '열손실 계수 K는 어떻게 선택하나요?',
           'K는 가이드의 S입니다. 기본값은 각각 단열 수식 금형, 가압수, 열매유 조건에 해당합니다. 해당 온도 범위에서 계수를 선택하세요.',
           '열부하는 추정값입니다. 일부 표준 용량만 자동 추천하므로 범위 초과 또는 다중 구역은 엔지니어에게 문의하세요.', '금형 예열 부하 추정값'),
    'es': ('Auto · guía', 'Recalcular ejemplo', '¿Cómo se elige el factor de pérdidas K?',
           'K equivale a S en la guía. Los valores corresponden a moldes aislados con agua, agua presurizada y aceite térmico, respectivamente. Elija un factor del intervalo aplicable.',
           'La carga es estimada. La selección automática cubre solo algunos tamaños estándar. Consulte a ingeniería para equipos mayores o multizona.', 'Carga térmica estimada del molde'),
    'vi': ('Tự động theo hướng dẫn', 'Tính lại ví dụ', 'Cách chọn hệ số tổn thất nhiệt K?',
           'K là S trong hướng dẫn. Các giá trị mặc định lần lượt dùng cho khuôn nước có cách nhiệt, nước áp lực và dầu tải nhiệt. Chọn hệ số trong dải tương ứng.',
           'Tải nhiệt là giá trị ước tính. Công cụ chỉ chọn một số mức công suất tiêu chuẩn. Hãy nhờ kỹ sư kiểm tra khi vượt dải hoặc dùng nhiều vùng.', 'Tải nhiệt ước tính khi gia nhiệt khuôn'),
    'th': ('อัตโนมัติตามคู่มือ', 'คำนวณตัวอย่างอีกครั้ง', 'เลือกตัวคูณการสูญเสียความร้อน K อย่างไร',
           'K คือค่า S ในคู่มือ ค่าเริ่มต้นใช้กับแม่พิมพ์ระบบน้ำที่มีฉนวน น้ำแรงดันสูง และน้ำมันถ่ายเทความร้อนตามลำดับ เลือกค่าตามช่วงอุณหภูมิ',
           'ภาระความร้อนเป็นค่าประมาณ ระบบเลือกเฉพาะขนาดมาตรฐานบางรุ่น หากเกินช่วงหรือใช้หลายโซนให้วิศวกรตรวจสอบ', 'ค่าประมาณภาระความร้อนในการอุ่นแม่พิมพ์'),
    'id': ('Otomatis sesuai panduan', 'Hitung ulang contoh', 'Bagaimana memilih faktor kehilangan panas K?',
           'K sama dengan S dalam panduan. Nilai bawaan berlaku untuk cetakan berinsulasi dengan air, air bertekanan dan oli termal secara berurutan. Pilih faktor sesuai rentang suhu.',
           'Beban ini berupa estimasi. Hanya sebagian ukuran standar yang dipilih otomatis. Hubungi teknisi untuk kapasitas di luar rentang atau beberapa zona.', 'Perkiraan beban pemanasan cetakan'),
    'ms': ('Auto ikut panduan', 'Kira semula contoh', 'Bagaimana memilih faktor kehilangan haba K?',
           'K ialah S dalam panduan. Nilai lalai masing-masing untuk acuan bertebat dengan air, air bertekanan dan minyak terma. Pilih faktor dalam julat suhu yang sesuai.',
           'Beban ini ialah anggaran. Hanya sesetengah saiz standard dipilih secara automatik. Rujuk jurutera untuk saiz di luar julat atau berbilang zon.', 'Anggaran beban pemanasan acuan'),
    'hi': ('गाइड के अनुसार स्वतः', 'उदाहरण फिर से गणना करें', 'ऊष्मा हानि गुणांक K कैसे चुनें?',
           'K गाइड में दिए गए S के बराबर है। डिफ़ॉल्ट मान क्रमशः इन्सुलेटेड जल मोल्ड, दबावयुक्त पानी और थर्मल ऑयल के लिए हैं। तापमान सीमा के अनुसार गुणांक चुनें।',
           'भार अनुमानित है। केवल कुछ मानक क्षमताएँ स्वतः चुनी जाती हैं। सीमा से बाहर या कई ज़ोन के लिए इंजीनियर से जाँच कराएँ।', 'मोल्ड गर्म करने का अनुमानित भार'),
    'ar': ('تلقائي حسب الدليل', 'أعد حساب المثال', 'كيف أختار معامل فقد الحرارة K؟',
           'يرمز K إلى S في الدليل. تنطبق القيم الافتراضية بالترتيب على القوالب المعزولة بالماء والماء المضغوط والزيت الحراري. اختر المعامل ضمن نطاق الحرارة المناسب.',
           'الحمل تقديري. يقتصر الاختيار التلقائي على بعض القدرات القياسية. استشر المهندس عند تجاوز النطاق أو تعدد المناطق.', 'الحمل التقديري لتسخين القالب'),
    'tr': ('Kılavuza göre otomatik', 'Örneği yeniden hesapla', 'Isı kaybı katsayısı K nasıl seçilir?',
           'K, kılavuzdaki S değeridir. Varsayılan değerler sırasıyla yalıtımlı sulu kalıplar, basınçlı su ve kızgın yağ içindir. Sıcaklık aralığına uygun katsayıyı seçin.',
           'Isı yükü tahminidir. Otomatik seçim yalnızca bazı standart güçleri kapsar. Aralık dışı ve çok bölgeli sistemleri mühendise doğrulatın.', 'Tahmini kalıp ısıtma yükü'),
}


def factor(temp):
    return next(b['default'] for b in BANDS if b['lo'] <= temp <= b['hi'])


def rule():
    return ' · '.join(f"{b['lo']}–{b['hi']}°C × {b['default']:.2f}" for b in BANDS)


def examples(lang, guide):
    tag = 'a' if guide else 'button'
    links = []
    for key, (mass, start, target, minutes) in EXAMPLES.items():
        attr = (f'href="../{TOOL}#example-{key}" data-action="example_{key}"' if guide
                else f'type="button" data-example="{key}"')
        links.append(f'<{tag} class="market-link-chip" {attr}>{escape(COPY[lang][1])} {key.upper()} <bdi>{mass} kg · {target}°C</bdi></{tag}>')
    return '<div data-guide-action style="display:flex;flex-wrap:wrap;gap:8px;margin:12px 0">' + ''.join(links) + '</div>'


def load_table(lang):
    # Show the formula result only. Commercial tiers depend on circuit design.
    c = COPY[lang]
    curves = [(80, 45), (140, 45), (240, 60)]
    headings = ['kg'] + [f'{t}°C · {m} min · K={factor(t):.2f}' for t, m in curves]
    table = '<tr>' + ''.join(f'<th scope="col">{h}</th>' for h in headings) + '</tr>'
    rows = []
    for kg in [300, 600, 1000, 1500, 2500]:
        cells = []
        for target, minutes in curves:
            if kg == 2500 and target == 240:
                minutes = 90
            val = kg * Decimal(str(STEEL)) * (target - 25) * Decimal(str(factor(target))) / (60 * minutes)
            label = str(val.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)) + ' kW'
            cells.append(f'<td>{label}{" (90 min)" if minutes == 90 else ""}</td>')
        rows.append(f'<tr><th scope="row">{kg}</th>{"".join(cells)}</tr>')
    return (f'<h2>3. {c[5]} (kW)</h2><p dir="ltr">H13 · c = {STEEL} kJ/(kg·°C) · T₁ = 25°C</p>'
            f'<p>{c[4]}</p><div class="table-wrap"><table class="spec-table" dir="ltr">'
            f'<thead>{table}</thead><tbody>{"".join(rows)}</tbody></table></div>')
