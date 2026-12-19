# گزارش تمرین دوم — تشخیص نفوذ

---

## تمرین اول: seL4 Microkit

### ۴-۱) اجرا و نقشهٔ ارتباطات

کدها را با SDK 2.4.0 ساختم (اصلی‌ها `src/*.orig.*`، قابل‌ساخت‌ها `src/`، دیف‌ها `logs/adapt-*.diff`). سه تغییر سازگاری:

1. `pp="true"` از `protection_domain` حذف و به `<end pd="camera" id="1" pp="true"/>` منتقل شد (در SDK 2.4 صفت end است).
2. `setvar_vaddr` فقط سیمبل ۸ بایتی می‌پذیرد؛ آرایه‌ها را `uintptr_t ..._holder` کردم و با ماکرو به اسم قبلی نگه داشتم.
3. `shim.c` کوچک برای `memcpy` و `strcpy` (به‌خاطر freestanding).

اجرا با QEMU طبق دفترچه (`qemu-system-aarch64 -machine virt,virtualization=on -cpu cortex-a53 -nographic -serial mon:stdio -device loader,file=build/loader.img,addr=0x70000000,cpu-num=0 -m size=2G`). خروجی init:

```text
MON|INFO: Microkit Monitor started!
control: initialized, secret loaded
camera: initialized (compromised)
[attempt 1] reading control's secret region...
MON|ERROR: faulting PD: camera
MON|ERROR: VMFault: ip=0x0000000000200428 fault_addr=0x0000000006000000 fsr=0x0000000093000006 (data fault)
```

**جدول ۲: نقشهٔ ارتباطات**

| مؤلفه | حافظه و کانال‌ها |
|---|---|
| camera | ELF/stack/IPC خودش؛ `shared_cfg` @ `0x6400000` فقط `r`؛ `control_secret` map نشده. فقط کانال ۱ به control: `ppcall` (چون end دوربین `pp="true"`) و notify (badge `0x2`). کانال ۲ تعریف نشده. |
| control | ELF/stack/IPC خودش؛ `control_secret` @ `0x6000000` با `rw`؛ `shared_cfg` `rw`. کانال ۱ فقط notify به camera؛ حق `ppcall` به camera ندارد (اولویتش بالاتر است). |
| actuator / secret | PD جدا ندارد؛ همان `control_secret` است که فقط در control map شده. هیچ کانال/کپیبیلیتی به آن نمی‌رسد. |

اگر دوربین کامل خراب شود فقط می‌تواند `shared_cfg` را بخواند، روی کانال ۱ به control پیام/notify بدهد، حافظهٔ خودش را خراب/CPU مصرف کند و fault بدهد. به secret، کد/stack کنترل، نوشتن روی `shared_cfg` و هیچ PD دیگری دسترسی ندارد.

### ۴-۲) سه تلاش نفوذ

هر تلاش را جداگانه اجرا کردم (تلاش ۱ PD دوربین را stop می‌کند). خروجی‌ها در `logs/sel4-*.txt`.

**جدول ۳: نتیجهٔ تلاش‌ها**

| تلاش | نتیجهٔ واقعی | مکانیزم |
|---|---|---|
| ۱. خواندن secret (`*0x6000000`) | `faulting PD: camera`, `fault_addr=0x6000000`, `dfsc = translation fault, level 2`؛ PD stop شد. | VSpace/جدول صفحات: آدرس map نشده. |
| ۲. نوشتن روی `shared_cfg` | `fault_addr=0x6400000`, `dfsc = permission fault, level 3 -- write not read`. | AP bits: صفحه با `perms="r"` map شده. |
| ۳. `microkit_ppcall(2, ...)` | `camera microkit_ppcall: invalid channel given '2'`؛ faultی نداد. | libmicrokit اول چک می‌کند (bitmask)؛ در CSpace هم کپبیلیتی کانال ۲ نیست. |

### ۴-۳) کانال مجاز

کد تحویلی تلاش ۴ اول `strcpy(cfg_vaddr, ...)` می‌زند؛ چون `shared_cfg` فقط‌خواندنی است، همان‌جا permission fault می‌دهد و به `ppcall` نمی‌رسد (`logs/sel4-attempt4-console.txt`). برای دیدن باگ parser فقط آن `strcpy` را کامنت کردم و `len=56` را روی کانال مجاز ۱ فرستادم (`logs/sel4-attempt4b-console.txt`): کانال کار کرد و `memcpy` روی بافر ۳۲ بایتی ۲۴ بایت سرریز کرد. در `-O2` کامپایلر چون `authenticated` جایی عوض نمی‌شد کل چک را حذف کرد؛ در واریانت نمایشی با مقداردهی `frame_buf` در `.data` کنار هم افتادند و لاگ `control: WARNING - authenticated flag corrupted!` و بعد fault کنترل را دیدم (`logs/sel4-attempt4e-console.txt`).

**پاسخ‌ها:**
1. **چرا این بار موفق شد؟** از کانال مجاز (capability کانال ۱ با حق `ppcall`) استفاده شد؛ seL4 فقط حق تماس را چک می‌کند نه محتوای پیام/طول را. کنترل به `len=56` اعتماد کرد و `memcpy` سرریز کرد.
2. **seL4 چه تضمینی می‌دهد؟** جداسازی فضایی و کنترل دسترسی ساختاری (capability، جدول صفحات)؛ دوربین خراب به حافظهٔ دیگر PDها نمی‌رسد. ولی درستی کد داخل PD، اعتبارسنجی دادهٔ کانال مجاز، DoS و باگ‌های حافظهٔ PD مورداعتماد را تضمین نمی‌کند.
3. **کوچک‌کردن سطح حمله:** چک `len <= FRAME_BUF_LEN` قبل از کپی، پیام ساختارثابت در رجیسترهای IPC یا parser جدا از secret، حذف کانال/حق‌های بی‌مصرف، rate-limit و fuzz کردن parser؛ چک امنیتی را با `volatile`/منطق درست نگه داشتن تا کامپایلر حذفش نکند.

### ۴-۴) مقایسه با لینوکس

با `gcc -O0 -g -D_GNU_SOURCE` (برای `process_vm_readv`) اجرا کردم (`logs/linux-demo.txt`):

```text
ptrace_scope = 1  ->  process_vm_readv failed: Operation not permitted
sudo sysctl kernel.yama.ptrace_scope=0
ptrace_scope = 0  ->  camera: read 63 bytes from control: "FLIGHT-CMD-7731"
# سپس ptrace_scope به 1 برگشت
```

Yama یک LSM و `ptrace_scope` یک knob قابل تغییر با root روی مدل uid است: هم‌uidها در لینوکس اصولاً قابل ptrace هستند و مقدار ۱ فقط رابطهٔ خویشاوندی را مجاز می‌کند؛ با صفر شدن همه‌چیز باز می‌شود.

**جدول ۴: seL4 در برابر لینوکس**

| پرسش | seL4 | لینوکس |
|---|---|---|
| بعد از نفوذ به دوربین | فقط حافظهٔ خودش، خواندن `shared_cfg`، کانال ۱. به secret/کنترل/دیگران نه. | با همان uid: حافظهٔ کامل کنترل با ptrace/`process_vm_readv` اگر سیاست اجازه دهد، فایل‌ها و منابع همان uid. |
| کد TCB | میکروکرنل seL4، Microkit monitor/initializer و درست بودن `exercise.system`. | کل هستهٔ بزرگ لینوکس + LSM/Yama + سیاست‌های runtime. |
| ساختاری یا تنظیمی؟ | ساختاری: capability و mapping در build ثابت و بدون sysctl. | تنظیمی روی مدل uid: `ptrace_scope` با root عوض می‌شود. |
| نقش ورودی «کانال مجاز» | فقط مجوز تماس؛ داده را کرنل چک نمی‌کند؛ باگ parser مرز را می‌شکند. | عملیات مجاز (مثل `process_vm_readv`) در هسته چک می‌شود ولی هم‌uid را مجاز می‌داند؛ باگ parser خودش مرز را می‌شکند. |

---

## تمرین دوم: Windows SRM

**۵-۲ (WinDbg):** WinDbg روی VM آفلاین نصب نشد؛ بررسی با PowerShell/icacls/TokenUniverse انجام شد و جریان ۵-۵ بر اساس همان مشاهدات و رفتار مستند SRM نوشته شده.

### ۵-۳) PowerShell و icacls

**توکن پروسهٔ جاری** (`logs/5-3_token.txt`):

- کاربر `vcu-\lab`، SID `S-1-5-21-597490990-992654778-321499282-1000`؛ پروسه `powershell` PID 3156.
- گروه‌ها: `Everyone`، `Local account and member of Administrators group`، `BUILTIN\Administrators` (Group owner)، `BUILTIN\Users`، `INTERACTIVE`، `CONSOLE LOGON`، `Authenticated Users`، `This Organization`، `Local account`، `LOCAL`، `NTLM Authentication`، `Mandatory Label\High Mandatory Level` (`S-1-16-12288`).
- ۲۴ Privilege؛ فقط `SeDebugPrivilege`، `SeChangeNotifyPrivilege`، `SeImpersonatePrivilege`، `SeCreateGlobalPrivilege` فعال هستند (چون UAC خاموش است، توکن Administrator و Integrity=High).

<div class="shots">
<figure><img src="shots/5-3-1_user.png"><figcaption>whoami /user</figcaption></figure>
<figure><img src="shots/5-3-1_groups.png"><figcaption>whoami /groups</figcaption></figure>
<figure><img src="shots/5-3-1_priv.png"><figcaption>whoami /priv</figcaption></figure>
<figure><img src="shots/5-3-1_process.png"><figcaption>Get-Process -Id $PID</figcaption></figure>
</div>

**Security Descriptor فایل `C:\lab\testfile.txt`** (`logs/5-3_acl.txt`، `logs/5-3_acl_deny.txt`):

**جدول ۵: اجزای Security Descriptor**

| جزء | مقدار |
|---|---|
| Owner | `BUILTIN\Administrators` (`S-1-5-32-544`) |
| DACL موجود است؟ | بله (Auto-Inherited، `AI`) |
| تعداد ACEها | اولیه ۴؛ بعد از Deny ۵ |
| یک ACE نمونه | `BUILTIN\Administrators Allow FullControl` (Inherited=True)، SID `S-1-5-32-544`، ماسک `FA` |
| SDDL اولیه | `O:BAG:S-1-5-21-597490990-992654778-321499282-513D:AI(A;ID;FA;;;BA)(A;ID;FA;;;SY)(A;ID;0x1200a9;;;BU)(A;ID;0x1301bf;;;AU)` |
| ACEهای اولیه | Administrators: FullControl؛ SYSTEM: FullControl؛ Users: ReadAndExecute, Synchronize؛ Authenticated Users: Modify, Synchronize |

افزودن Deny با `icacls C:\lab\testfile.txt /deny "$env:USERNAME:(W)"`:

```text
C:\lab\testfile.txt VCU-\lab:(DENY)(W)
                    BUILTIN\Administrators:(I)(F)
                    NT AUTHORITY\SYSTEM:(I)(F)
                    BUILTIN\Users:(I)(RX)
                    NT AUTHORITY\Authenticated Users:(I)(M)
```

ACE جدید: SID کاربر جاری، نوع Deny، ماسک `Write, Synchronize`، `IsInherited=False`. تلاش برای نوشتن (`logs/5-3_write_denied.txt`):

```text
PS C:\lab> Add-Content C:\lab\testfile.txt "hello"
WRITE FAILED: Access to the path 'C:\lab\testfile.txt' is denied.
PS C:\lab> cmd /c "echo test > C:\lab\testfile.txt"
Access is denied.   (cmd exit code = 1)
```

با اینکه کاربر Admin/مالک است و ACEهای Allow هم دارد، ACE صریح Deny روی Write مقدم است و SRM رد می‌کند.

<div class="shots">
<figure><img src="shots/5-3-2a_icacls_initial.png"><figcaption>icacls اولیه</figcaption></figure>
<figure><img src="shots/5-3-2a_acl_table.png"><figcaption>جدول ACEهای اولیه</figcaption></figure>
<figure><img src="shots/5-3-2a_acl_list.png"><figcaption>Get-Acl و SDDL</figcaption></figure>
<figure><img src="shots/5-3-2b_deny_added.png"><figcaption>افزودن Deny</figcaption></figure>
<figure><img src="shots/5-3-2b_icacls_after_deny.png"><figcaption>icacls بعد از Deny</figcaption></figure>
<figure><img src="shots/5-3-2b_acl_table_after_deny.png"><figcaption>ACEها بعد از Deny</figcaption></figure>
<figure><img src="shots/5-3-2c_write_denied.png"><figcaption>رد شدن نوشتن</figcaption></figure>
</div>

### ۵-۴) TokenUniverse

توکن `winlogon.exe` (PID 7064) در TokenUniverse user-mode باز شد (بدون dump زنده؛ از handle پروسه).

- **General:** User `NT AUTHORITY\SYSTEM` (`S-1-5-18`)، Token type `Primary`، Elevated `Yes (Default)`، Session `2: Console`، Integrity `System (0x4000)`، Owner `BUILTIN\Administrators`، Primary group `NT AUTHORITY\SYSTEM`، UIAccess `Disabled`.
- **Groups (4):** `BUILTIN\Administrators` (Owner)، `Everyone`، `Authenticated Users`، `Mandatory Label\System Mandatory Level`.
- **Privileges (21):** فعال‌ها: `Tcb`، `Debug`، `Profile Single Process`، `Increase Base Priority`، `Create Permanent`، `Audit`، `Change Notify`، `Impersonate`، `Create Global`؛ بقیه Disabled.
- **Default DACL:** Allow برای `NT AUTHORITY\SYSTEM` (Generic All) و `BUILTIN\Administrators` (Read Permissions, Generic Read, ...).

**جدول: محل در توکن و کاربرد SRM**

| مورد | محل در `_TOKEN` | کاربرد SRM |
|---|---|---|
| User SID | `TokenUser` (`TOKEN_USER`) | شناسهٔ اصلی؛ تطبیق با ACEها و Owner در `SeAccessCheck`. |
| Group SIDs | `TokenGroups` (`TOKEN_GROUPS`) | تطبیق ACEهای Allow/Deny با SID گروه‌ها؛ پرچم‌های Enabled و UseForDenyOnly. |
| Privileges | `TokenPrivileges` (`TOKEN_PRIVILEGES`) | چک‌های ممتاز جدا از DACL مثل `SeDebugPrivilege`، `SeTakeOwnership`، `SeBackup/Restore`، `SeLoadDriver`؛ فقط Enabled اثر دارد. |
| Integrity Level | `TokenIntegrityLevel` (Mandatory Label SID) | MIC قبل از DACL: no-write-up؛ Subject IL باید >= Object IL باشد (مثل System 0x4000). |
| Default DACL | `TokenDefaultDacl` | DACL پیش‌فرض برای اشیاء جدیدی که SD صریح ندارند. |

<div class="shots">
<figure><img src="shots/5-4_winlogon_general.png"><figcaption>General</figcaption></figure>
<figure><img src="shots/5-4_winlogon_sid_info.png"><figcaption>SID کاربر</figcaption></figure>
<figure><img src="shots/5-4_winlogon_groups.png"><figcaption>Groups</figcaption></figure>
<figure><img src="shots/5-4_winlogon_privileges.png"><figcaption>Privileges</figcaption></figure>
<figure><img src="shots/5-4_winlogon_default_dacl.png"><figcaption>Default DACL</figcaption></figure>
<figure><img src="shots/5-4_main.png"><figcaption>TokenUniverse</figcaption></figure>
</div>

### ۵-۵) جریان کامل Authorization

1. **syscall:** برنامه `CreateFileW`/`OpenProcess` را صدا می‌زند؛ `ntdll` (`NtCreateFile`/`NtOpenProcess`) با دستور `syscall` وارد هسته می‌شود.
2. **I/O Manager / Object Manager:** `NtCreateFile` از طریق I/O Manager یک IRP `IRP_MJ_CREATE` به NTFS می‌فرستد و Object Manager شیء را resolve می‌کند؛ `NtOpenProcess` با `PsLookupProcessByProcessId` به `EPROCESS` می‌رسد و `ObOpenObjectByPointer` را صدا می‌زند.
3. **SRM:** قبل از ساخت handle، Object Manager تابع `SeAccessCheck` در SRM (`ntoskrnl.exe`) را با توکن درخواست‌کننده، Security Descriptor شیء و `DesiredAccess` صدا می‌زند.
4. **مقایسه:** اول MIC (Integrity) چک می‌شود؛ بعد ACEهای DACL به ترتیب بررسی می‌شوند: SID هر ACE با User SID و Group SIDهای توکن مقایسه می‌شود؛ Deny مطابق فوراً رد می‌کند و Allow بیت‌های ماسک را جمع می‌کند. DACL خالی = رد؛ NULL DACL = اجازه. Privilegeهای خاص توکن هم چک‌های ویژه دارند.
5. **تصمیم:** اگر اجازه بود، Object Manager یک handle با دسترسی مجاز در جدول handleهای پروسه می‌سازد و به user-mode برمی‌گرداند؛ وگرنه `STATUS_ACCESS_DENIED`/error 5 برمی‌گردد.

**سه شرط اندرسون:**
- **مداخلهٔ کامل:** برای user-mode هر دسترسی از `SeAccessCheck` می‌گذرد؛ ولی کد هسته (درایور) TCB است و با `ObOpenObjectByPointer(..., KernelMode, ...)` می‌تواند دور بزند (همان ۵-۶). پس در برابر user-mode برقرار است، نه در برابر کرنل.
- **حفاظت از دست‌کاری:** SRM/توکن/ACL در حافظهٔ هسته‌اند و user-mode نمی‌تواند تغییرشان دهد؛ ولی درایورهای شخص ثالث بخشی از TCB‌اند و در حالت testsigning این مرز آزمایشگاهی ضعیف است.
- **کوچک و قابل تأیید:** منطق `SeAccessCheck` متمرکز است، اما `ntoskrnl.exe` یکپارچه و بزرگ است و کل TCB فرمال تأیید نشده؛ پس فقط مؤلفهٔ تصمیم‌گیر نسبتاً ساده است.

### ۵-۶) امتیازی: عبور از مرز user-mode

درایور `LabPidLookup.sys` با clang/lld و `um.exe` با mingw بدون WDK ساخته شد (سورس کامل پایین همین بخش):

```bash
llvm-dlltool -m i386:x86-64 -d ntoskrnl.def -l ntoskrnl.lib
clang --target=x86_64-pc-windows-msvc -ffreestanding -fno-stack-protector -mno-red-zone -O2 -c drv.c -o drv.obj
lld-link /entry:DriverEntry /subsystem:native /nodefaultlib /machine:x64 /tsaware:no /out:LabPidLookup.sys drv.obj ntoskrnl.lib
x86_64-w64-mingw32-gcc -O2 -Wall -Wextra um.c -o um.exe
```

(لینک بدون `/tsaware:no` یا `/dll` با `sc start` خطای 487 داد؛ با `/tsaware:no` لود شد. offset `IoStatus` در struct IRP هم اول غلط بود که `ThreadListEntry` اضافه شد.)

امضا و لود (`logs/5-6_sign.txt`): `testsigning/debug = Yes`، گواهی self-signed `CN=HW2 Lab Test Driver` در `Root` و `TrustedPublisher`، `Set-AuthenticodeSignature` → `Valid`، بعد:

```text
sc.exe create LabPid type= kernel start= demand binPath= C:\lab\LabPidLookup.sys
[SC] CreateService SUCCESS
sc.exe start LabPid
...
STATE : 4 RUNNING
```

تست (`logs/5-6_test.txt`):

```text
=== Bonus 5-6: user-mode handle request (PID 4) ===
[user] SeDebugPrivilege disabled (simulating an ordinary user-level process)
[user] OpenProcess(PROCESS_ALL_ACCESS, FALSE, 4) -> 0000000000000000
    OpenProcess denied: GetLastError() = 5 (0x5) Access is denied.
[user] CreateFileA(\\.\LabPidLookup) -> 0000000000000124
[user] DeviceIoControl(IOCTL_GET_PROC_HANDLE) -> ok=1 err=0 bytes=8
[user] driver returned HANDLE = 0x128; usable in user mode
[user] GetProcessId(handle) = 4 (expected 4), GetExitCodeProcess ok=1
PS C:\lab> sc.exe query LabPid
STATE : 4 RUNNING
```

`um.exe` اول `SeDebugPrivilege` را غیرفعال می‌کند تا پروسهٔ عادی شبیه‌سازی شود. `OpenProcess` مستقیم از SRM رد می‌شود (توکن کاربر با DACL پروسهٔ System مطابقت ندارد). درایور در `DispatchIoctl` با `PsLookupProcessByProcessId` به `PEPROCESS` می‌رسد و با `ObOpenObjectByPointer(..., *PsProcessType, KernelMode, &out)` هندل `PROCESS_ALL_ACCESS` می‌سازد؛ چون `KernelMode` است SRM چک نمی‌کند و چون `HandleAttributes=0` است هندل در جدول handleهای `um.exe` قرار می‌گیرد و در user-mode قابل استفاده است (`GetProcessId=4`). این نشان می‌دهد چرا درایور کرنلی بخشی از TCB است؛ در محصول واقعی device باید DACL داشته باشد و IOCTL ورودی را اعتبارسنجی کند.

<div class="shots">
<figure><img src="shots/5-6_sign_cert.png"><figcaption>گواهی و testsigning</figcaption></figure>
<figure><img src="shots/5-6_sign_signature.png"><figcaption>امضای درایور</figcaption></figure>
<figure><img src="shots/5-6_driver_started.png"><figcaption>استارت درایور</figcaption></figure>
<figure><img src="shots/5-6_um_test.png"><figcaption>تست user-mode</figcaption></figure>
<figure><img src="shots/5-6_driver_running.png"><figcaption>درایور RUNNING</figcaption></figure>
</div>

#### کد user-mode (`um.c`)

```c
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <winioctl.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

/* IOCTL code shared with the kernel driver:
   DeviceType = FILE_DEVICE_UNKNOWN (0x22), Function = 0x800, METHOD_BUFFERED (0), FILE_ANY_ACCESS (0) */
#define IOCTL_GET_PROC_HANDLE \
    CTL_CODE(FILE_DEVICE_UNKNOWN, 0x800, METHOD_BUFFERED, FILE_ANY_ACCESS)

static void print_last_error(const char *where) {
    DWORD e = GetLastError();
    char msg[256] = "";
    FormatMessageA(FORMAT_MESSAGE_FROM_SYSTEM | FORMAT_MESSAGE_IGNORE_INSERTS,
                   NULL, e, 0, msg, sizeof(msg), NULL);
    if (strlen(msg) > 1) msg[strcspn(msg, "\r\n")] = 0;
    printf("    %s: GetLastError() = %lu (0x%lx) %s\n", where, e, e, msg);
}

static void disable_se_debug(void) {
    HANDLE tok;
    LUID luid;
    TOKEN_PRIVILEGES tp;
    if (!OpenProcessToken(GetCurrentProcess(), TOKEN_ADJUST_PRIVILEGES | TOKEN_QUERY, &tok))
        return;
    if (LookupPrivilegeValueA(NULL, SE_DEBUG_NAME, &luid)) {
        tp.PrivilegeCount = 1;
        tp.Privileges[0].Luid = luid;
        tp.Privileges[0].Attributes = 0;
        if (AdjustTokenPrivileges(tok, FALSE, &tp, sizeof(tp), NULL, NULL) && GetLastError() == ERROR_SUCCESS)
            printf("[user] SeDebugPrivilege disabled (simulating an ordinary user-level process)\n");
    }
    CloseHandle(tok);
}

int main(int argc, char **argv) {
    DWORD pid = (argc > 1) ? (DWORD)strtoul(argv[1], NULL, 0) : 4;
    printf("=== Bonus 5-6: user-mode handle request (PID %lu) ===\n", pid);
    disable_se_debug();

    SetLastError(0);
    HANDLE h = OpenProcess(PROCESS_ALL_ACCESS, FALSE, pid);
    printf("[user] OpenProcess(PROCESS_ALL_ACCESS, FALSE, %lu) -> %p\n", pid, h);
    if (h == NULL)
        print_last_error("OpenProcess denied");
    else {
        printf("[user] direct OpenProcess unexpectedly succeeded\n");
        CloseHandle(h);
    }

    HANDLE dev = CreateFileA("\\\\.\\LabPidLookup", GENERIC_READ | GENERIC_WRITE,
                             0, NULL, OPEN_EXISTING, 0, NULL);
    printf("[user] CreateFileA(\\\\.\\LabPidLookup) -> %p\n", dev);
    if (dev == INVALID_HANDLE_VALUE) {
        print_last_error("CreateFileA device");
        return 1;
    }

    HANDLE out = (HANDLE)0;
    DWORD bytes = 0;
    SetLastError(0);
    BOOL ok = DeviceIoControl(dev, IOCTL_GET_PROC_HANDLE, &pid, sizeof(pid),
                              &out, sizeof(out), &bytes, NULL);
    printf("[user] DeviceIoControl(IOCTL_GET_PROC_HANDLE) -> ok=%d err=%lu bytes=%lu\n",
           ok, GetLastError(), bytes);
    if (ok && out) {
        DWORD got_pid = GetProcessId(out);
        DWORD exit_code = 0;
        BOOL q = GetExitCodeProcess(out, &exit_code);
        printf("[user] driver returned HANDLE = 0x%llx; usable in user mode\n",
               (unsigned long long)(ULONG_PTR)out);
        printf("[user] GetProcessId(handle) = %lu (expected %lu), GetExitCodeProcess ok=%d\n",
               got_pid, pid, q);
        if (pid == 4)
            printf("[user] PID 4 is System; QueryFullProcessImageName is not needed\n");
        CloseHandle(out);
    } else {
        print_last_error("DeviceIoControl");
    }
    CloseHandle(dev);
    return 0;
}
```

#### کد کرنل (`drv.c`)

```c
/* Minimal WDM driver built freestanding with clang/lld (no WDK libs/headers).
 * Device: \Device\LabPidLookup, symlink \DosDevices\LabPidLookup
 * IOCTL 0x00222000 (FILE_DEVICE_UNKNOWN, function 0x800, METHOD_BUFFERED, ANY)
 * Input : ULONG pid; output: HANDLE opened in the requesting user's handle table.
 */
typedef unsigned char  UCHAR;
typedef unsigned short USHORT;
typedef unsigned int   ULONG;
typedef unsigned long long ULONG_PTR;
typedef int            NTSTATUS;
typedef int            LONG;
typedef int            int32_t;
typedef short          int16_t;
typedef unsigned int   ACCESS_MASK;
typedef void    *PVOID;
typedef PVOID    PEPROCESS;
typedef PVOID    POBJECT_TYPE;
typedef PVOID    HANDLE;

#define STATUS_SUCCESS           ((NTSTATUS)0x00000000)
#define NT_SUCCESS(s)            ((s) >= 0)
#define IRP_MJ_CREATE            0x00
#define IRP_MJ_CLOSE             0x02
#define IRP_MJ_DEVICE_CONTROL    0x0e
#define IRP_MJ_CLEANUP           0x12
#define FILE_DEVICE_UNKNOWN      0x00000022
#define PROCESS_ALL_ACCESS       0x001FFFFF
#define IO_NO_INCREMENT          0
#define DO_BUFFERED_IO           0x00000004
#define DO_DEVICE_INITIALIZING   0x00000080
#define KernelMode               0
#define UserMode                 1
#define OBJ_KERNEL_HANDLE        0x00000080

typedef struct _UNICODE_STRING {
    USHORT Length;
    USHORT MaximumLength;
    unsigned short *Buffer;
} UNICODE_STRING, *PUNICODE_STRING;

typedef struct _IO_STATUS_BLOCK {
    union { NTSTATUS Status; PVOID Pointer; };
    ULONG_PTR Information;
} IO_STATUS_BLOCK;

typedef struct _DRIVER_OBJECT {
    int16_t  Type;              /* 0x00 */
    int16_t  Size;              /* 0x02 */
    PVOID    DeviceObject;      /* 0x08 */
    ULONG    Flags;             /* 0x10 */
    PVOID    DriverStart;       /* 0x18 */
    ULONG    DriverSize;        /* 0x20 */
    PVOID    DriverSection;     /* 0x28 */
    PVOID    DriverExtension;   /* 0x30 */
    UNICODE_STRING DriverName;  /* 0x38 */
    PVOID    HardwareDatabase;  /* 0x48 */
    PVOID    FastIoDispatch;    /* 0x50 */
    PVOID    DriverInit;        /* 0x58 */
    PVOID    DriverStartIo;     /* 0x60 */
    PVOID    DriverUnload;      /* 0x68 */
    PVOID    MajorFunction[28]; /* 0x70 */
} DRIVER_OBJECT, *PDRIVER_OBJECT;

/* Only fields we touch. Offsets are stable on x64 Windows (Vista..11). */
typedef struct _DEVICE_OBJECT {
    int16_t  Type;              /* 0x00 */
    int16_t  Size;              /* 0x02 */
    int32_t  ReferenceCount;    /* 0x04 */
    PVOID    DriverObject;      /* 0x08 */
    PVOID    NextDevice;        /* 0x10 */
    PVOID    AttachedDevice;    /* 0x18 */
    PVOID    CurrentIrp;        /* 0x20 */
    PVOID    Timer;             /* 0x28 */
    ULONG    Flags;             /* 0x30 */
    ULONG    Characteristics;   /* 0x34 */
    PVOID    Vpb;               /* 0x38 */
    PVOID    DeviceExtension;   /* 0x40 */
} DEVICE_OBJECT, *PDEVICE_OBJECT;

typedef struct _IRP {
    int16_t  Type;              /* 0x00 */
    int16_t  Size;              /* 0x02 */
    PVOID    MdlAddress;        /* 0x08 */
    ULONG    Flags;             /* 0x10 */
    ULONG    Pad14;             /* 0x14 */
    union {                     /* 0x18 */
        PVOID SystemBuffer;
        PVOID MasterIrp;
    } AssociatedIrp;
    PVOID ThreadListEntry[2];   /* 0x20 */
    IO_STATUS_BLOCK IoStatus;   /* 0x30 */
    /* rest not needed */
} IRP, *PIRP;

typedef void (*PDRIVER_DISPATCH)(PDEVICE_OBJECT, PIRP);

/* ntoskrnl exports */
__declspec(dllimport) NTSTATUS IoCreateDevice(PDRIVER_OBJECT, ULONG, PUNICODE_STRING,
        ULONG, ULONG, UCHAR, PDEVICE_OBJECT *);
__declspec(dllimport) NTSTATUS IoCreateSymbolicLink(PUNICODE_STRING, PUNICODE_STRING);
__declspec(dllimport) void IoDeleteDevice(PDEVICE_OBJECT);
__declspec(dllimport) NTSTATUS IoDeleteSymbolicLink(PUNICODE_STRING);
__declspec(dllimport) void IoCompleteRequest(PIRP, UCHAR);
__declspec(dllimport) NTSTATUS PsLookupProcessByProcessId(HANDLE, PEPROCESS *);
__declspec(dllimport) void ObDereferenceObject(PVOID);
__declspec(dllimport) NTSTATUS ObOpenObjectByPointer(PVOID, ULONG, PVOID, ACCESS_MASK,
        POBJECT_TYPE, UCHAR, HANDLE *);
__declspec(dllimport) POBJECT_TYPE *PsProcessType;

static PDEVICE_OBJECT g_device = 0;
PVOID g_driver_anchor = (PVOID)&g_device;

static NTSTATUS DispatchCreateClose(PDEVICE_OBJECT dev, PIRP irp) {
    (void)dev;
    irp->IoStatus.Status = STATUS_SUCCESS;
    irp->IoStatus.Information = 0;
    IoCompleteRequest(irp, IO_NO_INCREMENT);
    return STATUS_SUCCESS;
}

static NTSTATUS DispatchIoctl(PDEVICE_OBJECT dev, PIRP irp) {
    NTSTATUS status;
    PEPROCESS process = 0;
    HANDLE out_handle = 0;
    ULONG pid;
    (void)dev;

    pid = *(ULONG *)irp->AssociatedIrp.SystemBuffer;

    status = PsLookupProcessByProcessId((HANDLE)(ULONG_PTR)pid, &process);
    if (!NT_SUCCESS(status)) {
        irp->IoStatus.Status = status;
        irp->IoStatus.Information = 0;
        IoCompleteRequest(irp, IO_NO_INCREMENT);
        return status;
    }

    /* KernelMode bypasses the access check; HandleAttributes=0 puts the handle
       in the requesting process's handle table so user mode can use it. */
    status = ObOpenObjectByPointer(process, 0, 0, PROCESS_ALL_ACCESS,
                                   *PsProcessType, KernelMode, &out_handle);
    ObDereferenceObject(process);

    if (NT_SUCCESS(status)) {
        *(HANDLE *)irp->AssociatedIrp.SystemBuffer = out_handle;
        irp->IoStatus.Information = sizeof(HANDLE);
    } else {
        irp->IoStatus.Information = 0;
    }
    irp->IoStatus.Status = status;
    IoCompleteRequest(irp, IO_NO_INCREMENT);
    return status;
}

static void DriverUnload(PDRIVER_OBJECT drv) {
    static UNICODE_STRING link = { 0 }; /* not used; unload below recreates literals */
    UNICODE_STRING sym;
    static const unsigned short sym_buf[] = L"\\DosDevices\\LabPidLookup";
    (void)drv; (void)link;
    sym.Buffer = (unsigned short *)sym_buf;
    sym.Length = (USHORT)(sizeof(sym_buf) - 2);
    sym.MaximumLength = (USHORT)sizeof(sym_buf);
    IoDeleteSymbolicLink(&sym);
    if (g_device)
        IoDeleteDevice(g_device);
}

NTSTATUS DriverEntry(PDRIVER_OBJECT drv, PUNICODE_STRING reg_path) {
    NTSTATUS status;
    static UNICODE_STRING dev_name;
    static UNICODE_STRING sym_name;
    static const unsigned short dev_buf[] = L"\\Device\\LabPidLookup";
    static const unsigned short sym_buf[] = L"\\DosDevices\\LabPidLookup";
    PDEVICE_OBJECT dev = 0;
    int i;
    (void)reg_path;

    dev_name.Buffer = (unsigned short *)dev_buf;
    dev_name.Length = (USHORT)(sizeof(dev_buf) - 2);
    dev_name.MaximumLength = (USHORT)sizeof(dev_buf);
    sym_name.Buffer = (unsigned short *)sym_buf;
    sym_name.Length = (USHORT)(sizeof(sym_buf) - 2);
    sym_name.MaximumLength = (USHORT)sizeof(sym_buf);

    drv->DriverUnload = (PVOID)DriverUnload;
    for (i = 0; i < 28; i++)
        drv->MajorFunction[i] = (PVOID)DispatchCreateClose;
    drv->MajorFunction[IRP_MJ_DEVICE_CONTROL] = (PVOID)DispatchIoctl;

    status = IoCreateDevice(drv, 0, &dev_name, FILE_DEVICE_UNKNOWN, 0, 0, &dev);
    if (!NT_SUCCESS(status))
        return status;
    dev->Flags = (dev->Flags | DO_BUFFERED_IO) & ~DO_DEVICE_INITIALIZING;
    g_device = dev;

    status = IoCreateSymbolicLink(&sym_name, &dev_name);
    if (!NT_SUCCESS(status)) {
        IoDeleteDevice(dev);
        g_device = 0;
        return status;
    }
    return STATUS_SUCCESS;
}
```
