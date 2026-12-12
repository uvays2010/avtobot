# AVTOBOT

Professional Telegram avtomobil boshqaruv boti. Python 3.12 va Aiogram 3 asosida qurilgan; SQLite ma’lumot bazasi, APScheduler eslatmalari, PDF hisobotlar va Telegram ichidagi admin panelni qo‘llaydi.

## 1. Tezkor ishga tushirish

Windows PowerShell terminalida:

```powershell
cd AVTOBOT
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

.env faylidagi `BOT_TOKEN` qiymatini @BotFather dan olingan token bilan to‘ldiring. Bir nechta administratorlarni vergul bilan yozing:

```env
BOT_TOKEN=123456789:token
ADMIN_IDS=123456789,987654321
TIMEZONE=Asia/Tashkent
```

Botni ishga tushiring:

```powershell
python main.py
```

Telegramda `/start` va `/id` buyrug‘ini yuboring.

## 2. Xususiyatlar

- Foydalanuvchi profili
- Bir nechta avtomobil, asosiy avtomobil, kilometr
- Yoqilg‘i, texnik xizmat va xarajat yozuvlari
- Sana va kilometr asosidagi eslatmalar
- Kunlik, haftalik, oylik va yillik statistika
- PDF hisobot
- Tasdiqlangan avtoservislar katalogi
- Administrator hisob statistikasi va ommaviy xabar
- Foydalanuvchi ma’lumotlarini Telegram ID orqali ajratish

## 3. Ma’lumotlar bazasi

Birlamchi SQLite fayli `avtobot.db` bo‘ladi. Bot birinchi ishga tushganda jadvallar avtomatik yaratiladi. Ma’lumotlar qayta ishga tushganda saqlanib qoladi.

## 4. Testlar

```powershell
pytest -q
```

## 5. 24/7 ishlash

VPS (Ubuntu 22.04+):

```bash
sudo apt update
sudo apt install -y python3.12 python3.12-venv
cd /srv
# loyihani joylashtiring
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
nano .env
```

Systemd konfiguratsiyasi `/etc/systemd/system/avtobot.service`:

```ini
[Unit]
Description=AVTOBOT Telegram Bot
After=network.target

[Service]
Type=simple
WorkingDirectory=/srv/AVTOBOT
ExecStart=/srv/AVTOBOT/.venv/bin/python /srv/AVTOBOT/main.py
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl daemon-reload
sudo systemctl enable avtobot
sudo systemctl start avtobot
sudo systemctl status avtobot
sudo journalctl -u avtobot -f
```

## 6. Xavfsizlik

- Token faqat `.env`da saqlansin.
- `.env` va SQLite fayllarini Gitga qo‘shmang.
- `ADMIN_IDS`dagi Telegram ID’larga faqat ishonchli administratorlarni qo‘shing.
- Production muhitida botni systemd/Docker va HTTPS bilan himoyalangan serverda ishga tushiring.
