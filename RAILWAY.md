# Railway'ga joylash (Xarakterim)

Loyiha `Dockerfile` bilan yig'iladi. Railway'da **uchta qism** bo'ladi:
PostgreSQL bazasi, sayt (web) va Telegram bot. Sayt va bot bitta GitHub
repodan, bitta Dockerfile'dan ishlaydi, faqat ishga tushirish buyrug'i farq qiladi.

## 1. Kodni GitHub'ga yuklash

```powershell
git status                 # .env va *.db ro'yxatda BO'LMASLIGI kerak
git add -A
git commit -m "Kunlik vaziyatlar, seriya mukofotlari, Railway"
git push
```

`.env` (parollar, bot tokeni) `.gitignore` da — GitHub'ga chiqmaydi. Uni hech qachon
qo'lda qo'shmang.

## 2. Railway loyihasi

1. **New Project → Deploy from GitHub repo** → shu repo. Bu birinchi xizmat — **sayt**.
2. **New → Database → PostgreSQL** — baza qo'shiladi.
3. Sayt xizmati → **Settings → Networking → Generate Domain** — sayt manzili olinadi.

## 3. Sayt o'zgaruvchilari (Variables)

| O'zgaruvchi | Qiymat |
|---|---|
| `DATABASE_URL` | PostgreSQL xizmatining `DATABASE_URL` iga havola (Railway'da "Add Reference") |
| `SECRET_KEY` | `python -c "import secrets; print(secrets.token_urlsafe(48))"` natijasi |
| `DEBUG` | `false` |
| `PUBLIC_BASE_URL` | 2-bosqichda olingan manzil, masalan `https://xarakterim.up.railway.app` |
| `QUESTION_VARIANTS` | `V3` |
| `ADMIN_USERNAME`, `ADMIN_PASSWORD_HASH` | README'dagi buyruq bilan hosil qilingan hash |
| `BOT_TOKEN`, `BOT_USERNAME` | BotFather'dan |
| `ADMIN_TELEGRAM_IDS` | cheklarni tasdiqlaydigan adminlar ID si |
| `PAYMENT_CARD_NUMBER`, `PAYMENT_CARD_HOLDER`, `PREMIUM_PRICE` | to'lov ma'lumotlari |

Har ishga tushishda sayt o'zi: bazani yangilaydi (`alembic upgrade head`), V3 savollari
bo'lmasa yuklaydi, keyin ishga tushadi. Port Railway'ning `PORT` o'zgaruvchisidan olinadi.

## 4. Bot xizmati

1. **New → GitHub Repo** → o'sha repo (ikkinchi xizmat).
2. **Settings → Deploy → Custom Start Command**: `python -m bot.main`
3. Variables: saytdagi bilan bir xil (`DATABASE_URL`, `BOT_TOKEN`, `PUBLIC_BASE_URL` va boshqalar).
4. Bot **faqat bitta nusxada** ishlashi kerak (replicas = 1): ikkita nusxa Telegram'dan
   bir xil xabarlarni olishga urinib, xato beradi.

Bot ichida ikki fon ishi bor: xabarlar navbati va har kuni 09:00 (Toshkent) da kunlik
vaziyatlar xabarini navbatga qo'yish. Alohida cron kerak emas.

## 5. Tekshirish

- `https://<manzil>/health` — `ok` qaytishi kerak.
- `https://<manzil>/` — kirish sahifasi, testni oxirigacha o'ting.
- `https://<manzil>/admin` — kirish, "Kunlik vaziyatlar" bloki ko'rinadi.
- Botga `/start`, keyin `/bugun` — birinchi vaziyat chiqadi.

## Eslatma: baza avval to'ldirilgan bo'lsa

Agar Railway'dagi bazada V3 savollari **eski** matn bilan allaqachon bo'lsa, avtomatik
yuklash ularni almashtirmaydi. Bir marta qo'lda yangilang (Railway → sayt xizmati →
shell yoki `railway run`):

```bash
python -m app.seed --variant V3 --language uz --force --yes
```
