# MBTI Shaxsiyat Testi Platformasi

Oʻzbek tilidagi MBTI (16 tip) shaxsiyat testi platformasi: veb-test, natija sahifasi,
premium natijani qoʻlda (karta orqali) toʻlash oqimi, Telegram bot orqali chek qabul qilish
va admin panelda moderatsiya.

Loyiha ikki jarayondan iborat:

- **web** — FastAPI ilovasi (`uvicorn app.main:app`): test, natija, admin panel;
- **bot** — aiogram 3 boti (`python -m app.bot`): premium deep-link, chek (kvitansiya) qabul qilish,
  adminga tasdiqlash/rad etish tugmalari.

---

## 1. Asosiy imkoniyatlar

- 16 tipli MBTI testi (savollar va natija matnlari bazadan oʻqiladi, oʻzbek tilida).
- Sessiyaga bogʻlangan token: natija `/personality/result/{token}` manzilida ochiladi.
- Bepul qisqa natija va **premium** toʻliq natija.
- Premium toʻlov oqimi: natija sahifasidan → Telegram deep-link (`?start=premium_<token>`) →
  bot chekni qabul qiladi → admin (bot tugmasi yoki admin panel) tasdiqlaydi → sessiya
  `is_premium = true` boʻladi.
- Admin panel: sessiyalar, analitika, premium soʻrovlar moderatsiyasi.
- Oʻsish kanallari:
  - **Ommaviy ulashish sahifasi** `/r/{share_code}` — cookie talab qilmaydi, faqat xarakter
    tipi va oʻlchovlarni koʻrsatadi (premium tahlil, toʻlov maʼlumotlari va sessiya tokeni
    unga chiqmaydi). Har tip uchun Open Graph rasmi bilan Telegram/ijtimoiy tarmoqlarda
    oldindan koʻrinadi.
  - **Test tarixi** `/personality/history` — shu brauzerda tugallangan testlar va birinchi
    hamda oxirgi urinish orasidagi oʻlchov siljishi.
  - **Ikki til** (oʻzbek/rus): interfeys, oʻlchov nomlari va 16 tipning natija kontenti.
- Mahsulot imkoniyatlari:
  - **Juftlik mosligi** `/relationship` — ikki tipni solishtiradi, natija manzili
    (`/relationship/INFP-ESTJ`) sessiyaga bogʻlanmagan va ulashiladi.
  - **PDF hisobot** `/personality/result/{token}/pdf` — faqat premium va faqat egasi uchun;
    toʻlov tasdiqlangach bot uni Telegramga ham yuboradi.
  - **Jamoa / HR rejimi** `/team` — taklif havolasi boʻyicha xodimlar qoʻshiladi, panelda
    tarkib, oʻlchovlar muvozanati va boʻshliqlar koʻrinadi. Taklif kodi va boshqaruv kodi
    ataylab ajratilgan: havolani olgan xodim panelni ocha olmaydi.
  - **Savol banki va A/B test** — bir nechta savol toʻplami yonma-yon yashaydi, taqsimot
    `QUESTION_VARIANTS` bilan boshqariladi, natijalar admin panelida solishtiriladi.
  - **Botda toʻliq test** — `/test` buyrugʻi bilan testni Telegram ichida topshirish
    (veb bilan bir xil savollar va bir xil ball hisoblash).
  - **Referal: doʻst taklif qilib bepul premium** — natija sahifasidagi havola
    (`/personality?ref=<ulashish-kodi>`) orqali `REFERRAL_REQUIRED_COMPLETIONS` ta odam
    testni tugatsa, taklif qilgan odamga premium `REFERRAL_REWARD_DAYS` kunga ochiladi.
    Alohida kod qoʻshilmadi: mavjud ulashish kodining OʻZI referal havolasi, ya'ni
    allaqachon tarqatilgan havolalar ham ishlaydi. Mukofot `is_premium` ga tegmaydi —
    u faqat `premium_until` ni suradi, shuning uchun bepul muddat hisobotlarda sotuv
    boʻlib koʻrinmaydi. PDF ataylab faqat toʻlangan premiumda qoladi.
  - **AI maslahatlar** — premium boʻlimida xarakter tipi asosida `AI_ADVICE_COUNT` ta
    amaliy maslahat. Alohida POST bilan soʻraladi va natija bazaga yoziladi: sahifa
    render qilinishi tashqi xizmatga bogʻliq emas. Soʻrovda shaxsiy maʼlumot yoʻq —
    faqat MBTI tipi va oʻlchov foizlari. `AI_API_KEY` boʻsh boʻlsa funksiya oʻchiq.
- Operatsion imkoniyatlar:
  - **Chek rasmi admin panelida** — Telegram `getFile` ni proxy qiluvchi autentifikatsiyalangan
    endpoint; bot tokeni brauzerga chiqmaydi.
  - **Koʻp admin va rollar** `/admin/users` — `egasi` / `moderator` / `kuzatuvchi`. Ruxsat
    tekshiruvi bitta joyda va **fail-closed**: ruxsati eʼlon qilinmagan admin marshruti
    hech kimga ochilmaydi. Rol cookieʼda saqlanmaydi, har soʻrovda bazadan oʻqiladi —
    hisobni oʻchirish yoki rolni pasaytirish darhol kuchga kiradi.
  - **Audit jurnali** `/admin/audit` — kirish, moderatsiya, eksport va hisob oʻzgarishlari.
    Yozuvda token, toʻlov kodi yoki chek `file_id` saqlanmaydi.
  - **Voronka** `/admin` — tashrif → boshlandi → tugadi → toʻlov soʻrovi → chek → tasdiq.
    Kogorta birinchi tashrif kuni boʻyicha, shuning uchun bosqichlar bir-biridan oshib
    ketmaydi. 7/30/90 kun va savol toʻplami boʻyicha filtr, oxirgi 14 kun dinamikasi.
  - **CSV eksport** — sessiyalar va toʻlovlar (Excel uchun BOM + `;`). Token, toʻlov kodi,
    ulashish kodi va chek `file_id` **hech qachon** chiqmaydi; matn kataklari formulaga
    aylanmaydi.
  - **Bildirishnoma navbati** `/admin/notifications` — har xabar holat oʻzgarishi bilan bitta
    tranzaksiyada navbatga yoziladi, bot jarayonidagi ishchi uni yetkazadi va qayta urinadi.
  - **Maʼlumotlarni saqlash siyosati** `/admin/retention` — eskirgan sessiyalarni tozalash;
    buzgʻunchi amallar faqat CLI da.
  - **Referal va AI koʻrsatkichlari** `/admin` — havola orqali kelganlar, tugatganlar,
    berilgan mukofotlar, ochiq bepul muddatlar; AI boʻyicha tayyor/xato, bugungi hisob va
    sarflangan tokenlar. Tugatish foizi haddan tashqari yuqori boʻlsa panel ogohlantiradi.

### Operatsion buyruqlar

```bash
python -m app.admins list                                  # admin hisoblari
python -m app.admins create --username dilnoza --role moderator --telegram-id 123456
python -m app.admins set-password --username dilnoza       # parol soʻraladi (tarixda qolmaydi)
python -m app.admins set-role --username dilnoza --role viewer
python -m app.admins deactivate --username dilnoza

python -m app.retention                                    # nima oʻchirilishini koʻrsatadi
python -m app.retention --apply                            # siyosatni bajaradi
python -m app.retention --apply --rule visited --max-rows 5000
```

`python -m app.admins` — panelga kira olmay qolganda ("oxirgi egani oʻchirib qoʻydim",
"parolni unutdim") ishlatiladigan zaxira yoʻl.

### Savol toʻplamlari (A/B test)

**V3 — sodda tildagi savollar.** Alohida toʻplam, V2 va eski javoblarga tegmaydi:

```bash
python -m app.seed --variant V3 --language uz --force --yes   # V3 savollari + yangi oʻzbekcha natija matni
python -m app.seed --variant V3 --verify                      # 48 ta boʻlishi kerak
```

Soʻng `.env` da `QUESTION_VARIANTS=V3` (hammaga) yoki `QUESTION_VARIANTS=V2:50,V3:50` (solishtirish).
V2 ga qaytish: `QUESTION_VARIANTS=V2`.

```bash
python -m app.seed --variant B --yes     # B toʻplamini yuklash (soʻng uni tahrirlaysiz)
```

Soʻng `.env` da taqsimotni yoqing:

```
QUESTION_VARIANTS=A:70,B:30
```

Variant sessiya yaratilganda bir marta tanlanadi va test davomida oʻzgarmaydi. Ikkitadan
ortiq toʻplam boʻlsa, admin paneli boshiga voronka jadvali chiqadi (tashrif → tugatish →
premium konversiyasi).

### PDF shriftlari

`app/pdf/fonts/` da subset qilingan Inter (lotin + kirill, ~67 KB) saqlanadi — reportlabʼning
oʻrnatilgan shriftlarida kirill ham, oʻzbek tutuq belgisi ham yoʻq. Yangilash:

```bash
python scripts/fetch_pdf_fonts.py
```

### Open Graph rasmlari

`app/static/images/og/{TIP}.png` — 16 ta tayyor rasm repoda saqlanadi, shuning uchun ish
vaqtida generatsiya ham, shrift fayli ham kerak emas. Dizayn oʻzgarsa qayta yarating:

```bash
python scripts/generate_og_images.py
```

Skript Inter shriftini (OFL) `.fontcache/` ga yuklab oladi — u repoga qoʻshilmaydi.

---

## 2. Arxitektura

Qatlamlar aniq ajratilgan: **router → service → repository → model**.

```
                          ┌───────────────────┐
   Foydalanuvchi ────────►│  Browser (Jinja2) │
                          └─────────┬─────────┘
                                    │ HTTP
                     ┌──────────────▼───────────────────────────┐
                     │ app/main.py — FastAPI                    │
                     │ app/routers/  personality | admin |      │
                     │               relationship               │
                     │   HTTP, form, session cookie, template   │
                     └──────────────┬───────────────────────────┘
                                    │
                     ┌──────────────▼───────────────────────────┐
                     │ app/services/                            │
                     │   personality_service, personality_scoring│
                     │   premium_payment_service                │
                     │   admin_analytics_service                │
                     │   biznes-mantiq, HTTP dan xabarsiz       │
                     └──────────────┬───────────────────────────┘
                                    │
                     ┌──────────────▼───────────────────────────┐
                     │ app/repositories/                        │
                     │   personality_repository, payment_...    │
                     │   faqat SQLAlchemy soʻrovlari            │
                     └──────────────┬───────────────────────────┘
                                    │
                     ┌──────────────▼───────────────────────────┐
                     │ app/models/ — SQLAlchemy 2.0 ORM         │
                     └──────────────┬───────────────────────────┘
                                    │
                          ┌─────────▼─────────┐
                          │ PostgreSQL/SQLite │
                          └─────────▲─────────┘
                                    │ bir xil service qatlami
                     ┌──────────────┴───────────────────────────┐
                     │ app/bot/ — aiogram 3 (alohida jarayon)   │
                     │   handlers.py: deep-link, chek, moderatsiya│
                     └──────────────────────────────────────────┘
```

Papkalar:

| Yoʻl | Vazifasi |
| --- | --- |
| `app/main.py` | FastAPI ilovasi, middleware, router registratsiyasi |
| `app/config.py` | `Settings` (pydantic-settings), `.env` dan oʻqiydi |
| `app/database.py` | engine, `SessionLocal`, `Base`, `get_db` dependency |
| `app/routers/` | HTTP qatlami (`/personality`, `/admin`, `/relationship`) |
| `app/services/` | biznes-mantiq (scoring, premium toʻlov, analitika) |
| `app/repositories/` | baza soʻrovlari |
| `app/models/` | ORM modellar va enumlar |
| `app/personality/` | domen yordamchilari (theme, payment code, session binding) |
| `app/seed/` | savollar va natija matnlarining boshlangʻich maʼlumotlari |
| `app/bot/` | aiogram bot (`python -m app.bot`) |
| `app/templates/`, `app/static/` | Jinja2 shablonlar va statik fayllar |
| `alembic/` | migratsiyalar |
| `tests/` | pytest testlari |

---

## 3. Talablar

- **Python 3.10+** (CI 3.10 va 3.12 da tekshiradi)
- **PostgreSQL 14+** (production) yoki **SQLite** (lokal ishlanma uchun yetarli)
- Telegram bot tokeni (premium oqimi uchun; testlarni ishga tushirishga shart emas)

---

## 4. Oʻrnatish

```bash
git clone <repo-url> akbar_mbti
cd akbar_mbti

# virtual muhit
python -m venv .venv
# Windows (PowerShell):
.venv\Scripts\Activate.ps1
# Linux / macOS:
source .venv/bin/activate

pip install --upgrade pip
pip install -r requirements.txt -r requirements-dev.txt
```

`requirements.txt` — ishlab turgan ilova uchun; `requirements-dev.txt` — testlar va lint
(pytest, pytest-cov, httpx, ruff, mypy). `requirements-dev.txt` oʻzi `requirements.txt` ni
ham tortadi, shuning uchun lokal ishlanmada `pip install -r requirements-dev.txt` yetarli.

> **PostgreSQL uchun driver.** `psycopg2-binary` `requirements.txt` da izohga olingan, chunki
> lokal ishlanma SQLite da ketadi. Postgres ga ulanadigan boʻlsangiz uni qoʻlda oʻrnating:
> `pip install psycopg2-binary==2.9.11`. Docker image buni allaqachon oʻz ichiga oladi.

---

## 5. `.env` sozlash

`.env.example` dan nusxa oling va qiymatlarni oʻzingiznikiga almashtiring:

```bash
cp .env.example .env      # Windows: copy .env.example .env
```

### Asosiy

| Kalit | Nima qiladi | Eslatma |
| --- | --- | --- |
| `DATABASE_URL` | Baza ulanish satri | Prod: `postgresql+psycopg2://user:pass@host:5432/mbti`. Lokal: `sqlite:///./mbti_dev.db` |
| `SECRET_KEY` | Session cookie'ni imzolaydi (`SessionMiddleware`). Oʻzgarsa — barcha admin sessiyalari bekor boʻladi | **Majburiy.** `python -c "import secrets; print(secrets.token_urlsafe(48))"` |
| `DEBUG` | Xavfsizlik tekshiruvlari rejimi: `true` — faqat ogohlantirish, `false` — xato boʻlsa ilova **ishga tushmaydi** | Productionda `false` |
| `PUBLIC_BASE_URL` | Ilovaning tashqi manzili; bot yuboradigan natija havolalari shundan quriladi | Prod: `https://example.uz`. `DEBUG=false` da `localhost`/`127.0.0.1` qabul qilinmaydi |

### Admin panel

| Kalit | Nima qiladi | Eslatma |
| --- | --- | --- |
| `ADMIN_USERNAME` | `/admin/login` uchun login | `DEBUG=false` da `admin` boʻlishi mumkin emas |
| `ADMIN_PASSWORD_HASH` | Admin parolining **bcrypt hash'i** — ochiq parol hech qayerda saqlanmaydi | Productionda majburiy; quyidagi buyruq bilan hosil qilinadi |
| `ADMIN_PASSWORD` | Faqat lokal qulaylik uchun ochiq parol: `DEBUG=true` da ishga tushishda hashlanadi | `DEBUG=false` da **qabul qilinmaydi**; `admin` qiymati taqiqlangan |
| `ADMIN_ENV_LOGIN_ENABLED` | `.env` dagi zaxira hisob bilan kirishni yoqadi | Standart `true`. `false` qilishdan **oldin** bazada faol egani yarating (`python -m app.admins create`) |

Qoʻshimcha hisoblar bazada saqlanadi (`/admin/users` yoki `python -m app.admins`). `.env` dagi hisob — zaxira yoʻl: u uchun bazada qator yaratilmaydi va u har doim `egasi` huquqida ishlaydi. Bazada shu nom bilan qator boʻlsa, **oʻsha qator hokim** — ya'ni uni oʻchirish `.env` orqali kirishni ham yopadi.

### Telegram

| Kalit | Nima qiladi | Eslatma |
| --- | --- | --- |
| `BOT_TOKEN` | @BotFather bergan token; bot shu token bilan ishga tushadi | Boʻsh boʻlsa `python -m app.bot` ishlamaydi |
| `BOT_USERNAME` | Chekni **haqiqatda qabul qiladigan** bot username'i (`@` siz). Deep-link shundan quriladi: `https://t.me/<BOT_USERNAME>?start=premium_<token>` | `BOT_TOKEN` egasi bilan **bitta va oʻsha** bot boʻlishi shart |
| `PAYMENT_SUPPORT_BOT_USERNAME` | Koʻrsatiladigan qoʻllab-quvvatlash boti | `BOT_USERNAME` boʻsh boʻlsa zaxira sifatida ishlatiladi |
| `ADMIN_TELEGRAM_ID` | Botda moderatsiya qila oladigan asosiy Telegram user ID (raqam) | ID ni @userinfobot dan oling |
| `ADMIN_TELEGRAM_IDS` | Bir nechta ID, vergul bilan: `111,222`. `ADMIN_TELEGRAM_ID` bilan birlashtiriladi | Chek **hammasiga** yuboriladi. `admin_users` dagi Telegram ID lar ham qoʻshiladi, lekin ular roli boʻyicha cheklanadi |

### Premium toʻlov

| Kalit | Nima qiladi | Eslatma |
| --- | --- | --- |
| `PREMIUM_PRICE` | Premium narxi (soʻm, butun son) | Standart: `9990` |
| `PAYMENT_CARD_NUMBER` | Toʻlov qabul qilinadigan karta raqami | **Hech qachon repoga commit qilmang** — 9-boʻlimga qarang |
| `PAYMENT_CARD_HOLDER` | Karta egasining ismi (natija sahifasida koʻrsatiladi) | |

### Monitoring va rate limit

| Kalit | Nima qiladi | Eslatma |
| --- | --- | --- |
| `SENTRY_DSN` | Xatoliklarni Sentry ga yuboradi | Boʻsh boʻlsa Sentry oʻchiq |
| `SENTRY_TRACES_SAMPLE_RATE` | Tracing namunasi ulushi (`0.0`–`1.0`) | Prod uchun `0.05` atrofida yetarli |
| `LOG_LEVEL` | Root logger darajasi | `INFO` (standart), `DEBUG`, `WARNING`… |
| `ACCESS_LOG` | uvicorn access log'ini yoqadi | Standart `false`: aks holda yoʻlda natija tokeni log'ga tushadi |
| `RATE_LIMIT_ENABLED` | Soʻrov cheklovlarini yoqadi/oʻchiradi | Productionda `true` |
| `RATE_LIMIT_DEFAULT` | Barcha yoʻnalishlar uchun standart cheklov | `120/minute` |
| `RATE_LIMIT_LOGIN` | Admin login uchun qatʼiyroq cheklov (brute-force'ga qarshi) | `5/minute` |
| `RATE_LIMIT_STORAGE_URI` | slowapi saqlagichi | `memory://` yoki `redis://host:6379`. Bir nechta worker boʻlsa Redis kerak |

### Bildirishnoma navbati

| Kalit | Nima qiladi | Eslatma |
| --- | --- | --- |
| `OUTBOX_MAX_ATTEMPTS` | Bitta xabar uchun urinishlar soni | Standart `8`. Flood-limit urinish hisoblanmaydi |
| `OUTBOX_POLL_SECONDS` | Navbat boʻsh boʻlganda ishchi qancha kutadi | Standart `5` |
| `OUTBOX_BATCH_SIZE` | Bir yurishda nechta qator band qilinadi | Standart `5` |
| `OUTBOX_LEASE_SECONDS` | Band qilingan qator shuncha vaqtdan keyin qaytariladi | Standart `180`. Jarayon oʻlsa qator yoʻqolmaydi |
| `OUTBOX_OVERDUE_MINUTES` | Shundan uzoq kutgan xabar panelda ogohlantirish sifatida koʻrinadi | Standart `15` |

### Eksport va saqlash muddati

| Kalit | Nima qiladi | Eslatma |
| --- | --- | --- |
| `EXPORT_MAX_ROWS` | CSV eksportdagi qatorlar chegarasi | Standart `50000`; oshsa 400 va "diapazonni toraytiring" |
| `RETENTION_VISITED_DAYS` | Boshlanmagan sessiyalar shuncha kundan keyin **oʻchiriladi** | Standart `30`. **`0` = qoida oʻchirilgan**, manfiy qiymat qabul qilinmaydi |
| `RETENTION_INCOMPLETE_DAYS` | Tashlab ketilgan sessiyalar shuncha kundan keyin **anonimlashtiriladi** | Standart `90`. Qator oʻchirilmaydi — voronka tarixi buzilmaydi |
| `RETENTION_OUTBOX_DAYS` | Yakunlangan bildirishnomalar shuncha kundan keyin oʻchiriladi | Standart `30`. Yuborilmagan xabar **hech qachon** oʻchirilmaydi |
| `RETENTION_AUDIT_DAYS` | Auditning oddiy yozuvlari (kirish) shuncha kundan keyin oʻchiriladi | Standart `730`. Pul, rol va eksport yozuvlari hech qachon tozalanmaydi |

Toʻlov qatori, jamoa aʼzosi yoki premiumga tegishli sessiya **hech bir qoida bilan**
oʻchirilmaydi: shart soʻrovning oʻzida (`NOT EXISTS`) va oʻchirishdan oldin yana bir marta
tekshiriladi. Oʻchiriladigan sessiyalar avval kunlik agregatga yigʻiladi, shuning uchun
voronka va A/B sonlari tozalashdan keyin ham oʻzgarmaydi.

### Referal va AI maslahatlar

| Kalit | Nima qiladi | Eslatma |
| --- | --- | --- |
| `REFERRAL_ENABLED` | Referal blokini va mukofotni yoqadi | Standart `true`; `false` boʻlsa havola koʻrsatilmaydi va mukofot berilmaydi |
| `REFERRAL_REQUIRED_COMPLETIONS` | Bitta mukofot uchun kerakli **tugatilgan** testlar soni | Standart `2`. Nol qabul qilinmaydi |
| `REFERRAL_REWARD_DAYS` | Har mukofot beradigan kun | Standart `3`. Muddat **uzayadi**, boshidan boshlanmaydi |
| `REFERRAL_MAX_REWARD_DAYS` | Yigʻilgan bepul muddat chegarasi | Standart `30`. Bitta mukofot muddatidan kichik boʻlishi mumkin emas |
| `AI_API_KEY` | Anthropic kaliti | **Boʻsh boʻlsa funksiya butunlay oʻchiq** va tugma koʻrinmaydi |
| `AI_BASE_URL` | API manzili | Standart `https://api.anthropic.com` |
| `AI_MODEL` | Model nomi | Standart `claude-sonnet-5` |
| `AI_ADVICE_COUNT` | Nechta maslahat | Standart `5`. Kam kelsa javob rad etiladi — yarim natija koʻrsatilmaydi |
| `AI_TIMEOUT_SECONDS` | Bitta chaqiruv chegarasi | Standart `30` |
| `AI_MAX_OUTPUT_TOKENS` | Javob uzunligi chegarasi | Standart `1500` |
| `AI_DAILY_LIMIT` | Kuniga nechta **sessiyaga** javob yaratiladi (Toshkent kuni) | Standart `200`. Eng yomon holatda chaqiruvlar `AI_DAILY_LIMIT * AI_MAX_ATTEMPTS` |
| `AI_MAX_ATTEMPTS` | Bitta sessiya uchun urinishlar | Standart `3`. Kalit notoʻgʻri boʻlsa urinishlar **darhol** tugatiladi |
| `RATE_LIMIT_AI_ADVICE` | IP boʻyicha chegara | Standart `10/hour` |

Suiisteʼmolga qarshi qoidalar: havola faqat **boshlanmagan** sessiyaga biriktiriladi
(tugatilgan testni keyin kimningdir hisobiga oʻtkazib boʻlmaydi) va brauzerda allaqachon
tugatilgan test boʻlsa biriktirilmaydi (oʻz havolangni oʻzing bosish yoki bitta brauzerda
qayta-qayta topshirish). Yopilmagan yoʻl — har safar toza brauzer profilida 24 ta savolga
javob berish; buni toʻsish uchun IP yoki qurilma izi kerak boʻlardi, loyiha esa ularni
ataylab yigʻmaydi. Shuning uchun mukofot yuqoridan cheklangan va admin panelida referal
koʻrsatkichlari koʻrinib turadi.

### Xavfsizlik va sessiya

| Kalit | Nima qiladi | Eslatma |
| --- | --- | --- |
| `SECURE_COOKIES` | Cookie'ni faqat HTTPS'ga bogʻlaydi va HSTS sarlavhasini qoʻshadi | Koʻrsatilmasa `DEBUG` boʻyicha aniqlanadi (prod: yoqiq) |
| `SESSION_MAX_AGE` | Admin sessiyasining **mutlaq** muddati (sekund) | Standart `28800` (8 soat). Kirish vaqti sessiyada saqlanadi, shuning uchun cookieʼni ishlatib turish muddatni uzaytirmaydi |
| `TRUSTED_PROXIES` | `X-Forwarded-*` sarlavhalariga ishoniladigan proxy manzillari (vergul bilan) | Standart `127.0.0.1`; hammasi uchun `*` |
| `CONTENT_SECURITY_POLICY` | CSP sarlavhasini toʻliq almashtiradi | Koʻrsatilmasa qatʼiy standart (`default-src 'self'`, faqat `/static`) |

### Admin parol hash'ini hosil qilish

```bash
python -c "from app.config import hash_password; print(hash_password('YANGI-PAROL'))"
```

Chiqqan `$2b$...` satrni `.env` dagi `ADMIN_PASSWORD_HASH=` ga qoʻying va `ADMIN_PASSWORD` ni
boʻsh qoldiring. Ochiq parolni hech qayerda saqlamang va shell tarixidan oʻchiring
(`history -d`; PowerShell'da `Clear-History`).

> `DEBUG=false` boʻlganda `app/config.py` sozlamalarni tekshiradi va yuqoridagi qoidalar
> buzilsa `RuntimeError` bilan **ishga tushishdan bosh tortadi**. Bu ataylab shunday: notoʻgʻri
> sozlangan ilova jimgina productionga chiqib ketmasligi kerak.

---

## 6. Baza: migratsiya va seed

Sxema **faqat Alembic** orqali yaratiladi — `Base.metadata.create_all()` ishlatilmaydi.
Shuning uchun ilovani ishga tushirishdan oldin migratsiyalarni qoʻllash shart:

```bash
alembic upgrade head
```

Foydali buyruqlar:

```bash
alembic current              # hozirgi revision
alembic history --verbose    # migratsiya zanjiri
alembic revision -m "izoh"   # yangi boʻsh migratsiya
alembic downgrade -1         # bitta orqaga
```

Boshlangʻich maʼlumotlar (savollar va natija matnlari) alohida CLI orqali yuklanadi.
Standart chaqiruv **ikkala til** natija kontentini ham yuklaydi (`uz` va `ru`):

```bash
python -m app.seed                  # savollar + natija matnlari (uz, ru)
python -m app.seed --language ru    # faqat bitta til
python -m app.seed --force --yes    # mavjud matnlarni joyida almashtiradi
python -m app.seed --help
```

Foydalanuvchi tilni `?lang=ru` bilan yoki brauzer sozlamasi orqali tanlaydi; tanlangan
til uchun natija yozuvi topilmasa sahifa `uz` kontentiga qaytadi.

---

## 7. Ishga tushirish (IKKI jarayon)

Web va bot — **alohida** jarayonlar, ikkalasini ham ishga tushirish kerak.

Terminal 1 — web:

```bash
alembic upgrade head
uvicorn app.main:app --reload            # http://127.0.0.1:8000
```

Terminal 2 — bot:

```bash
python -m app.bot
```

Manzillar:

- `/` → `/personality` ga redirect
- `/personality` — test boshlanishi
- `/personality/result/{token}` — natija
- `/admin/login` — admin panel
- `/health` — health check (Docker HEALTHCHECK shu manzilni soʻraydi)

### Docker orqali

```bash
cp .env.example .env      # qiymatlarni toʻldiring
docker compose up --build
```

`docker compose` uchta servisni koʻtaradi: `db` (postgres:16-alpine), `web` (migratsiya +
uvicorn) va `bot` (`python -m app.bot`). Batafsil: [DEPLOY.md](DEPLOY.md).

---

## 8. Testlar va sifat nazorati

```bash
pytest -q                    # testlar
pytest -q --cov=app          # coverage bilan
ruff check .                 # lint
ruff format --check .        # formatlash tekshiruvi (tuzatish uchun: ruff format .)
mypy app                     # type check
```

Testlar xotiradagi SQLite (`sqlite://`) da ishlaydi va tashqi baza yoki `.env` talab qilmaydi.

Xohlasangiz, oʻsha tekshiruvlarni commit oldidan avtomatlashtiring:

```bash
pip install pre-commit
pre-commit install           # .pre-commit-config.yaml: ruff, ruff-format, mypy, fayl tekshiruvlari
```

CI (`.github/workflows/ci.yml`) har `push` va `pull_request` da ishlaydi:

- `quality` job — Python 3.10 va 3.12 matritsasi: ruff check, ruff format --check,
  `mypy app` va `pytest -q --cov=app`. Hammasi qatʼiy: birortasi yiqilsa CI qizil boʻladi;
- `migrations` job — boʻsh SQLite bazada `alembic upgrade head`, soʻng `alembic downgrade base`:
  migratsiya zanjiri ikkala yoʻnalishda ham uzilmaganini tekshiradi.

---

## 9. Xavfsizlik: git tarixidagi karta raqami

**Muammo.** Boshlangʻich commit'da (`67b9db9`, `.env.example`) haqiqiy toʻlov kartasi raqami
qolgan. Ish daraxtidagi fayl allaqachon tozalangan (`PAYMENT_CARD_NUMBER=0000000000000000`),
ammo bu yetarli emas: raqam **git tarixida** saqlanib qoladi va repoga kirish huquqi bor har
kim uni `git log -p -- .env.example` bilan oʻqiy oladi.

**Birinchi navbatda:** raqamni allaqachon oshkor boʻlgan deb hisoblang. Agar mumkin boʻlsa,
kartani almashtiring/bloklang — tarixni tozalash uni oldin klon qilganlarda oʻchirmaydi.

**Tarixni tozalash.** [`git-filter-repo`](https://github.com/newren/git-filter-repo)
kerak (`pip install git-filter-repo`):

```bash
# 0) ZAXIRA — majburiy
git clone --mirror <repo-url> akbar_mbti-backup.git

# 1) toza mirror ustida ishlang
git clone --mirror <repo-url> akbar_mbti-clean.git
cd akbar_mbti-clean.git

# 2) almashtirish qoidasi
#    <KARTA-RAQAMI> o'rniga tarixdagi haqiqiy raqamni qo'ying.
#    Bu faylni repoga QO'SHMANG — ish tugagach o'chiring.
printf '<KARTA-RAQAMI>==>REDACTED-CARD-NUMBER\n' > ../replacements.txt

# 3) tarixni qayta yozish
git filter-repo --replace-text ../replacements.txt

# 4) natijani tekshiring — hech narsa topilmasligi kerak
git log -p --all | grep -c '<KARTA-RAQAMI>'

# 5) force-push
git push --force --all
git push --force --tags
```

> ⚠️ **DIQQAT.** `git filter-repo` **butun tarixni qayta yozadi**: barcha commit SHA lari
> oʻzgaradi va `--force` push talab qilinadi. Ochiq PR lar, forklar va jamoadagi lokal
> klonlar buziladi (har bir ishtirokchi qayta klon qilishi kerak).
> Shuning uchun bu buyruqni **repo egasi oʻzi**, jamoani ogohlantirgan holda bajarishi kerak.
> **Biz uni bajarmadik** — yuqoridagilar faqat koʻrsatma.

**Bundan keyin:**

- `.env` hech qachon commit qilinmaydi (`.gitignore` da bor);
- `.env.example` da faqat **soxta** qiymatlar boʻlsin
  (masalan `PAYMENT_CARD_NUMBER=0000000000000000`);
- `SECRET_KEY`, `BOT_TOKEN`, `ADMIN_PASSWORD_HASH` ham faqat `.env` da yoki deploy
  muhitining secret'larida saqlanadi.

---

## 10. Litsenziya

Loyiha egasi belgilaydi.
