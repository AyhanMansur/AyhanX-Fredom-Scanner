<div align="center">

<img width="1523" height="743" alt="Screenshot 2026-12-01 031602" src="https://github.com/user-attachments/assets/3ec61514-d58b-458c-911a-b13dd1716b98"/>

<a href="https://github.com/AyhanMansur/AyhanX-Fredom-Scanner">
  <img src="https://readme-typing-svg.demolab.com?font=Fira+Code&weight=600&size=22&pause=1200&color=24C6DC&center=true&vCenter=true&width=640&lines=One+scanner.+Two+tools.;IPv4+%7C+IPv6+%7C+Domains;Scan+then+build+proxy+links+instantly;Python+scanner+and+web+panel" alt="Typing animation"/>
</a>

<br/>

[![Platform](https://img.shields.io/badge/Linux%20%7C%20macOS%20%7C%20Windows-Any-FCC624?logo=linux)](https://github.com/AyhanMansur/AyhanX-Fredom-Scanner)
[![Python](https://img.shields.io/badge/Python-3.8%2B-3776AB?logo=python)](https://www.python.org)
[![Web](https://img.shields.io/badge/Web%20Panel-GitHub%20Pages-24C6DC?logo=github)](https://ayhanmansur.github.io/AyhanX-Fredom-Scanner/)
[![License](https://img.shields.io/badge/License-MIT-yellow)](https://github.com/AyhanMansur/AyhanX-Fredom-Scanner/blob/main/LICENSE)
[![Star](https://img.shields.io/github/stars/AyhanMansur/AyhanX-Fredom-Scanner?style=social)](https://github.com/AyhanMansur/AyhanX-Fredom-Scanner/)
[![Fork](https://img.shields.io/github/forks/AyhanMansur/AyhanX-Fredom-Scanner?style=social)](https://github.com/AyhanMansur/AyhanX-Fredom-Scanner/)

</div>

---

## 🌟 درباره پروژه

**AyhanX-Fredom-Scanner** رنج‌های IP و لیست دامنه‌ها را اسکن می‌کند، موارد فعال را نگه می‌دارد و آدرس هر کدام را داخل **قالب لینک پروکسی شما** می‌گذارد. دیگر لازم نیست برای هر آی‌پی یک کانفیگ را دستی ویرایش کنید؛ فقط یک‌بار لینک خود را وارد کنید و لیست آماده‌ای از لینک‌ها بگیرید.

> 🔒 **فقط پارامتر آدرس تغییر می‌کند.** بقیه‌ی بخش‌های لینک شما (پورت، SNI، مسیر، کلیدها و ...) دقیقاً همان‌طور که نوشته‌اید می‌ماند.

این پروژه دو ابزار دارد:

| | ابزار | فایل | مناسب برای |
|---|---|---|---|
| 🐍 | **اسکنر پایتون** | `ayhanx-scanner.py` | پینگ واقعی (ICMP)، رنج‌های بزرگ، کنترل کامل |
| 🌐 | **پنل وب** | `index.html` | بررسی سریع از هر مرورگر، بدون نصب |

---

## ⚡ شروع سریع

```bash
git clone https://github.com/AyhanMansur/AyhanX-Fredom-Scanner.git
cd AyhanX-Fredom-Scanner
cd AyhanX-FredomScanner
python3 ayhanx-scanner.py
```

یا پنل وب را مستقیم باز کنید: **[ayhanmansur.github.io/AyhanX-Fredom-Scanner](https://ayhanmansur.github.io/AyhanX-Fredom-Scanner/)**

```mermaid
flowchart LR
    A[🔗 قالب لینک] --> B[🎯 نوع اسکن]
    B --> C[🔢 محدودیت و ترد]
    C --> D[🔍 اسکن]
    D --> E[🧊 بررسی آی‌پی تمیز]
    E --> F[📦 ساخت لینک‌ها]
    F --> G[💾 ذخیره و کپی]
```

<details>
<summary><b>📋 اسکریپت چه چیزهایی می‌پرسد</b></summary>

<br/>

1. **قالب لینک پروکسی** (اختیاری): vless، vmess، trojan، ss یا hysteria. با `Enter` رد کنید.
2. **نوع اسکن**: رنج IPv4، رنج IPv6 یا لیست دامنه.
3. **محدودیت‌ها**: تعداد آیتم‌ها و تعداد ترد (پیش‌فرض `32`).
4. **اسکن**: نمایش زنده‌ی نتایج، خلاصه‌ی نهایی، لینک‌های ساخته‌شده و کپی در کلیپ‌بورد.

</details>

---

## 🐍 اسکنر پایتون

### پیش‌نیازها

- Python **3.8** یا بالاتر
- دستور `ping` روی سیستم (در ویندوز، مک و بیشتر توزیع‌های لینوکس موجود است)
- `curl` فقط برای گزینه‌ی `--cdn` (اختیاری)

> نیازی به `pip install` نیست؛ فقط از کتابخانه‌ی استاندارد استفاده می‌شود.

### اجرای غیرتعاملی

```bash
python3 ayhanx-scanner.py --yes --mode ipv4 --limit 500 --threads 64 \
  --template "vless://UUID@example.com:443?security=tls&type=ws#my-config"
```

### گزینه‌ها

| گزینه | کار | پیش‌فرض |
|:-:|---|:-:|
| `--template` | قالب لینک پروکسی؛ آدرس برای هر آی‌پی فعال جایگزین می‌شود | — |
| `--mode` | `ipv4` یا `ipv6` یا `domains` | پرسیده می‌شود |
| `--limit` | حداکثر تعداد آیتم برای اسکن | همه |
| `--threads` | تعداد پینگ همزمان (۱ تا ۲۵۶) | `32` |
| `--cdn` | دامنه CDN برای تأیید «آی‌پی تمیز» | — |
| `--out` | فایل خروجی | `scan-results.txt` |
| `--fresh` | دانلود دوباره‌ی لیست‌های کش‌شده | خاموش |
| `--no-copy` | رد کردن سؤال کلیپ‌بورد | خاموش |
| `--yes` | حالت غیرتعاملی با مقادیر پیش‌فرض | خاموش |

<details>
<summary><b>🔗 قالب‌های لینک پشتیبانی‌شده</b></summary>

<br/>

```text
vless://UUID@host:443?security=tls&type=ws&path=%2F#name
vmess://BASE64_JSON
trojan://PASSWORD@host:443?security=tls#name
ss://BASE64(method:password)@host:8388#name
hysteria2://host:443?auth=PASSWORD#name
```

آدرس IPv6 به‌صورت خودکار داخل `[ ]` قرار می‌گیرد.

</details>

---

## 🧊 آی‌پی‌های تمیز

اگر با `--cdn` یک دامنه‌ی پشت Cloudflare بدهید، آی‌پی‌های فعال از طریق همان دامنه تست می‌شوند و فقط آدرس‌هایی با پاسخ زیر **۱۵۰۰ میلی‌ثانیه** نگه داشته می‌شوند. لینک‌ها هم فقط برای همین آی‌پی‌های تأییدشده ساخته می‌شوند و بر اساس سرعت مرتب هستند.

> ⚠️ نتایج بسته به شبکه (موبایل، خانگی یا دیتاسنتر) متفاوت است. اگر آی‌پی‌ای پیدا کردید که خوب کار می‌کند، Pull Request بفرستید!

---

## 🌐 پنل وب

یک صفحه‌ی استاتیک که کاملاً داخل مرورگر شما اجرا می‌شود. هیچ داده‌ای به سرور ارسال نمی‌شود، به‌جز درخواست‌ها به هاست‌هایی که اسکن می‌کنید و دانلود لیست‌ها از همین مخزن.

- اسکن رنج IPv4، دامنه‌ها یا لیست دلخواه
- آمار زنده، نوار پیشرفت و جدول مرتب‌شده بر اساس تأخیر
- ساخت لینک از روی قالب، کپی و دانلود نتایج
- تم روشن و تاریک خودکار

<details>
<summary><b>🚀 نصب پنل روی GitHub Pages خودتان</b></summary>

<br/>

1. مخزن را **Fork** کنید
2. به **Settings › Pages** بروید
3. شاخه و پوشه‌ی root (یا `/docs`) را انتخاب کنید
4. آدرس `https://<username>.github.io/AyhanX-Fredom-Scanner/` را باز کنید

</details>

<details>
<summary><b>🔬 پنل وب چطور اسکن می‌کند</b></summary>

<br/>

مرورگرها نمی‌توانند ICMP ping بفرستند، پس پنل یک درخواست HTTPS به هر هاست می‌فرستد و زمان آن را اندازه می‌گیرد:

| حالت | رفتار | مناسب برای |
|---|---|---|
| **Strict** | فقط پاسخ‌های HTTPS معتبر | دامنه‌ها |
| **Loose** | ردّ سریع TLS را هم می‌شمارد (`tls?`) | راهنمایی برای آی‌پی‌ها، نه اثبات |

برای نتیجه‌ی دقیق از اسکنر پایتون استفاده کنید.

</details>

---

## 📁 ساختار مخزن

```text
.
├── ayhanx-scanner.py      # اسکنر پایتون
├── index.html             # پنل وب (GitHub Pages)
├── domains.txt            # لیست دامنه‌ها
├── IPV4.Range.txt         # رنج‌های IPv4
├── IPV6.Range.txt         # رنج‌های IPv6
└── README.md
```

---

## 🛡 حریم خصوصی

- 💾 لیست‌های دانلودشده به‌صورت محلی کش می‌شوند: `domains_cache.txt`، `ranges_v4_cache.txt`، `ranges_v6_cache.txt`
- 📄 نتایج فقط روی دستگاه خودتان ذخیره می‌شوند
- 🌐 پنل وب چیزی ذخیره نمی‌کند و آنالیتیکس ندارد

---

## ⚠️ محدودیت‌ها

- پنل وب نمی‌تواند پینگ واقعی بفرستد و برای IPv6 پشتیبانی نمی‌شود.
- اسکن رنج‌های بزرگ IPv6 به‌طور پیش‌فرض روی ۶۵٬۵۳۶ هاست محدود می‌شود (با `--limit` تغییر دهید).
- تعداد ترد زیاد می‌تواند برای بعضی شبکه‌ها شبیه ترافیک مشکوک باشد؛ منطقی باشید.
- فقط رنج‌ها و هاست‌هایی را اسکن کنید که اجازه‌ی تست‌شان را دارید.

---

## 🔗 **لینک‌های مفید**

| منبع | آدرس |
|---|---|
| مخزن این پروژه | [AyhanMansur/AyhanX-Fredom-Scanner](https://github.com/AyhanMansur/AyhanX-Fredom-Scanner) |
| نصب‌کننده‌ی کانفیگ برای 3x-ui، Pasarguard و Marzban | [AyhanMansur/AyhanX-Direct](https://github.com/AyhanMansur/AyhanX-Direct) |
| پنل وب | [ayhanmansur.github.io/AyhanX-Fredom-Scanner](https://ayhanmansur.github.io/AyhanX-Fredom-Scanner/) |

---

## 🤝 **مشارکت!**

* یک **Issue** باز کنید
* یک **Pull Request** بفرستید
* یا یک **Star** ⭐ بدهید تا دیگران هم پیدا کنند!

---

## 📜 **مجوز**

این پروژه تحت مجوز **MIT** منتشر شده است: آزاد برای استفاده، تغییر و توزیع.

---

<p align="center">
  <b>ساخته‌شده با ❤️ توسط Ayhan Mansur</b>
</p>
