"""Xarakterim: hayotiy vaziyatlardagi 24 ta savol (V3).

Har yo‘nalishga 6 savol: EI, SN, TF, JP.
Javoblar tartibi: A/B - birinchi qutb (E/S/T/J), C/D - ikkinchi qutb (I/N/F/P).
A va D - kuchli javob, B va C - yumshoq javob.
Vaziyatlar har qanday yoshdagi odamga tanish bo‘lishi kerak: to‘y, mehmon, qarz, bayram, navbat.
Har yo‘nalishning BIRINCHI savoli hal qiluvchi savol: ballar to‘liq teng chiqsa,
o‘sha savolga berilgan javob qaysi harf chiqishini belgilaydi (personality_scoring.py).
V2 savollari o‘zgarmagan, u personality_questions_uz.py da turadi.
Bu savollar ilmiy validatsiyadan o‘tgan psixologik diagnostika emas.
"""

from app.models.enums import PersonalityDimension

PERSONALITY_QUESTIONS_UZ_V3: list[tuple[str, PersonalityDimension, list[str]]] = [
    # E / I - kuchni odamlar orasida yoki yolg‘iz yig‘ish
    (
        "Kun bo‘yi ko‘p odam bilan bo‘ldingiz. Kechqurun nima istaysiz?",
        PersonalityDimension.EI,
        [
            "Yana kimdir bilan uchrashib, gaplashishni.",
            "Bir yaqinim bilan gaplashib o‘tirishni.",
            "Biroz yolg‘iz qolib, keyin gaplashishni.",
            "Hech kim bezovta qilmasligini.",
        ],
    ),
    (
        "Qarindoshingizning to‘yi. Odatda qayerda bo‘lasiz?",
        PersonalityDimension.EI,
        [
            "Davraning o‘rtasida, raqsda, tanishlar orasida.",
            "Stolda, tanishlar bilan gaplashib o‘tiraman.",
            "Bir-ikki yaqinim bilan chetroqda o‘tiraman.",
            "Imkon bo‘lsa, ertaroq uyga ketaman.",
        ],
    ),
    (
        "Sizni qattiq xursand yoki xafa qilgan yangilik eshitdingiz. Nima qilasiz?",
        PersonalityDimension.EI,
        [
            "Darrov bir necha kishiga aytaman.",
            "Bitta yaqinimga aytib, yengillashaman.",
            "Avval o‘zim o‘ylab olaman, keyin aytaman.",
            "Ichimda saqlayman, hech kimga aytmayman.",
        ],
    ),
    (
        "Navbatda uzoq kutib turibsiz. Yoningizdagi notanish odam bilan nima qilasiz?",
        PersonalityDimension.EI,
        [
            "O‘zim gap boshlayman, tanishib olaman.",
            "U gapirsa, bajonidil gaplashaman.",
            "Qisqa javob berib, telefonimga qarayman.",
            "Gaplashmaslik uchun o‘zimni band qilib ko‘rsataman.",
        ],
    ),
    (
        "Dam olish kuni hech qanday rejangiz yo‘q. Nima qilasiz?",
        PersonalityDimension.EI,
        [
            "Do‘stlarga qo‘ng‘iroq qilib, yig‘ilamiz.",
            "Bir tanishimnikiga borib kelaman.",
            "Uydaman, kechqurun kimdir bilan gaplashaman.",
            "Kun bo‘yi uyda, o‘z ishim bilan bo‘laman.",
        ],
    ),
    (
        "Ishda yoki oilada muhim gap muhokama qilinyapti. Siz qandaysiz?",
        PersonalityDimension.EI,
        [
            "Birinchi bo‘lib fikrimni aytaman.",
            "Boshqalar bilan birga gapga qo‘shilaman.",
            "Avval tinglab, keyin bir-ikki gap aytaman.",
            "So‘rashmasa, fikrimni aytmayman.",
        ],
    ),
    # S / N - aniq narsalar yoki imkoniyatlar
    (
        "Do‘stingiz o‘z ishini ochmoqchi. Birinchi nimani so‘raysiz?",
        PersonalityDimension.SN,
        [
            "Qancha pul kerak, qancha foyda qiladi?",
            "Qayerda ochadi, nimadan boshlaydi?",
            "Nega aynan shu ishni tanladi?",
            "Bu ish keyin nimaga aylanishi mumkin?",
        ],
    ),
    (
        "Taksida ketyapsiz, haydovchi gapga soldi. Ko‘proq nima haqida gaplashasiz?",
        PersonalityDimension.SN,
        [
            "Yo‘l, narx-navo, kundalik gaplar haqida.",
            "Kim qayerda ishlaydi, nima qilyapti, shu haqida.",
            "Hayot qayoqqa ketyapti, shu haqida.",
            "«Agar shunday bo‘lsa-chi?» degan qiziq mavzularda.",
        ],
    ),
    (
        "Yangi uskunani ishlatishni o‘rganyapsiz. Qaysi biri sizga qulay?",
        PersonalityDimension.SN,
        [
            "Qadamma-qadam ko‘rsatma bo‘yicha.",
            "Kimdir bir marta ko‘rsatib bersa.",
            "O‘zim bosib ko‘rib, tushunib olaman.",
            "Qanday ishlashini tushunsam, qolgani o‘zi keladi.",
        ],
    ),
    (
        "Ko‘rgan kinongizni do‘stingizga aytib beryapsiz. Nimani gapirasiz?",
        PersonalityDimension.SN,
        [
            "Voqealarni boshidan oxirigacha, tartib bilan.",
            "Eng qiziq bir-ikki voqeani.",
            "Kino umuman nima haqida ekanini.",
            "Kino menga qanday fikr berganini.",
        ],
    ),
    (
        "Uyingizni ta’mirlamoqchisiz. Avval nima qilasiz?",
        PersonalityDimension.SN,
        [
            "Narxlarni so‘rab, hisob-kitob qilaman.",
            "Tanishlar qanday qilganini ko‘rib kelaman.",
            "Qanday ko‘rinishini xayolan tasavvur qilaman.",
            "Hech kimda yo‘q, o‘zgacha narsa o‘ylab topaman.",
        ],
    ),
    (
        "Kimdir «yangi ish bor, yaxshi pul topsa bo‘ladi» dedi. Siz-chi?",
        PersonalityDimension.SN,
        [
            "Kim qilgan, qancha topgan, dalil so‘rayman.",
            "Avval tanishlardan surishtirib ko‘raman.",
            "Qiziqib, qanday imkoniyat borligini o‘ylayman.",
            "Xayolim darrov katta rejalarga ketib qoladi.",
        ],
    ),
    # T / F - hisob va sabab yoki odamlarning ko‘ngli
    (
        "Do‘stingiz qarz so‘radi, lekin oldingi qarzini hali qaytarmagan. Nima qilasiz?",
        PersonalityDimension.TF,
        [
            "Yo‘q deyman: avval eskisini qaytarsin.",
            "Qachon qaytarishini kelishib, keyin beraman.",
            "Ahvolini so‘rayman, qiynalayotgan bo‘lsa beraman.",
            "Xafa bo‘lmasin deb, indamay beraman.",
        ],
    ),
    (
        "Do‘stingiz ishdan bo‘shatilganini aytdi. Birinchi nima qilasiz?",
        PersonalityDimension.TF,
        [
            "Darrov yangi ish topish yo‘llarini aytaman.",
            "Nima bo‘lganini so‘rab, keyin maslahat beraman.",
            "Avval ko‘nglini ko‘taraman, keyin maslahat beraman.",
            "Yonida bo‘laman, maslahat bermay tinglayman.",
        ],
    ),
    (
        "Ikki ish taklifi: biri ko‘p maoshli, biri jamoasi yoqimli. Qaysi biri?",
        PersonalityDimension.TF,
        [
            "Albatta, ko‘p maoshlisini.",
            "Ko‘proq maoshga qarayman, jamoani ham o‘ylayman.",
            "Ko‘proq jamoaga qarayman, maoshni ham o‘ylayman.",
            "Albatta, jamoasi yoqimlisini.",
        ],
    ),
    (
        "Yaqin qarindoshingizning bir ishi sizga yoqmadi. Nima qilasiz?",
        PersonalityDimension.TF,
        [
            "Yuziga to‘g‘ridan-to‘g‘ri aytaman.",
            "Aytaman, lekin sababini tushuntirib.",
            "Yumshoq qilib, gap orasida aytaman.",
            "Xafa bo‘lmasin deb, indamayman.",
        ],
    ),
    (
        "Oilada bahs chiqdi, sizningcha, siz haqsiz. Nima muhimroq?",
        PersonalityDimension.TF,
        [
            "Haq ekanimni isbotlash.",
            "Kimning gapi to‘g‘ri ekanini aniqlash.",
            "Ikkala tomonga ma’qul yo‘l topish.",
            "Oramiz buzilmasligi, hatto yon bersam ham.",
        ],
    ),
    (
        "Tanishingiz sizga bir ish qilib berdi, lekin chala chiqdi. Nima deysiz?",
        PersonalityDimension.TF,
        [
            "Chala chiqqanini ochiq aytaman.",
            "Kamchilikni aytib, qanday tuzatishni aytaman.",
            "Rahmat aytib, kamchilikni yumshoq eslataman.",
            "Rahmat aytaman, kamchilikni aytmayman.",
        ],
    ),
    # J / P - oldindan reja yoki vaziyatga qarab
    (
        "Bayramga ikki hafta qoldi. Qanday tayyorlanasiz?",
        PersonalityDimension.JP,
        [
            "Sovg‘a va dasturxonni hozirdan rejalab qo‘yaman.",
            "Asosiy narsalarni bir hafta oldin olaman.",
            "Bir-ikki kun oldin hal qilaman.",
            "Bayram arafasida, vaziyatga qarab.",
        ],
    ),
    (
        "Dam olish kuniga rejangiz bor edi, u bekor bo‘ldi. Nima qilasiz?",
        PersonalityDimension.JP,
        [
            "Darrov yangi reja tuzaman.",
            "Oldindan o‘ylab qo‘ygan boshqa ishimni qilaman.",
            "Biroz kutib, keyin biror ish topaman.",
            "Rejasiz qolganimdan xursand bo‘laman.",
        ],
    ),
    (
        "Boshqa shaharga borasiz. Qanday tayyorlanasiz?",
        PersonalityDimension.JP,
        [
            "Yo‘l, joy va har kuni nima qilishni rejalayman.",
            "Yo‘l va yotadigan joyni oldindan hal qilaman.",
            "Chiptani olaman, qolgani borganda bo‘ladi.",
            "Sumkani olib, chiqib ketaveraman.",
        ],
    ),
    (
        "Bir hafta muddatli muhim ish berildi. Qanday ishlaysiz?",
        PersonalityDimension.JP,
        [
            "Birinchi kundanoq reja bilan boshlayman.",
            "Har kuni ozgina qilib boraman.",
            "Ko‘pini hafta o‘rtasida qilaman.",
            "Oxirgi kunlarda bir yo‘la bitiraman.",
        ],
    ),
    (
        "Qimmatroq narsa olmoqchisiz. Do‘konga qanday borasiz?",
        PersonalityDimension.JP,
        [
            "Nima olishimni aniq bilib boraman.",
            "Ikki-uchta variantni tanlab boraman.",
            "Taxminan bilaman, qolganini do‘konda hal qilaman.",
            "Oldindan o‘ylamayman, yoqqanini olaman.",
        ],
    ),
    (
        "Uyingizdagi yoki ish stolingizdagi narsalar odatda qanday turadi?",
        PersonalityDimension.JP,
        [
            "Har narsaning o‘z joyi bor.",
            "Ko‘pincha tartibli turadi.",
            "Ba’zan tartibli, ba’zan sochilib yotadi.",
            "Qayerga qo‘ysam, o‘sha yerda turadi.",
        ],
    ),
]
