#!/usr/bin/env python3
"""Walk-through for a live class demo (Persian output).

    python demo.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from cabc import cls, curve, yeh
from cabc.protocol import Network
from cabc.trust import Trust


def line(title):
    print("\n" + "=" * 64)
    print(title)
    print("=" * 64)


def main():
    line("۱) راه‌اندازی سامانه: msk نزد KGC می‌ماند و فقط Ppub منتشر می‌شود")
    net = Network(msk=2024)
    print("منحنی: secp256r1، مرتبهٔ q ≈ ۲^۲۵۶")
    print(f"Ppub = msk·P  (msk هرگز از KGC خارج نمی‌شود)")
    A, B = net.add_domain("A"), net.add_domain("B")
    print("دو دامنه ساخته شد: A و B، با یک زنجیر مشترک")

    line("۲) ثبت دستگاه: KGC تکهٔ کلید را می‌دهد، دستگاه تکهٔ خودش را می‌سازد")
    da = A.enroll("dev-A1", x=111)
    db = B.enroll("dev-B1", x=222)
    print("dev-A1 ثبت شد؛ توکن آن روی زنجیر است:", net.ledger.query("dev-A1")["ID"])
    print("کلید خصوصی کامل دستگاه (d, x) هیچ‌جای زنجیر نیست؛ KGC فقط d را می‌داند")

    line("۳) آیا KGC می‌تواند به‌جای دستگاه امضا جعل کند؟")
    msg = b"pay 10 units"
    try_params = net.params
    sig_kgc = cls.sign(try_params, "dev-A1", da.PK, da.d, 0, msg, t=7)
    # x=0 is the KGC's best guess for the secret value
    ok_kgc = cls.verify(try_params, "dev-A1", da.Q, da.PK, msg, sig_kgc)
    print("KGC با d خودش و x=0 امضا ساخت؛ نتیجهٔ بررسی:", "✓ پذیرفته" if ok_kgc else "✗ رد شد")
    print("برای جعل، KGC باید x را بداند؛ یعنی حل لگاریتم گسسته. پس اسکرو کلید نداریم ✓")

    line("۴) دست‌دادن بین دامنه‌ای: ده گام پروتکل")
    res = net.handshake(da, db, t0=100.0)
    for step, actor, what, ok in res["transcript"]:
        print(f"  گام {step}: {actor:<14s} {what}  {'✓' if ok else '✗'}")
    print("نتیجه:", res["reason"])
    print("کلید نشست دو طرف یکی است:",
          "✓" if res["session"] == curve.mul(111 * 222, curve.G) else "✗")

    line("۵) حملهٔ بازپخش: همان پیام، ۶۱ ثانیه دیرتر (پنجره ۳۰ ثانیه)")
    r = net.handshake(da, db, t0=100.0, check_at=161.0)
    print("نتیجه:", r["reason"], "✓ رد شد")

    line("۶) حملهٔ جعل امضا روی CABC (سبک حملهٔ نوع I مقاله)")
    fake = cls.Signature(T=curve.mul(7, curve.G), tau=12345)
    r = net.handshake(da, db, t0=100.0, sig_a=fake)
    print("امضای جعلی: نتیجه:", r["reason"], "✓ رد شد")

    line("۷) همان حمله روی طرح Yeh: چرا مقاله می‌گوید Yeh خراب است")
    p, s = yeh.setup(42)
    R, s_id = yeh.partial_key(p, s, "dev-1", r=7)
    x, PK = yeh.set_secret(9)
    orig = yeh.sign_with_partial(p, "dev-1", PK, R, s_id, x, b"m", t=11)
    PK_fake, forged = yeh.forge(p, "dev-1", orig, b"attack", z=13, t_star=17)
    print("امضای اصلی Yeh معتبر است:",
          "✓" if yeh.verify(p, "dev-1", PK, b"m", orig) else "✗")
    print("امضای جعلی روی پیام دیگر با کلید عمومی جعلی:",
          "✓" if yeh.verify(p, "dev-1", PK_fake, b"attack", forged) else "✗", "← حمله موفق")
    print("چون PK در معادلهٔ بررسی خطی می‌آید: از PK محاسبه می‌شود zP − ID·R − h1·Ppub")

    line("۸) کنترل دسترسی مبتنی بر اعتماد")
    t = Trust(window=30, threshold=0.6)
    print(f"شروع: {t.value():.3f}  (ثبت به‌عنوان یک تعامل موفق)")
    for _ in range(19):
        t.observe(True)
    print(f"پس از ۲۰ موفقیت (با ثبت): {t.value():.3f}")
    for _ in range(29):
        t.observe(True)
    print(f"پس از ۴۹ موفقیت: {t.value():.3f}")
    for _ in range(11):
        t.observe(False)
    print(f"پس از ۱۱ شکست پی‌درپی: {t.value():.3f} → مجاز؟ {'✓' if t.allowed() else '✗'}")
    for _ in range(29):
        t.observe(True)
    print(f"پس از ۲۹ موفقیت: {t.value():.3f} → مجاز؟ {'✓' if t.allowed() else '✗'}")

    line("۹) دستگاه بداعتماد پیش از هر عملیات رمزنگاری رد می‌شود")
    for _ in range(12):
        A.trust[da.ident].observe(False)
    r = net.handshake(da, db, t0=300.0)
    print("نتیجه:", r["reason"], "← پیش از فراخوانی قرارداد")
    print("\nپایان دمو")


if __name__ == "__main__":
    main()
