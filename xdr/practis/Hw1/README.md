# تمرین اول — درس تشخیص نفوذ (دانشگاه صنعتی امیرکبیر)

گزارش نهایی: **`report/HW1.pdf`** (۳۹ صفحه، فارسی/RTL)

## ساختار

| مسیر | توضیح |
|---|---|
| `report/00-cover.md` | جلد و خلاصه اجرایی |
| `report/ex1.md` | تمرین ۱ — ATT&CK v20 + D3FEND (کمپین TangerineTurkey) |
| `report/ex2.md` | تمرین ۲ — CVE-2020-14882 (WebLogic) + طراحی شناسایی |
| `report/ex3.md` | تمرین ۳ — WinDbg: پروسه/ترد (پروتکل اجرایی) |
| `report/rev_hw1.c` | نسخه اصلاح‌شده‌ی `rev.c` با نوشتن `process_info.txt` |
| `report/ex4.md` | تمرین امتیازی — Volatility روی Stuxnet (پروتکل) |
| `report/10-appendix.md` | انحراف‌ها، بازتولید، فهرست مدارک، اخلاق، نسخه ابزارها |
| `report/evidence/` | خروجی‌های واقعی اجرا + صفحات آرشیوی Shodan |
| `report/HW1.md` | نسخه‌ی یکپارچه‌ی مارک‌داون (خروجی خودکار `build.sh`) |
| `build.sh` | md → HTML (pandoc) → PDF (Chromium headless) |

## ساخت مجدد PDF

```bash
./build.sh
```

پیش‌نیاز: `pandoc` (یا فایل ایستا در `~/.local/bin/pandoc`) و `chromium` یا `google-chrome-stable`.
اسکریپت فایل‌های `report/*.md` را به ترتیب الحاق می‌کند، فونت `Vazirmatn` را با CSS راست‌به‌چپ اعمال می‌کند و PDF را با Chromium می‌سازد.

## وضعیت اجرا (خلاصه)

- تمرین ۱: کامل — هر ردیف جدول به صفحه‌ی مشخصی از گزارش CTI ارجاع دارد.
- تمرین ۲: **اجرا شد** — RCE و شل معکوس واقعی روی شبکه‌ی Docker ایزوله (`10.66.0.0/24`، `--internal`)، بدون انتشار پورت.
- تمرین ۳ و امتیازی: **پروتکل کامل**؛ اجرا نیازمند دو VM ویندوز و فایل دامپ حافظه بود که در این محیط موجود نبود. همه‌ی خروجی‌ها با برچسب «خروجی مورد انتظار» آمده‌اند.

## پاک‌سازی محیط آزمایش

```bash
sudo docker rm -f hw1-target hw1-attacker
sudo docker network rm hw1-isolated
```
