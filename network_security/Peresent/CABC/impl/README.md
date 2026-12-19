# CABC: پیاده‌سازی و شبیه‌سازی

پیاده‌سازی طرح امضای بی‌گواهی و احراز هویت میان‌دامنه‌ای مقالهٔ CABC (Feng و همکاران، FGCS 158، ۲۰۲۴) با پایتون خالص.

```bash
python tests/test_cabc.py   # پنج تست assert
python bench.py             # زمان‌بندی و شمارش عملیات
python sim.py               # منحنی اعتماد، حمله‌ها، نرخ دست‌دادن، شکل‌ها
python demo.py              # نمایش فارسی گام‌به‌گام
```

خروجی‌ها در `out/` و گزارش کامل در `CABC-implementation-report.pdf` است.

| فایل | نقش |
|------|-----|
| `cabc/curve.py` | حساب خم بیضوی (secp256r1) |
| `cabc/hashes.py` | H1، H2، H3 |
| `cabc/cls.py` | امضای بی‌گواهی پیشنهادی (۳٫۴ تا ۳٫۶) |
| `cabc/yeh.py` | طرح Yeh و حملهٔ نوع اول |
| `cabc/trust.py` | ارزش اعتماد و جریمه (۴٫۸ تا ۴٫۱۰) |
| `cabc/chain.py` | دفتر هش‌زنجیرشده و قرارداد SC-Verify |
| `cabc/protocol.py` | دست‌دادن میان‌دامنه‌ای (گام‌های ۱ تا ۱۰) |
| `build_report.py` | تبدیل `report.md` به HTML و PDF |

پیش‌نیاز: `matplotlib` برای `sim.py` (روی این ماشین: `~/.venv-cabc/bin/python`؛ پایتون سیستم matplotlib ندارد). اجرای `build_report.py` به `google-chrome-stable` و فونت‌های Vazirmatn در
`~/.config/opencode/skills/persian-writing/assets/fonts/` نیاز دارد.

**محدودیت‌ها:** یک KGC مشترک برای همهٔ دامنه‌ها؛ زنجیر درون‌حافظه‌ای (نه Fabric)؛ رمزنگاری پیام‌های گیت‌وی
پیاده نشده و فقط برچسب یکپارچگی هش شده است؛ پنجرهٔ اعتماد ۳۰ و آستانهٔ ۰٫۶ انتخاب ماست (مقاله عدد نمی‌دهد).
