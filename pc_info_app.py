#!/usr/bin/env python3
"""
PC & Mac Info App
-----------------
تطبيق سطر أوامر لعرض معلومات وأسعار الـ Hardware والـ Software
مع قسم خاص بشركة Apple وأجهزة Mac.

التشغيل:      python pc_info_app.py
المتطلبات:    Python 3.9+ (مكتبات جاهزة فقط، لا يحتاج تثبيت أي شيء)

ملاحظة مهمة عن الأسعار:
  - الأسعار بالدولار الأمريكي (USD).
  - "verified": True  = سعر معلن رسمياً من المصدر وقت كتابة الملف (ديسمبر 2026).
  - "verified": False = تقدير تقريبي لمتوسط السوق، وبيتغير حسب البلد والمتجر.
  - أسعار الرام والـ SSD متقلبة في 2026 بسبب أزمة الذاكرة.
  تقدر تعدل أي رقم من الملف pc_data.json (بيتعمل بالأمر: export).
"""

import csv
import json
import os
import sys
from datetime import date

DATA_FILE = "pc_data.json"
LAST_UPDATE = "2026-12-04"

# ----------------------------------------------------------------------------
# البيانات
# ----------------------------------------------------------------------------

HARDWARE = [
    {"cat": "CPU", "name": "Intel Core Ultra 5 / 7 / 9 (Arrow Lake)",
     "specs": "حتى 24 نواة، NPU مدمج للذكاء الاصطناعي، مقبس LGA1851",
     "min": 200, "max": 590, "verified": False,
     "note": "مناسب للألعاب والعمل؛ يحتاج لوحة أم Z890 أو B860"},
    {"cat": "CPU", "name": "AMD Ryzen 7 9800X3D / Ryzen 9 9950X",
     "specs": "معمارية Zen 5، 8-16 نواة، مقبس AM5، ذاكرة 3D V-Cache",
     "min": 360, "max": 650, "verified": False,
     "note": "الأفضل غالباً في الألعاب (فئة X3D) والإنتاجية (9950X)"},
    {"cat": "GPU", "name": "NVIDIA GeForce RTX 50 Series (5060 Ti - 5090)",
     "specs": "معمارية Blackwell، ذاكرة GDDR7، DLSS 4",
     "min": 430, "max": 2000, "verified": False,
     "note": "5090 للمحترفين؛ 5060 Ti أفضل قيمة لـ 1440p"},
    {"cat": "GPU", "name": "AMD Radeon RX 9000 Series (9060 XT - 9070 XT)",
     "specs": "معمارية RDNA 4، FSR 4، ذاكرة GDDR6",
     "min": 300, "max": 700, "verified": False,
     "note": "سعر/أداء ممتاز في الألعاب التقليدية"},
    {"cat": "RAM", "name": "DDR5 16GB (2x8) - 64GB (2x32)",
     "specs": "سرعات 5600-8000 MT/s، تردد أعلى = أداء أعلى مع Ryzen/Intel الجديد",
     "min": 70, "max": 350, "verified": False,
     "note": "أسعار الذاكرة مرتفعة ومتقلبة في 2026؛ قارن قبل الشراء"},
    {"cat": "Storage", "name": "NVMe SSD Gen4 (500GB - 2TB)",
     "specs": "قراءة حتى 7,400 MB/s",
     "min": 45, "max": 200, "verified": False,
     "note": "الخيار الأفضل للنظام والألعاب من حيث القيمة"},
    {"cat": "Storage", "name": "NVMe SSD Gen5 (1TB - 4TB)",
     "specs": "قراءة حتى 14,000 MB/s، يحتاج تبريد جيد",
     "min": 110, "max": 520, "verified": False,
     "note": "فرق الأداء في الاستخدام اليومي صغير مقارنة بـ Gen4"},
    {"cat": "Motherboard", "name": "ATX / mATX (B850, X870E, Z890)",
     "specs": "دعم DDR5 وPCIe 5.0 وWi-Fi 7 على الفئات الأعلى",
     "min": 120, "max": 600, "verified": False,
     "note": "اختار حسب نوع المعالج؛ المقبس لازم يتطابق"},
    {"cat": "PSU", "name": "Power Supply 650W - 1200W (80+ Gold)",
     "specs": "ATX 3.1، موصل 12V-2x6 لكروت RTX 50",
     "min": 80, "max": 280, "verified": False,
     "note": "لا توفر على الباور؛ هو اللي بيحمي باقي القطع"},
    {"cat": "Cooling", "name": "Air cooler / AIO 240-360mm",
     "specs": "مبرد هوائي أو مائي مغلق",
     "min": 35, "max": 220, "verified": False,
     "note": "المبرد الهوائي الجيد كافي لمعظم المعالجات"},
    {"cat": "Case", "name": "ATX Mid-Tower",
     "specs": "تدفق هواء جيد، مساحة لكرت طويل",
     "min": 60, "max": 200, "verified": False,
     "note": "اختار علبة بمروحتين أماميتين على الأقل"},
    {"cat": "Monitor", "name": "1440p 165-240Hz / 4K 144Hz",
     "specs": "IPS / OLED / VA",
     "min": 180, "max": 1100, "verified": False,
     "note": "شاشات OLED أفضل ألواناً لكن عرضة للحرق مع الصور الثابتة"},
]

SOFTWARE = [
    {"cat": "OS", "name": "Windows 11 (الإصدار 25H2 / 26H1)",
     "specs": "دعم Copilot+ PC، NPU، تحديثات سنوية",
     "min": 0, "max": 199, "verified": False,
     "note": "الدعم عن Windows 10 انتهى؛ الترخيص Home ~139$ وPro ~199$"},
    {"cat": "OS", "name": "macOS 27 (Golden Gate)",
     "specs": "Apple Intelligence + Siri AI، دعم اللمس على أجهزة MacBook Pro الجديدة",
     "min": 0, "max": 0, "verified": True,
     "note": "مجاني مع أجهزة Mac؛ آخر تحديث ظاهر: 27.3 (تجريبي وقت الكتابة)"},
    {"cat": "OS", "name": "Ubuntu 26.04 LTS",
     "specs": "دعم طويل المدى (5 سنوات)، مجاني ومفتوح المصدر",
     "min": 0, "max": 0, "verified": False,
     "note": "ممتاز للبرمجة والخوادم والتعلم"},
    {"cat": "IDE", "name": "Visual Studio Code",
     "specs": "محرر خفيف مع إضافات لكل اللغات",
     "min": 0, "max": 0, "verified": True, "note": "مجاني"},
    {"cat": "IDE", "name": "JetBrains IDEs (PyCharm, IntelliJ, WebStorm)",
     "specs": "بيئات تطوير متكاملة",
     "min": 0, "max": 250, "verified": False,
     "note": "نسخ Community مجانية؛ الاشتراك السنوي للنسخ الكاملة. الطلاب بياخدوا ترخيص مجاني"},
    {"cat": "Design", "name": "Adobe Creative Cloud / Canva Pro / Figma",
     "specs": "تصميم ومونتاج وواجهات",
     "min": 0, "max": 660, "verified": False,
     "note": "Figma وCanva عندهم خطط مجانية؛ Adobe اشتراك سنوي"},
    {"cat": "Office", "name": "Microsoft 365 / Google Workspace / LibreOffice",
     "specs": "حزم مكتبية",
     "min": 0, "max": 100, "verified": False,
     "note": "LibreOffice مجاني تماماً"},
    {"cat": "Security", "name": "Microsoft Defender / Bitdefender / Malwarebytes",
     "specs": "حماية من الفيروسات",
     "min": 0, "max": 60, "verified": False,
     "note": "Defender المدمج كافي لمعظم المستخدمين"},
    {"cat": "Game Dev", "name": "Unity / Unreal Engine 5 / Godot 4",
     "specs": "محركات ألعاب",
     "min": 0, "max": 0, "verified": False,
     "note": "Godot مفتوح المصدر؛ Unity وUnreal مجانيين تحت حد معين من الأرباح"},
]

APPLE_MACS = [
    {"cat": "Mac", "name": "MacBook Neo",
     "specs": "شريحة A19 Pro، الفئة الاقتصادية من Apple",
     "min": None, "max": None, "verified": False,
     "note": "السعر غير مؤكد في المصادر؛ راجع apple.com"},
    {"cat": "Mac", "name": "MacBook Air 13-inch (M5)",
     "specs": "شريحة M5، تخزين 512GB كبداية، Wi-Fi 7، شريحة N1",
     "min": 1099, "max": None, "verified": True,
     "note": "أُطلق مارس 2026؛ خصم 100$ للتعليم؛ الألوان: Sky Blue, Midnight, Starlight, Silver"},
    {"cat": "Mac", "name": "MacBook Air 15-inch (M5)",
     "specs": "نفس مواصفات الـ 13 بشاشة أكبر",
     "min": 1299, "max": None, "verified": True,
     "note": "أُطلق مارس 2026؛ التحديث التالي (M6) متوقع بداية 2027"},
    {"cat": "Mac", "name": "MacBook Pro 14/16-inch (M5 Pro / M5 Max)",
     "specs": "شاشة PROLED XDR، لمس لأول مرة على Mac، Dynamic Island، "
              "حتى 128GB ذاكرة و16TB تخزين، Thunderbolt 5، كاميرا 12MP، بطارية حتى 24 ساعة",
     "min": None, "max": None, "verified": False,
     "note": "أُعلن 28 أكتوبر 2026؛ السعر الرسمي غير موجود في بياناتي؛ راجع apple.com"},
    {"cat": "Mac", "name": "Mac mini",
     "specs": "سطح مكتب صغير؛ شريحة سلسلة M",
     "min": 799, "max": None, "verified": True,
     "note": "السعر ارتفع إلى 799$ وأُلغي خيار 256GB؛ موديلات M5 Pro وM6 قيد التطوير"},
    {"cat": "Mac", "name": "Mac Studio",
     "specs": "سطح مكتب احترافي لأحمال AI والمونتاج",
     "min": None, "max": None, "verified": False,
     "note": "تم تقليل خيارات الرام العالية بسبب أزمة الذاكرة؛ التحديث مرتبط بتوفر الذاكرة"},
    {"cat": "Mac", "name": "iMac (M4, 2024)",
     "specs": "جهاز مكتبي متكامل مع شاشة 24 بوصة",
     "min": None, "max": None, "verified": False,
     "note": "عمره سنتين وسعره زاد؛ تحديث متوقع لاحقاً — ليس وقتاً مناسباً للشراء"},
]

APPLE_CHIPS = [
    ("M5", "مارس 2026", "3nm (N3P)", "MacBook Air, MacBook Pro 14 الأساسي"),
    ("M5 Pro / M5 Max", "أكتوبر 2026", "3nm", "MacBook Pro 14/16 الجديد"),
    ("M6", "متوقع 2027", "2nm (N2)", "MacBook Air وMac mini القادم"),
    ("A19 Pro", "2025-2026", "3nm", "iPhone وMacBook Neo"),
]

APPLE_NEWS = [
    "آخر MacBook Pro: أُعلن 28 أكتوبر 2026 بشاشة PROLED XDR ولمس وشريحة M5 Pro/Max.",
    "macOS 27 'Golden Gate' هو النظام الحالي، والإصدار 27.3 في مرحلة الاختبار.",
    "MacBook Air بشريحة M6 متوقع بداية 2027 (غير مؤكد رسمياً).",
    "Mac mini وMac Studio الجديدين مرتبطان بتوفر الذاكرة.",
    "MacBook Air OLED: 2028 كأقرب موعد (إشاعات).",
]

# ----------------------------------------------------------------------------
# أدوات مساعدة
# ----------------------------------------------------------------------------

def load_data():
    """لو في ملف pc_data.json بيتقرأ منه بدل البيانات الافتراضية."""
    global HARDWARE, SOFTWARE, APPLE_MACS
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, encoding="utf-8") as f:
                d = json.load(f)
            HARDWARE = d.get("hardware", HARDWARE)
            SOFTWARE = d.get("software", SOFTWARE)
            APPLE_MACS = d.get("apple", APPLE_MACS)
            print(f"[تم تحميل البيانات من {DATA_FILE}]")
        except (json.JSONDecodeError, OSError) as e:
            print(f"تعذر قراءة {DATA_FILE}: {e}. هنستخدم البيانات الافتراضية.")


def price_text(item):
    lo, hi = item["min"], item["max"]
    if lo is None and hi is None:
        return "غير متوفر — راجع الموقع الرسمي"
    if lo == 0 and hi == 0:
        return "مجاني"
    if hi is None:
        txt = f"يبدأ من ${lo:,}"
    elif lo == hi:
        txt = f"${lo:,}"
    else:
        txt = f"${lo:,} - ${hi:,}"
    return txt + ("" if item.get("verified") else " (تقديري)")


def show_item(item, idx=None):
    head = f"{idx}. " if idx is not None else ""
    print(f"\n{head}{item['name']}  [{item['cat']}]")
    print(f"   المواصفات : {item['specs']}")
    print(f"   السعر     : {price_text(item)}")
    print(f"   ملاحظة    : {item['note']}")


def show_list(items, title):
    print(f"\n{'=' * 60}\n{title}\n{'=' * 60}")
    for i, it in enumerate(items, 1):
        show_item(it, i)
    print()


def pick_category(items):
    cats = sorted({i["cat"] for i in items})
    print("الأقسام:", " | ".join(cats))
    c = input("اكتب اسم القسم (أو Enter لعرض الكل): ").strip().lower()
    if not c:
        return items
    return [i for i in items if i["cat"].lower() == c]


def search(term):
    term = term.lower()
    pool = HARDWARE + SOFTWARE + APPLE_MACS
    found = [i for i in pool
             if term in i["name"].lower() or term in i["specs"].lower()
             or term in i["note"].lower() or term in i["cat"].lower()]
    if not found:
        print("مفيش نتائج.")
        return
    show_list(found, f"نتائج البحث عن: {term}")


def budget_plan():
    """يقسم ميزانية بناء PC على القطع بنسب شائعة."""
    try:
        budget = float(input("الميزانية بالدولار: "))
    except ValueError:
        print("اكتب رقم صحيح.")
        return
    if budget < 500:
        print("أقل من 500$ صعب تبني جهاز مناسب؛ فكر في جهاز مستعمل أو Mini PC.")
        return
    split = [("GPU", 0.35), ("CPU", 0.20), ("Motherboard", 0.10), ("RAM", 0.09),
             ("Storage", 0.08), ("PSU", 0.07), ("Case", 0.06), ("Cooling", 0.05)]
    print(f"\nتوزيع مقترح لميزانية ${budget:,.0f}:")
    for name, pct in split:
        print(f"  {name:<12} {pct * 100:>4.0f}%   ≈ ${budget * pct:,.0f}")
    print("\nتوزيع تقريبي كنقطة بداية. لو الجهاز للبرمجة أكثر من الألعاب،"
          "\nزود الرام والمعالج وقلل نسبة الكرت.")


def compare():
    pool = HARDWARE + SOFTWARE + APPLE_MACS
    for i, it in enumerate(pool, 1):
        print(f"{i:>2}. {it['name']}")
    try:
        a = pool[int(input("رقم العنصر الأول: ")) - 1]
        b = pool[int(input("رقم العنصر الثاني: ")) - 1]
    except (ValueError, IndexError):
        print("اختيار غير صحيح.")
        return
    for key, label in (("name", "الاسم"), ("specs", "المواصفات"), ("note", "ملاحظة")):
        print(f"\n{label}:\n  A: {a[key]}\n  B: {b[key]}")
    print(f"\nالسعر:\n  A: {price_text(a)}\n  B: {price_text(b)}")


def export_data():
    payload = {"updated": LAST_UPDATE, "hardware": HARDWARE,
               "software": SOFTWARE, "apple": APPLE_MACS}
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)
    with open("pc_data.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["category", "name", "specs", "min_usd", "max_usd", "verified", "note"])
        for it in HARDWARE + SOFTWARE + APPLE_MACS:
            w.writerow([it["cat"], it["name"], it["specs"], it["min"],
                        it["max"], it.get("verified", False), it["note"]])
    print(f"تم الحفظ: {DATA_FILE} و pc_data.csv")


def apple_menu():
    while True:
        print("\n--- قسم Apple ---")
        print("1) أجهزة Mac   2) شرائح Apple Silicon   3) آخر الأخبار   0) رجوع")
        c = input("اختيارك: ").strip()
        if c == "1":
            show_list(APPLE_MACS, "أجهزة Mac")
        elif c == "2":
            print(f"\n{'الشريحة':<18}{'الإصدار':<16}{'التصنيع':<14}الأجهزة")
            for row in APPLE_CHIPS:
                print(f"{row[0]:<18}{row[1]:<16}{row[2]:<14}{row[3]}")
        elif c == "3":
            print()
            for n in APPLE_NEWS:
                print(" -", n)
        elif c == "0":
            return


def main():
    load_data()
    menu = """
=========== PC & Mac Info ===========
1) Hardware (القطع والأسعار)
2) Software (الأنظمة والبرامج)
3) Apple & Mac
4) بحث
5) مقارنة بين عنصرين
6) توزيع ميزانية لبناء PC
7) تصدير البيانات (JSON + CSV)
0) خروج
====================================="""
    print(f"آخر تحديث للبيانات: {LAST_UPDATE}  |  اليوم: {date.today()}")
    while True:
        print(menu)
        c = input("اختيارك: ").strip()
        if c == "1":
            show_list(pick_category(HARDWARE), "Hardware")
        elif c == "2":
            show_list(pick_category(SOFTWARE), "Software")
        elif c == "3":
            apple_menu()
        elif c == "4":
            search(input("كلمة البحث: ").strip())
        elif c == "5":
            compare()
        elif c == "6":
            budget_plan()
        elif c == "7":
            export_data()
        elif c == "0":
            print("مع السلامة.")
            sys.exit(0)
        else:
            print("اختيار غير موجود.")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nمع السلامة.")
