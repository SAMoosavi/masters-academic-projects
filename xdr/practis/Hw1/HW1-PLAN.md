# برنامه اجرای تمرین اول درس تشخیص نفوذ (HW1)

منابع موجود در این پوشه:
- `HW1.pdf` — صورت تمرین (۶ صفحه، فارسی)
- `GRAPH_TR-CyberCriminal-TangerineTurkey-H_Report_FA.pdf` — گزارش CTI کمپین TangerineTurkey (۷۷ صفحه) → منبع تمرین ۱
- `rev.c` — برنامه تمرین ۳ (⚠️ ناقص، پایین را ببین)

---

## ۰) وضعیت محیط و پیش‌نیازها

| نیاز | وضعیت فعلی سیستم |
|---|---|
| Linux + KVM | ✅ `/dev/kvm`، ۸ هسته، ۱۱GB RAM |
| Docker | ✅ نصب، ولی `sam` در گروه `docker` نیست (نیاز به sudo) |
| QEMU / libvirt / virt-manager | ❌ نصب نیست |
| VirtualBox / VMware | ❌ نصب نیست |
| grim / wl-copy | ✅ (Hyprland) — `hyprshot`/`slurp` نیست |
| Volatility | ❌ نصب نیست (python3 + pip موجود) |
| فضای دیسک | ⚠️ روی `/` فقط ۳۰GB آزاد — دیسک VMها را در `/home/sam/files` (۸۲GB آزاد) یا `/home/sam/film` (۹۷GB) بگذار |
| Stuxnet `.vmem` | ❌ در پوشه نیست — باید تهیه شود |

### نصب یک‌باره

```bash
sudo pacman -S --needed qemu-full libvirt virt-manager edk2-ovmf swtpm \
    dnsmasq bridge-utils xorriso mingw-w64-gcc
sudo usermod -aG libvirt,kvm,docker sam    # سپس logout/login
sudo systemctl enable --now libvirtd
yay -S hyprshot slurp                      # یا صرفاً از grim استفاده کن
pip install --user volatility3
```

### اسکرین‌شات

- لینوکس (Hyprland): `grim ~/shots/ex2-01.png` یا `hyprshot -m region -o ~/shots`
- ویندوز VM: `Win+Shift+S`؛ در WinDbg: منوی Edit → Copy Window
- **قاعده:** خروجی متنی دستورات را همیشه به‌صورت متن (نه فقط عکس) در گزارش بگذار.

### شبکه ایزوله (الزام صورت تمرین)

در virt-manager یک شبکه libvirt از نوع **isolated** بساز: بدون forward، بدون NAT، بدون اتصال به اینترنت.
این شبکه هم شرط «Host-only/Internal» تمرین ۲ را برآورده می‌کند و هم لازمه kernel debugging شبکه‌ای در تمرین ۳ است.

---

## ۱) تمرین اول — نگاشت رفتار مهاجم به ATT&CK + طراحی دفاع با D3FEND

**منبع:** گزارش TangerineTurkey. **هیچ VM لازم نیست.** تخمین: ۴–۶ ساعت.

### گام‌ها

1. **قفل کردن نسخه فریم‌ورک:** نسخه جاری ATT&CK را از `attack.mitre.org` بردار (مثلاً v15/v16/v17) و همان را در گزارش ذکر کن. IDها بین نسخه‌ها جابه‌جا شده‌اند.
2. **استخراج شواهد:** `pdftotext -layout` روی گزارش، سپس جدول خام: `صفحه | رفتار مشاهده‌شده | نقل‌قول/شاهد`. هر ردیف نهایی باید شماره صفحه داشته باشد.
3. **نگاشت به تاکتیک/تکنیک — حداقل ۸ رفتار.** فرضیه‌های محتمل برای این کمپین (فقط آنچه سند دارد نگه دار):

   | تاکتیک | تکنیک محتمل |
   |---|---|
   | Initial Access | `T1566.001/.002` Spearphishing Attachment/Link |
   | Execution | `T1204.002` Malicious File |
   | Persistence | `T1547.001` Registry Run Keys / `T1543.003` Windows Service |
   | Defense Evasion | `T1055` Process Injection، `T1027`/`T1027.002` Obfuscation/Packing |
   | Discovery | `T1082`، `T1083`، `T1016` |
   | Command and Control | `T1071.001` Web Protocols، `T1105` Ingress Tool Transfer |
   | Collection | `T1005`، `T1560` |
   | Exfiltration | `T1041`/`T1567` |

4. **ستون «سطح اطمینان»:** High / Medium / Low + یک جمله توجیه (شاهد صریح / غیرمستقیم / استنتاج).
5. **الزام «شواهد ناکافی»:** اگر برای Initial Access یا هر تاکتیک دیگری شاهد صریح نیست، در جدول بنویس «شواهد ناکافی» و دلیلش را توضیح بده (مثلاً گزارش فقط نتیجه نهایی را می‌گوید، نه بردار ورود). این بخش نمره دارد.
6. **بخش دوم — D3FEND برای حداقل ۵ تکنیک:** در `d3fend.mitre.org` تکنیک دفاعی متضاد را پیدا کن (نمونه‌ها: `D3-PSA` Process Spawn Analysis، `D3-EAL` Executable Allowlisting، `D3-NTA` Network Traffic Analysis، `D3-FIM` File Integrity Monitoring، `D3-SICA`/`D3-SEA`، `D3-PM` Process Modulation). برای هر مورد:
   - تکنیک دفاعی + دسته (Detect / Isolate / Deceive / Evict / Restore / Harden)
   - **نحوه پیاده‌سازی عملی** در سازمان با زیرساخت حیاتی: محصول/ویژگی مشخص (Sysmon + EDR + WDAC/GPO + ACL + جداسازی VLAN/OT)، محل نصب، لاگ‌ها و بازه نگهداری، تیم مسئول، KPI
   - **چطور** جلوی حمله را می‌گیرد / شناسایی می‌کند / اثرش را کم می‌کند — یکی از این سه را صریح بنویس
7. **خروجی:** `report/ex1.md` = جدول ۸+ ردیفه ATT&CK + جدول ۵+ ردیفه D3FEND + پاراگراف محدودیت‌ها.

---

## ۲) تمرین دوم — اعتبارسنجی یک آسیب‌پذیری بحرانی (Vulhub)

تخمین: ۴–۶ ساعت (بیشترش نصب VMها).

### انتخاب CVE

| گزینه | مسیر در Vulhub | CVSS | سختی |
|---|---|---|---|
| **Oracle WebLogic CVE-2020-14882** ← توصیه | `weblogic/CVE-2020-14882` | 9.8 | کم — PoC یک URL، شل‌گیری ساده |
| Struts2 S2-045 (CVE-2017-5638) | `struts2/s2-045` | 10.0 | خیلی کم |
| Log4Shell CVE-2021-44228 | `log4j/CVE-2021-44228` | 10.0 | زیاد (نیاز به LDAP/JNDI-Exploit-Kit) |

### زیرساخت: دو VM ایزوله

- **VM آزمایش (هدف):** Debian/Ubuntu minimal، ۲GB RAM، ۱۵GB دیسک (روی `/home/sam/files`)، فقط روی شبکه isolated.
- **VM تحلیل (مهاجم):** Kali، روی همان شبکه.
- ویندوز VMهای تمرین ۳ را هم‌زمان بالا نیاور (۱۱GB RAM کافی نیست) — ترتیبی کار کن.

```bash
# روی VM هدف
sudo apt install -y docker.io docker-compose-v2 git
git clone https://github.com/vulhub/vulhub
cd vulhub/weblogic/CVE-2020-14882
sudo docker compose up -d
```

### مراحل (مطابق ۶ گام صورت سؤال)

1. **راستی‌آزمایی NVD:** از `nvd.nist.gov/vuln/detail/CVE-2020-14882` اسکرین‌شات CVSS v3.1 vector + نسخه‌های آسیب‌دیده بگیر و عیناً در گزارش نقل کن.
2. **بالا آوردن محیط:** `docker compose ps` و `docker compose logs` → اسکرین‌شات.
3. **Fingerprint از VM تحلیل:**
   ```bash
   sudo nmap -sV -p 7001 --script=banner <TARGET_IP>
   curl -i http://<TARGET_IP>:7001/console/login/LoginForm.jsp
   ```
   شاهد: نسخه نرم‌افزار + banner + تطبیق با نسخه آسیب‌دیده NVD.
4. **PoC معتبر:** از Exploit-DB (`searchsploit weblogic 2020`)، GitHub Advisory یا منابع ارجاع‌شده در NVD. مستند کن: **منطق عملکرد** (path traversal در `console/css/%252e%252e/...` که به `wl-management` می‌رسد)، **پیش‌نیازها** (دسترسی HTTP به پورت 7001، نسخه آسیب‌پذیر، بدون احراز هویت)، **اثرات احتمالی** (RCE با کاربر سرویس).
5. **اجرا + شل:** روی VM تحلیل `nc -lvnp 4444`، روی هدف reverse shell. اگر گیر کرد، bind shell یا اجرای `whoami` و خواندن فایلش هم برای اثبات RCE کافی است.
6. **اثبات سطح دسترسی:** خروجی `whoami`, `id`, `hostname`, `uname -a` → تحلیل کن که کاربر `root` نیست و privilege escalation لازم است.

### بخش Shodan

1. حساب رایگان؛ کوئری‌ها: `product:"Oracle WebLogic Server"` و `http.title:"Error 404--Not Found"`.
2. ثبت: تعداد نتایج، کشورها/ASNهای غالب، نمونه bannerها (IP را ماسک کن: `x.x.x.x`) + اسکرین‌شات.
3. **محدودیت‌هایی که باید صریح بنویسی:** banner قدیمی/کهنه، نسخه دقیق patch نامعلوم، honeypot، Shodan فقط «در معرض بودن» را نشان می‌دهد نه «آسیب‌پذیری قطعی»، سهمیه حساب رایگان، احتمال رفع شدن CVE در نسخه‌های جدید.
4. ⚠️ قانون تمرین: **هیچ اسکن یا اتصال فعالی به نتایج Shodan ممنوع است** — فقط مشاهده و آمار.

---

## ۳) تمرین سوم — ساختارهای پردازش و ترد در ویندوز با WinDbg

سنگین‌ترین بخش. تخمین: ۱–۲ روز.

### زیرساخت: دو VM ویندوز + kernel debugging شبکه‌ای

Kernel debugging به دو ماشین نیاز دارد: **هدف** (با `bcdedit /debug on`) و **دیباگر** (WinDbg).

- **VM-Target:** Windows 10/11 یا Windows Server eval (سبک‌تر، دردسر OOBE کمتر)، 3GB RAM، 30GB دیسک.
- **VM-Debugger:** ویندوز + Windows SDK (فقط Debugging Tools / WinDbg)، 3GB RAM، 30GB دیسک.
- هر دو روی همان شبکه **isolated**.

داخل VM-Target:

```cmd
bcdedit /debug on
bcdedit /dbgsettings net hostip:<DEBUGGER_IP> port:50000 key:1.2.3.4
:: سپس reboot
```

داخل VM-Debugger:

```cmd
windbg -k net:port=50000,key=1.2.3.4
```

و در WinDbg:

```text
.sympath srv*C:\symbols*https://msdl.microsoft.com/download/symbols
.reload /f
vertarget
```

اسکرین‌شات از «Kernel Debugger connected». اگر اتصال برقرار نشد اول فایروال ویندوز دیباگر و باز بودن پورت UDP 50000 را چک کن.

### ⚠️ نکته مهم درباره `rev.c`

نسخه فعلی فقط `printf` می‌کند و **هیچ‌وقت در `C:\Users\Public\process_info.txt` نمی‌نویسد**، در حالی که صورت سؤال می‌گوید ذخیره می‌کند. باید:
- `CreateFileW` + `WriteFile` + `CloseHandle` اضافه شود؛
- این اضافه‌کردن **الزامی** است چون گام ۶ تمرین ردیابی مسیر `WriteFile` است و برنامه فعلی هیچ `WriteFile`ای صدا نمی‌زند.

کامپایل روی لینوکس (بدون نصب Visual Studio): `x86_64-w64-mingw32-gcc rev.c -o rev.exe` و کپی به VM.
این مورد خودش یک نکته تحلیلی خوب برای گزارش است.

### گام‌به‌گام هر زیرسؤال

**۱. لیست پردازش‌ها**

```text
!process 0 0
!for_each_process ".echo ---; dt nt!_EPROCESS @#Process"
```

روش جایگزین برای توضیح در گزارش: پیمایش دستی `ActiveProcessLinks` با `dt nt!_LIST_ENTRY`.
شاهد: جدول PID/نام شامل `rev.exe`.

**۲. ساختار `_EPROCESS`**

```text
!process 0 0 rev.exe
dt nt!_EPROCESS <addr>
dt nt!_EPROCESS <addr> UniqueProcessId ActiveProcessLinks Pcb.DirectoryTableBase Protection
```

`UniqueProcessId` را با PID داخل `process_info.txt` مقایسه کن؛ آدرس ساختار را گزارش کن و توضیح بده که این آدرس در **فضای کرنل** است (System Space، در همه پردازش‌ها یکسان).

**۳. فضای آدرس پردازش**

```text
.process /r /p <EPROCESS>
!peb
!vad
!pte <va>
!vtop <DirectoryTableBase> <va>
dt nt!_EPROCESS <addr> Pcb.DirectoryTableBase SectionBaseAddress
```

موارد الزامی گزارش: تفاوت **VA پردازش** (وابسته به CR3/`DirectoryTableBase`) با **PA**؛ آدرس `_EPROCESS` (VA کرنل، mapping مشترک)؛ اینکه کدام خروجی‌ها از فضای کاربر است (`!peb`, `!vad`, base ماژول exe) و کدام از کرنل (`_EPROCESS`, `!thread`, PTEها).

**۴. فیلد `Protection`**

```text
dt nt!_EPROCESS <addr> Protection
dx -r2 ((nt!_EPROCESS*)<addr>)->Protection
```

تفسیر `_PS_PROTECTION` (bitfield: Type / Audit / Signer)، `_PS_PROTECTED_TYPE` (None / Light / Full)، معنی Signer (WinTcb، Windows، Lsa، Antimalware). توضیح رابطه با PP/PPL: `EPROCESS.Protection` + `SignatureLevel`/`SectionSignatureLevel` و اینکه دسترسی به PP/PPL حتی با `SeDebugPrivilege` مسدود می‌شود. برای یک برنامه عادی مقدار باید `0` باشد — همین شاهد است. ذکر کن که فیلد از Windows 8.1 به بعد وجود دارد.

**۵. اولویت ترد**

```text
!running -it
!thread <KTHREAD>
dt nt!_KTHREAD <addr> Priority BasePriority PriorityDecrement PriorityBoost
dt nt!_KPROCESS <PCB> PriorityClass
```

محتوای تحلیلی: بازه ۰–۳۱ (0=Idle، ۱۶–۳۱ realtime)؛ `PriorityClass` پردازش که کف و سقف را تعیین می‌کند؛ مقادیر **نسبی** Win32 (`THREAD_PRIORITY_LOWEST..TIME_CRITICAL` = −۲..+۲ و +۱۵) و ترجمه‌شان به base priority مطلق؛ boost پویا (I/O completion، foreground)؛ اثر افزایش اولویت بر زمان‌بندی، سهم CPU و قحطی (starvation) تردهای دیگر.

**۶. مسیر `WriteFile`**

```text
bp nt!NtWriteFile
g
kb
uf /c nt!NtWriteFile
wt
```

مسیر مورد انتظار:

```text
kernel32!WriteFile → kernelbase!WriteFile → ntdll!NtWriteFile
    → syscall (SSN از SSDT)
    → nt!NtWriteFile → nt!IopSynchronousServiceTail → nt!IopfCallDriver
    → NTFS!NtfsFsdWrite → NTFS!NtfsCommonWrite → ...
```

نتیجه‌گیری کلیدی سؤال: **`WriteFile` یک system call نیست**؛ فقط `NtWriteFile` است (که `ntdll` صدا می‌زند). `WriteFile` صرفاً یک wrapper در Win32 است. نقطه ورود به کرنل و مکانیزم (`KiSystemService` / SSDT) را مستند کن.

**۷. مستندسازی:** برای هر ۶ بخش: دستور(ها) + خروجی متنی + اسکرین‌شات + تفکیک «آنچه مستقیماً مشاهده شد» از «آنچه از ساختار/مستندات استنتاج شد» (صریحاً خواسته شده).

---

## ۴) تمرین امتیازی — فارنزیک حافظه Stuxnet با Volatility

⚠️ فایل `.vmem` در پوشه نیست؛ باید تهیه شود (نمونه شناخته‌شده «stuxnet.vmem» با پروفایل `WinXPSP2x86`). اگر از منبع خارجی گرفتی، در گزارش ذکر کن.

```bash
pip install --user volatility3
vol -f stuxnet.vmem windows.info
vol -f stuxnet.vmem windows.pslist
vol -f stuxnet.vmem windows.pstree
vol -f stuxnet.vmem windows.psscan          # مقایسه با pslist → پردازش پنهان
vol -f stuxnet.vmem windows.netscan
vol -f stuxnet.vmem windows.malfind
vol -f stuxnet.vmem windows.handles --pid <pid>
vol -f stuxnet.vmem windows.dlllist --pid <pid>
vol -f stuxnet.vmem windows.dumpfiles --pid <pid>   # فقط استخراج، هرگز اجرا
vol -f stuxnet.vmem windows.modscan
vol -f stuxnet.vmem windows.driverscan
```

- **مقایسه pslist/pscan/pstree:** پردازشی که در `psscan` هست ولی در `pslist` نیست = hiding؛ والد غیرمنطقی؛ نام‌های شبیه `~D` یا فایل در `%SystemRoot%\inf`.
- **IOCها:** `netscan` (اتصال به IPهای C2 روی 80/443) و مقایسه با **Symantec W32.Stuxnet Dossier** و تحلیل Kaspersky (نام‌هایی مثل `~WTR4132.tmp`، `Mrxcls.sys`، mutexهای شناخته‌شده).
- **PE:** روی فایل dump‌شده با `pefile` → headers، sections، entropy (بالا = packed)، imports مشکوک (اسکریپت کوتاه پایتون).
- **بخش تکمیلی:** `handles` برای Mutexها و تطبیق با mutexهای Stuxnet؛ `modscan`/`driverscan` برای درایور rootkit و گزارش base address + مسیر + وضعیت امضای دیجیتال.
- ⚠️ قانون: هیچ فایل استخراج‌شده‌ای اجرا نشود؛ همه تحلیل‌ها استاتیک و در محیط ایزوله بدون اینترنت.

---

## ۵) ترتیب اجرا

| مرحله | کار | وابستگی |
|---|---|---|
| ۱ | نصب بسته‌ها، ساخت شبکه isolated، ابزار اسکرین‌شات | — |
| ۲ | تمرین ۱ (فقط تحلیل PDF) | — |
| ۳ | تمرین ۲ (۲ VM لینوکسی) | شبکه isolated |
| ۴ | ساخت `rev.exe` (نسخه اصلاح‌شده با WriteFile) | mingw یا ویندوز |
| ۵ | تمرین ۳ (۲ VM ویندوزی + kdnet) | شبکه isolated |
| ۶ | تمرین امتیازی | پیدا شدن dump |

## ۶) ساختار تحویل

```text
report/HW1.pdf
report/ex1-attack-d3fend.md     + shots/ex1/*.png
report/ex2-vulhub-cve.md        + shots/ex2/*.png
report/ex3-windbg.md            + shots/ex3/*.png + rev.c
report/extra-volatility.md      + shots/ex4/*.png
```

## ۷) تصمیم‌های باز

1. CVE تمرین ۲: WebLogic **CVE-2020-14882** (پیشنهاد) یا Struts2 S2-045؟
2. تمرین ۳: دو ویندوز VM کامل (توصیه) یا Windows Server eval با RAM کمتر؟
3. فایل `.vmem` استاکسنت را داری یا باید تهیه شود؟
