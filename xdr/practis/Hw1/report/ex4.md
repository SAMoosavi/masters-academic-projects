# تمرین امتیازی: فارنزیک حافظه‌ی یک سامانه‌ی آلوده به Stuxnet با Volatility

<div class="statusbox">

**وضعیت: اجرا نشده است.** فایل دامپ حافظه (`.vmem`) که صورت تمرین گفته «در اختیار شما قرار می‌گیرد»، در پوشه‌ی تمرین موجود نیست (`ls` روی پوشه فقط `HW1.pdf`، `GRAPH_..._.pdf` و `rev.c` را نشان می‌دهد). بنابراین این بخش به‌صورت **پروتکل اجرایی کامل + معیارهای تشخیص** نوشته شده است؛ هیچ IOC یا خروجی‌ای در این گزارش به‌عنوان «مشاهده‌شده» ثبت نشده است.

**قاعده‌ی ایمنی (از صورت تمرین):** هیچ فایل اجرایی استخراج‌شده از دامپ نباید اجرا شود؛ همه‌ی تحلیل‌ها استاتیک و در محیط ایزوله و بدون اینترنت انجام می‌شود. این قاعده در تمام مراحل پایین رعایت شده است.

</div>

## ۱. شناسایی پروفایل سیستم‌عامل

دامپ‌های مرجع Stuxnet معمولاً از ویندوز XP (32-bit) گرفته شده‌اند. با Volatility 3:

```bash
pip install --user volatility3
vol -f stuxnet.vmem windows.info
```

**خروجی مورد انتظار (شکل):** `NTBuildLab`, `NtMajorVersion`, `NtMinorVersion` و `Is64Bit = False`؛ برای XP SP2/SP3 انتظار `NtMajorVersion = 5` و `NtMinorVersion = 1` داریم.

با Volatility 2 (در صورت استفاده) پروفایل از `imageinfo` و معمولاً `WinXPSP2x86`/`WinXPSP3x86` است:

```bash
vol.py -f stuxnet.vmem imageinfo
vol.py -f stuxnet.vmem --profile=WinXPSP3x86 pslist
```

## ۲. فهرست پردازش‌ها و کشف پردازش‌های پنهان

```bash
vol -f stuxnet.vmem windows.pslist
vol -f stuxnet.vmem windows.pstree
vol -f stuxnet.vmem windows.psscan
vol -f stuxnet.vmem windows.cmdline        # خط فرمان هر پروسه
```

**معیارهای تحلیل (چه چیزی «مشکوک» است):**

| الگو | چرا مشکوک است |
|---|---|
| پردازشی که در `psscan` هست ولی در `pslist` نیست | نشانه‌ی حذف عمدی از لیست پیوندی (rootkit) — در XP ابزارهای user-mode می‌توانند `ActiveProcessLinks` را unlink کنند |
| پردازش با والد نامعقول (مثلاً فرزند `lsass.exe` یا `services.exe` با نام فایل ناشناس) | ایجاد از مسیر غیرمعمول |
| نام فایل با الگوی `~` یا `.tmp` در `%SystemRoot%` / `%SystemRoot%\inf` | Stuxnet از فایل‌های موقت با نام تصادفی استفاده می‌کند |
| پردازش `services.exe` که ترد اضافه دارد | تزریق کد به `services.exe` برای دسترسی به SCM |

**IOCهای عمومی منتشرشده (برای مقایسه، نه مشاهده):** گزارش Symantec (W32.Stuxnet Dossier) و تحلیل Kaspersky، فایل‌هایی مانند `~WTR4132.tmp`، `~DF1F2F.tmp`، درایور `Mrxcls.sys` و دامنه‌های C2 از جمله `www.mydrops.net` و `home-update.net` را مستند کرده‌اند. هر یافته‌ی دامپ باید با این فهرست **مقایسه** شود و نتیجه به‌صورت «مطابق/نامطابق/نامشخص» ثبت گردد.

## ۳. شناسایی اتصالات شبکه و زیرساخت C2

```bash
vol -f stuxnet.vmem windows.netscan
vol -f stuxnet.vmem windows.netstat      # اگر پروفایل پشتیبانی کند
```

**معیارها:** اتصال ESTABLISHED از پروسه‌ای غیر از مرورگر/سرویس‌های شناخته‌شده به پورت ۸۰/۴۴۳؛ اتصال به IPهایی که با دامنه‌های IOC مطابقت دارند؛ اتصال از PID پردازش مشکوک مرحله ۲.

> محدودیت مهم: اگر دامپ در زمان غیرفعال بودن C2 گرفته شده باشد (که برای Stuxnet پس از ۲۰۱۲ معمول است)، `netscan` ممکن است هیچ اتصال فعالی نشان ندهد. در این حالت شاهد C2 از **آرتیفکت‌های حافظه** (رشته‌های دامنه/IP در حافظه‌ی پروسه) گرفته می‌شود، نه از جدول اتصالات. این نکته باید در گزارش صریح بیاید.

## ۴. اعتبارسنجی با منابع عمومی

| IOC استخراج‌شده | منبع مقایسه | نتیجه |
|---|---|---|
| نام فایل‌ها | Symantec W32.Stuxnet Dossier (۲۰۱۰) | مطابق / نامطابق |
| دامنه و IP | همان + تحلیل Kaspersky | … |
| نام پردازش | همان | … |
| Mutex | همان | … |

قاعده‌ی گزارش‌نویسی: هر ردیف باید «شاهد دامپ» (خروجی پلاگین + آدرس حافظه) و «شاهد منبع» (نقل‌قول از گزارش عمومی) را کنار هم بیاورد؛ ادعای مطابقت بدون هر دو، ثبت نمی‌شود.

## ۵. استخراج پروسه‌ی مشکوک و بررسی ساختار PE

```bash
vol -f stuxnet.vmem windows.malfind                       # نواحی با مجوز RX/WX و بدون فایل پشتیبان
vol -f stuxnet.vmem windows.dumpfiles --pid <PID>          # استخراج فایل‌ها (فقط استخراج)
vol -f stuxnet.vmem windows.procdump --pid <PID>           # دامپ حافظه‌ی پروسه (Vol2: procdump)
vol -f stuxnet.vmem windows.dlllist --pid <PID>
```

سپس تحلیل استاتیک PE با `pefile`:

```python
import pefile, math, collections
pe = pefile.PE("extracted.bin")
print(hex(pe.OPTIONAL_HEADER.ImageBase), pe.FILE_HEADER.Machine)
for s in pe.sections:
    data = s.get_data()
    if not data: continue
    ent = -sum((c/len(data))*math.log2(c/len(data)) for c in collections.Counter(data).values())
    print(s.Name.decode(errors='replace').rstrip('\x00'), hex(s.VirtualAddress), round(ent,2))
print([e.dll.decode(errors='replace') for e in getattr(pe,'DIRECTORY_ENTRY_IMPORT',[])])
```

**معیارها:** آنتروپی بالای ~۷ روی یک section = نشانه‌ی packing/رمزنگاری؛ تعداد کم ایمپورت‌ها یا ایمپورت‌های `LoadLibrary`/`GetProcAddress` فقط = resolve پویا (همان الگویی که در Stuxnet دیده می‌شود)؛ بخش با نام نامتعارف یا `SizeOfRawData ≈ 0` ولی `VirtualSize` بزرگ = unpack در حافظه.

## ۶. بخش تکمیلی: شناسایی اجزای Rootkit

```bash
vol -f stuxnet.vmem windows.modules          # ماژول‌های لود‌شده (فهرست کرنل)
vol -f stuxnet.vmem windows.modscan          # اسکن pool برای ماژول‌های پنهان
vol -f stuxnet.vmem windows.driverscan       # اسکن درایورها مستقل از لیست
vol -f stuxnet.vmem windows.handles --pid <PID>   # Mutexها و handleها
```

برای هر درایور: base address، مسیر فایل، وضعیت امضا (`windows.registry.certificates` یا بررسی استاتیک فایل استخراج‌شده). درایور `Mrxcls.sys` (طبق گزارش‌های عمومی) نمونه‌ی کلاسیک rootkit است که فایل‌ها را از دید user-mode پنهان می‌کند؛ در دامپ باید در `modules` **یا** در `driverscan` دیده شود و اختلاف بین این دو، خودش شاهد hiding است.

`handles` نیز برای استخراج Mutexها استفاده می‌شود: Mutexهای شناخته‌شده‌ی Stuxnet در گزارش‌های عمومی فهرست شده‌اند و تطبیق آن‌ها با دامپ، شاهد قوی‌تری از اجرای نمونه است.

## ۷. ساختار گزارش این بخش

1. جدول پروفایل و مشخصات دامپ (هش فایل دامپ، نسخه‌ی Volatility، پروفایل).
2. جدول پردازش‌ها با ستون «چرا مشکوک» و مقایسه‌ی pslist/psscan.
3. جدول شبکه + محدودیت زمانی دامپ.
4. جدول IOC و نتیجه‌ی تطبیق با منابع عمومی.
5. جدول PE (sections، آنتروپی، ایمپورت‌های مشکوک).
6. جدول درایور/Mutex و نتیجه‌ی تشخیص rootkit.
7. نتیجه‌گیری: «آیا یافته‌ها با رفتار شناخته‌شده‌ی Stuxnet هم‌خوان است؟» با سه حالت: هم‌خوان / ناهم‌خوان / ناکافی.

## منابع

- Volatility 3 Documentation — `windows.pslist`, `windows.psscan`, `windows.malfind`, `windows.handles`, `windows.dumpfiles`, `windows.modscan`, `windows.driverscan`.
- Symantec Security Response, *W32.Stuxnet Dossier*, 2011.
- Kaspersky Lab, *The Stuxnet Mystery / Equation Group* analyses (برای IOCهای مکمل).
- نمونه‌ی دامپ: مجموعه‌های نمونه‌ی Volatility 2/3 و آرشیوهای تحلیل بدافزار (باید در گزارش، منبع دقیق دامپ ذکر شود).
