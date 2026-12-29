"""Free-result copy built from stored dimension scores and an optional intent.

The four-letter type is not the source of these sentences. A close or tied
dimension is not described as a firm preference. No percentages, no invented
answers, and no claims about ability, career success, or other people's opinions.
"""

from __future__ import annotations

from app.personality.analytics_constants import INTENT_VALUES
from app.personality.constants import DIMENSION_LOW_CONFIDENCE_MAX_GAP
from app.personality.result_explanation import explain_dimensions
from app.personality.result_life import LIFE

_PAIRS: tuple[tuple[str, str, str], ...] = (
    ("ei", "e", "i"),
    ("sn", "s", "n"),
    ("tf", "t", "f"),
    ("jp", "j", "p"),
)

# Clear preference sentences. Keys are the winning letter.
_SUMMARY = {
    "uz": {
        "e": "Siz fikringizni odamlar bilan gaplashib, aniqlashtirib olasiz.",
        "i": "Siz muhim ishni avval o‘zingiz o‘ylab olasiz, keyin gapirasiz.",
        "s": "Siz aniq narsalarga va hozirgi holatga ko‘proq e’tibor berasiz.",
        "n": "Siz yangi imkoniyatlar va kelajak haqida ko‘proq o‘ylaysiz.",
        "t": "Qaror qilishda sababiga va foydasiga qaraysiz.",
        "f": "Qaror qilishda odamlarning ko‘ngliga qaraysiz.",
        "j": "Avval reja tuzasiz, keyin ishni boshlaysiz.",
        "p": "Ishni vaziyatga qarab qilasiz, oldindan qattiq reja tuzmaysiz.",
    },
    "ru": {
        "e": "По вашим ответам вам может быть удобнее сначала проговорить мысль с другими людьми.",
        "i": "По вашим ответам вам может быть удобнее сначала обдумать важный вопрос самостоятельно.",
        "s": "Информацию вы скорее замечаете через конкретную ситуацию и детали.",
        "n": "Информацию вы скорее смотрите через возможности и следующий шаг.",
        "t": "В решении вам ближе причина и ожидаемый результат.",
        "f": "В решении вам ближе состояние человека и отношения.",
        "j": "Вам ближе сначала навести порядок в деле, а потом начать.",
        "p": "Вам ближе выстраивать дело по ходу, смотря на ситуацию.",
    },
}

_EXAMPLE = {
    "uz": {
        "e": "Masalan, yangi fikr kelsa, uni darrov kimgadir aytasiz.",
        "i": "Masalan, javob berishdan oldin biroz o‘ylab olasiz.",
        "s": "Masalan, narsa olishda narxi va sifatiga qaraysiz.",
        "n": "Masalan, narsa olishda undan yana qanday foydalanishni o‘ylaysiz.",
        "t": "Masalan, ikki yo‘ldan qaysi biri foydaliroq ekanini solishtirasiz.",
        "f": "Masalan, qaror qilishdan oldin yaqinlaringiz nima deyishini o‘ylaysiz.",
        "j": "Masalan, ertangi ishlarni bugun yozib qo‘yasiz.",
        "p": "Masalan, reja bekor bo‘lsa, darrov boshqa ish topasiz.",
    },
    "ru": {
        "e": "Например, новую мысль может быть удобнее сразу сказать одному человеку.",
        "i": "Например, перед ответом может быть удобнее пару минут подумать одному.",
        "s": "Например, при выборе вы смотрите на цену, срок и конкретные условия.",
        "n": "Например, при выборе вы спрашиваете, где это ещё может пригодиться.",
        "t": "Например, два варианта вы сравниваете по тому, к какому результату они ведут.",
        "f": "Например, перед решением вы спрашиваете, как человек себя сейчас чувствует.",
        "j": "Например, дела на завтра вы заранее записываете коротким списком.",
        "p": "Например, если план отменился, вы выбираете то, что удобно в этот момент.",
    },
}

_STRENGTH = {
    "uz": {
        "e": (
            "Odamlar bilan tez til topishasiz",
            "Gaplashish sizga fikrni tez aniqlashga yordam beradi.",
            "Yangi odamlar orasida va birgalikdagi ishda asqotadi.",
        ),
        "i": (
            "O‘ylab gapirasiz",
            "Shoshib gapirmaysiz, shuning uchun gapingiz puxta bo‘ladi.",
            "Muhim suhbat yoki qaror oldidan asqotadi.",
        ),
        "s": (
            "Mayda narsalarni ham ko‘rasiz",
            "Boshqalar sezmagan xatoni payqaysiz.",
            "Xarid, hujjat va hisob-kitobda asqotadi.",
        ),
        "n": (
            "Yangi yo‘l topasiz",
            "Bir ishni boshqacha qilish mumkinligini ko‘rasiz.",
            "Eski usul ish bermay qolganda asqotadi.",
        ),
        "t": (
            "Sovuqqon qaror qilasiz",
            "Sabab va foydani solishtirib, keyin tanlaysiz.",
            "Pul, ish va katta xaridga oid qarorda asqotadi.",
        ),
        "f": (
            "Odamlarni tushunasiz",
            "Kimga nima og‘ir ekanini tez sezasiz.",
            "Yaqinlar bilan suhbatda va janjalni tinchitishda asqotadi.",
        ),
        "j": (
            "Ishni o‘z vaqtida qilasiz",
            "Oldindan reja tuzganingiz uchun kam narsa esdan chiqadi.",
            "Ish ko‘p bo‘lgan kunlarda asqotadi.",
        ),
        "p": (
            "Tez moslashasiz",
            "Reja o‘zgarsa, yo‘qotib qo‘ymay, boshqa yo‘l topasiz.",
            "Kutilmagan vaziyatda asqotadi.",
        ),
    },
    "ru": {
        "e": (
            "Прояснять мысль в разговоре",
            "Проговорить мысль вслух может помочь быстрее увидеть суть вопроса.",
            "Это может пригодиться, когда в группе нужно назвать первый вариант.",
        ),
        "i": (
            "Сначала обдумать, потом сказать",
            "Короткая пауза перед ответом может уберечь от слишком быстрого слова.",
            "Это может пригодиться перед важным сообщением или решением.",
        ),
        "s": (
            "Видеть текущую ситуацию",
            "Заметить конкретную деталь может помочь быстрее понять, что уже есть.",
            "Это может пригодиться, когда сравниваете цену, срок или условие.",
        ),
        "n": (
            "Видеть следующую возможность",
            "Заметить, где ещё пригодится одно дело, может помочь найти другой путь.",
            "Это может пригодиться, пока план ещё открыт.",
        ),
        "t": (
            "Сравнивать причину и результат",
            "Записать, что изменится, может помочь спокойнее сравнить два варианта.",
            "Это может пригодиться при небольшом выборе.",
        ),
        "f": (
            "Учитывать состояние человека",
            "Сначала спросить, как человек себя чувствует, может сделать разговор понятнее.",
            "Это может пригодиться в разговоре с близким человеком.",
        ),
        "j": (
            "Порядок заранее",
            "Короткий список может помочь не забыть завтрашние дела.",
            "Это может пригодиться, когда за день несколько дел.",
        ),
        "p": (
            "Подстраиваться под ситуацию",
            "Если план изменился, выбрать другое удобное дело может сберечь время.",
            "Это может пригодиться, когда что-то неожиданно отменилось.",
        ),
    },
}

_CHALLENGE = {
    "uz": {
        "e": (
            "Ba’zan o‘ylamasdan gapirib yuborishingiz mumkin.",
            "Muhim gapdan oldin bir nafas oling va o‘ylab oling.",
        ),
        "i": (
            "Fikringizni aytmasangiz, odamlar uni bilmay qoladi.",
            "O‘ylab bo‘lgach, kamida bir kishiga ayting.",
        ),
        "s": (
            "Mayda narsalarga berilib, asosiy maqsadni unutib qo‘yishingiz mumkin.",
            "O‘zingizdan so‘rang: «bu nima uchun kerak?»",
        ),
        "n": (
            "Fikr ko‘p bo‘lib, bugungi ish qolib ketishi mumkin.",
            "Bugun qiladigan bitta aniq ishni yozing.",
        ),
        "t": (
            "Darrov yechim aytsangiz, odam o‘zini tushunilmagandek his qilishi mumkin.",
            "Avval «qanday ahvoldasiz?» deb so‘rang, keyin yechim ayting.",
        ),
        "f": (
            "Birovni xafa qilmaslik uchun o‘zingizga noqulay ishga rozi bo‘lishingiz mumkin.",
            "Rozi bo‘lishdan oldin o‘ylab ko‘ring: bu menga to‘g‘ri keladimi?",
        ),
        "j": (
            "Rejaga qattiq yopishib, yaxshi imkoniyatni o‘tkazib yuborishingiz mumkin.",
            "Rejada har kuni ozgina bo‘sh vaqt qoldiring.",
        ),
        "p": (
            "Ishni oxirgi kunga qoldirib yuborishingiz mumkin.",
            "Boshlash vaqtini aniq yozib qo‘ying.",
        ),
    },
    "ru": {
        "e": (
            "Если у вас тоже так бывает, решение может прозвучать слишком быстро, пока вы говорите.",
            "Перед ответом запишите одно предложение.",
        ),
        "i": (
            "Если у вас тоже так бывает, мысль, которую вы обдумываете, другие могут не услышать.",
            "Скажите одному человеку одно предложение.",
        ),
        "s": (
            "Если у вас тоже так бывает, можно задержаться на детали и не спросить, зачем это нужно.",
            "Один раз напишите: «зачем это нужно?»",
        ),
        "n": (
            "Если у вас тоже так бывает, возможностей много, а сегодняшний конкретный шаг остаётся в стороне.",
            "Напишите один шаг, который можно сделать сегодня.",
        ),
        "t": (
            "Если у вас тоже так бывает, собеседник может почувствовать, что его не услышали, если вы сразу говорите о причине.",
            "Перед решением задайте один вопрос о его состоянии.",
        ),
        "f": (
            "Если у вас тоже так бывает, сохраняя настроение, можно упустить практическую разницу.",
            "Напишите одно практическое отличие двух вариантов.",
        ),
        "j": (
            "Если у вас тоже так бывает, план может застыть и полезное изменение пройдёт мимо.",
            "Отметьте в списке одно дело, которое можно сдвинуть.",
        ),
        "p": (
            "Если у вас тоже так бывает, варианты остаются открытыми, а время начала сдвигается.",
            "Напишите время начала для одного дела.",
        ),
    },
}

_TIP = {
    "uz": {
        "e": "Bugun bir fikringizni ishongan odamingizga ayting va uning fikrini so‘rang.",
        "i": "Muhim suhbatdan oldin aytadigan uchta gapingizni yozib oling.",
        "s": "Biror qaror oldidan o‘zingizga aniq ma’lum uchta narsani yozing.",
        "n": "Yoqqan bitta fikringizni tanlang va bugun uning birinchi qadamini qiling.",
        "t": "Ikki yo‘lni yonma-yon yozing va har birining foydasini solishtiring.",
        "f": "Bugun bitta yaqiningizdan «bugun kuning qanday o‘tdi?» deb so‘rang.",
        "j": "Ertangi uchta muhim ishni bugun yozib qo‘ying.",
        "p": "Bitta ishni tanlang va uni 15 daqiqa ichida boshlang.",
    },
    "ru": {
        "e": "Сегодня скажите одну свою мысль одному человеку, которому доверяете.",
        "i": "Перед важным разговором запишите три основных пункта.",
        "s": "Для небольшого решения запишите три конкретных факта, которые уже знаете.",
        "n": "Запишите, где ещё пригодится одно дело, и один шаг на сегодня.",
        "t": "Запишите два варианта рядом: к какому результату ведёт каждый.",
        "f": "Перед ответом одной фразой запишите, что может быть нужно собеседнику.",
        "j": "Запишите три важных дела на завтра.",
        "p": "Назначьте одному делу старт в ближайшие 15 минут, остальное оставьте открытым.",
    },
}

_TODAY = {
    "uz": {
        "e": "Bitta fikringizni bitta odamga ayting. Aytdingizmi, bugungi ish tayyor.",
        "i": "Muhim suhbat uchun uchta gap yozing. Uchtasi yozilsa, bugungi ish tayyor.",
        "s": (
            "Biror tanlov haqida o‘zingiz bilgan uchta aniq narsani yozing. Yozib bo‘lsangiz, "
            "bugungi ish tayyor."
        ),
        "n": (
            "Bitta fikringiz uchun bugungi birinchi qadamni yozing. Yozib bo‘lsangiz, bugungi ish "
            "tayyor."
        ),
        "t": "Ikki yo‘lning bittadan foydasini yozing. Yozib bo‘lsangiz, bugungi ish tayyor.",
        "f": "Bitta yaqiningizdan ahvolini so‘rang. So‘radingizmi, bugungi ish tayyor.",
        "j": "Ertangi uchta muhim ishni yozing. Uchtasi yozilsa, bugungi ish tayyor.",
        "p": (
            "Bitta ishning boshlash vaqtini yozing va o‘sha vaqtda boshlang. Boshladingizmi, bugungi "
            "ish tayyor."
        ),
    },
    "ru": {
        "e": "Скажите одну мысль одному человеку. Готово: фраза сказана.",
        "i": "Запишите три пункта для важного разговора. Готово: три пункта на бумаге.",
        "s": "Запишите три факта о небольшом выборе. Готово: три факта записаны.",
        "n": "Одним предложением запишите сегодняшний шаг одного дела. Готово: шаг записан.",
        "t": "У двух вариантов запишите по одному результату. Готово: оба результата записаны.",
        "f": "Перед ответом близкому человеку запишите один вопрос о его состоянии. Готово: вопрос записан.",
        "j": "Запишите три важных дела на завтра. Готово: список из трёх дел готов.",
        "p": "Запишите время начала одного дела и начните его. Готово: время стоит, дело начато.",
    },
}

# Bir tomon ozgina ustun: yo‘nalish aytiladi, ikkinchi tomon ham inkor qilinmaydi.
_LEAN = {
    "uz": {
        "e": "Siz odamlar bilan bo‘lishni ko‘proq yoqtirasiz, lekin ba’zan yolg‘iz qolgingiz ham keladi.",
        "i": "Siz ko‘proq avval o‘ylab, keyin gapirasiz, lekin odamlardan ham qochmaysiz.",
        "s": "Siz ko‘proq aniq narsalarga qaraysiz, lekin yangi fikrlarga ham ochiqsiz.",
        "n": "Siz ko‘proq yangi imkoniyatlarni o‘ylaysiz, lekin aniq narsalarni ham unutmaysiz.",
        "t": "Qaror qilishda ko‘proq foydasiga qaraysiz, lekin odamlarning ko‘nglini ham o‘ylaysiz.",
        "f": "Qaror qilishda ko‘proq odamlarning ko‘nglini o‘ylaysiz, lekin foydasiga ham qaraysiz.",
        "j": "Siz ko‘proq reja bilan ishlaysiz, lekin kerak bo‘lsa rejani o‘zgartirasiz.",
        "p": "Siz ko‘proq vaziyatga qarab ishlaysiz, lekin muhim ishni rejalab ham olasiz.",
    },
    "ru": {
        "e": "Вам чаще нравится быть с людьми, но иногда хочется и побыть одному.",
        "i": "Вы чаще сначала думаете, а потом говорите, но и людей не избегаете.",
        "s": "Вы чаще смотрите на конкретные вещи, но открыты и новым идеям.",
        "n": "Вы чаще думаете о новых возможностях, но не забываете и о конкретном.",
        "t": "В решениях вы чаще смотрите на пользу, но думаете и о чувствах людей.",
        "f": "В решениях вы чаще думаете о чувствах людей, но смотрите и на пользу.",
        "j": "Вы чаще работаете по плану, но при необходимости меняете его.",
        "p": "Вы чаще действуете по ситуации, но важные дела планируете.",
    },
}

# Ikki tomon teng: bu ham natija, "aniqlab bo‘lmadi" emas.
_BALANCED = {
    "uz": {
        "ei": {
            "summary": "Siz davrada ham, yolg‘iz ham o‘zingizni yaxshi his qilasiz.",
            "example": "Masalan, bugun mehmonda gaplashasiz, ertaga esa uyda tinch dam olasiz.",
            "strength": (
                "Davrada ham, yolg‘iz ham ishlay olasiz",
                "Jamoada ham, mustaqil ham ish qila olasiz.",
                "Ham uchrashuv, ham tinch ish bor joyda asqotadi.",
            ),
            "challenge": (
                "Charchaganda sizga suhbat kerakmi yoki tinchlik, darrov bilmasligingiz mumkin.",
                "O‘zingizdan so‘rang: «hozir gaplashgim keladimi yoki jim o‘tirgim?»",
            ),
            "tip": "Bugun bir yaqiningiz bilan gaplashing va o‘zingizga ham yarim soat tinch vaqt ajrating.",
        },
        "sn": {
            "summary": "Siz aniq narsalarga ham, yangi fikrlarga ham birdek e’tibor berasiz.",
            "example": "Masalan, narsa olishda narxiga ham, keyin qanday asqotishiga ham qaraysiz.",
            "strength": (
                "Ham bugunni, ham ertani o‘ylaysiz",
                "Yangi fikrni topib, uni amalda qilsa bo‘lishini ham tekshirasiz.",
                "Yangi ish boshlashda asqotadi.",
            ),
            "challenge": (
                "Ham mayda narsani, ham umumiy maqsadni o‘ylab, ko‘p vaqt sarflashingiz mumkin.",
                "Avval maqsadni bir gapda yozing, keyin mayda ishlarga o‘ting.",
            ),
            "tip": "Bitta yangi fikringizni tanlang va unga qancha pul hamda vaqt ketishini yozing.",
        },
        "tf": {
            "summary": "Qaror qilishda foydasini ham, odamlarning ko‘nglini ham birdek o‘ylaysiz.",
            "example": "Masalan, to‘g‘ri gapni aytasiz, lekin odam xafa bo‘lmaydigan qilib.",
            "strength": (
                "Adolatli qaror qilasiz",
                "Ishga ham, odamlarga ham foydali yo‘lni qidirasiz.",
                "Odamlarni kelishtirishda asqotadi.",
            ),
            "challenge": (
                "Aql bir narsani, ko‘ngil boshqa narsani desa, qaroringiz cho‘zilishi mumkin.",
                "Qaror uchun muddat qo‘ying, masalan: «ertaga kechgacha hal qilaman».",
            ),
            "tip": "Cho‘zilib yurgan bitta qaroringizni tanlang va uni qachon hal qilishingizni yozing.",
        },
        "jp": {
            "summary": "Reja ham tuzasiz, vaziyat o‘zgarsa, tez moslashasiz ham.",
            "example": "Masalan, muhim ishni yozib qo‘yasiz, qolganini yo‘l-yo‘lakay qilasiz.",
            "strength": (
                "Rejangiz bor, lekin unga qotib qolmaysiz",
                "Reja buzilsa ham, ishni davom ettirasiz.",
                "Tez o‘zgaradigan ishda asqotadi.",
            ),
            "challenge": (
                "Ba’zan rejani tashlab, ba’zan unga qattiq amal qilib, chalkashib qolishingiz mumkin.",
                "Har kuni bitta «albatta qilaman» degan ishni belgilang, qolgani erkin bo‘lsin.",
            ),
            "tip": "Ertaga albatta qiladigan bitta ishni yozing, qolganini vaziyatga qarab qiling.",
        },
    },
    "ru": {
        "ei": {
            "summary": "Вам одинаково хорошо и в компании, и наедине с собой.",
            "example": "Например, сегодня вы общаетесь в гостях, а завтра спокойно отдыхаете дома.",
            "strength": (
                "Умеете работать и с людьми, и в одиночку",
                "Вам подходит и командная, и самостоятельная работа.",
                "Пригодится там, где есть и встречи, и спокойная работа.",
            ),
            "challenge": (
                "Когда вы устали, бывает трудно сразу понять, нужен вам разговор или тишина.",
                "Спросите себя: «мне сейчас хочется поговорить или помолчать?»",
            ),
            "tip": "Сегодня поговорите с близким человеком и оставьте полчаса тишины для себя.",
        },
        "sn": {
            "summary": "Вы одинаково внимательны и к конкретным вещам, и к новым идеям.",
            "example": "Например, при покупке вы смотрите и на цену, и на то, как вещь пригодится потом.",
            "strength": (
                "Думаете и о сегодня, и о завтра",
                "Находите новую идею и проверяете, можно ли её сделать.",
                "Пригодится, когда начинаете новое дело.",
            ),
            "challenge": (
                "Можно потратить много времени, думая сразу и о мелочах, и об общей цели.",
                "Сначала запишите цель одной фразой, потом переходите к мелочам.",
            ),
            "tip": "Выберите одну свою идею и запишите, сколько денег и времени она займёт.",
        },
        "tf": {
            "summary": "В решениях вы одинаково думаете и о пользе, и о чувствах людей.",
            "example": "Например, вы говорите правду, но так, чтобы человек не обиделся.",
            "strength": (
                "Принимаете справедливые решения",
                "Ищете путь, полезный и для дела, и для людей.",
                "Пригодится, когда нужно помирить людей.",
            ),
            "challenge": (
                "Если ум говорит одно, а сердце другое, решение может затянуться.",
                "Поставьте срок, например: «решу до завтрашнего вечера».",
            ),
            "tip": "Выберите одно затянувшееся решение и запишите, когда вы его примете.",
        },
        "jp": {
            "summary": "Вы и план составляете, и быстро меняете его, если нужно.",
            "example": "Например, важное дело вы записываете, а остальное делаете по ходу.",
            "strength": (
                "План есть, но вы за него не цепляетесь",
                "Даже если план сорвался, вы продолжаете дело.",
                "Пригодится в работе, где всё быстро меняется.",
            ),
            "challenge": (
                "Можно запутаться: то бросать план, то держаться за него слишком строго.",
                "Каждый день выбирайте одно обязательное дело, остальное оставьте свободным.",
            ),
            "tip": "Запишите одно обязательное дело на завтра, остальное делайте по ситуации.",
        },
    },
}

# Javoblar aralash bo‘lganda tip nomi o‘rniga bir gaplik tasvir: eng kuchli ikki tomondan yig‘iladi.
_PORTRAIT = {
    "uz": {
        "frame": "Siz — {traits} odamsiz.",
        "join": " va ",
        "all_tie": "Siz — har xil vaziyatga moslasha oladigan odamsiz.",
        "e": "odamlarga ochiq",
        "i": "o‘ylab gapiradigan",
        "s": "aniq ishni yoqtiradigan",
        "n": "yangi fikrlarga qiziqadigan",
        "t": "foydasini o‘ylab qaror qiladigan",
        "f": "odamlarning ko‘nglini o‘ylaydigan",
        "j": "reja bilan ishlaydigan",
        "p": "tez moslashadigan",
    },
    "ru": {
        "frame": "Вы — человек, который {traits}.",
        "join": " и ",
        "all_tie": "Вы — человек, который умеет подстроиться под разные ситуации.",
        "e": "открыт людям",
        "i": "сначала думает, потом говорит",
        "s": "любит конкретные дела",
        "n": "интересуется новыми идеями",
        "t": "решает с учётом пользы",
        "f": "думает о чувствах людей",
        "j": "работает по плану",
        "p": "быстро приспосабливается",
    },
}

_INTENT_PREFIX = {
    "uz": {
        "strengths": "O‘zingizga yordam beradigan odatni ko‘rish uchun: ",
        "career": "Ish yoki o‘qishdagi bitta ishda: ",
        "self_understanding": "O‘zingizni kuzatish uchun: ",
        "curiosity": "",
        "family": "Yaqinlaringiz bilan: ",
        "money": "Pul masalasida: ",
        "stress": "Charchoqni kamaytirish uchun: ",
    },
    "ru": {
        "strengths": "Чтобы заметить полезную привычку: ",
        "career": "В одном деле на работе или учёбе: ",
        "self_understanding": "Чтобы понаблюдать за собой: ",
        "curiosity": "",
        "family": "С близкими: ",
        "money": "В вопросах денег: ",
        "stress": "Чтобы меньше уставать: ",
    },
}


def _language(language: str) -> str:
    return language if language in _SUMMARY else "uz"


def _readings(scores: dict[str, int]) -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    for pair, left, right in _PAIRS:
        left_score = int(scores[left])
        right_score = int(scores[right])
        gap = abs(left_score - right_score)
        if left_score == right_score:
            kind, winner = "tie", None
        elif gap <= DIMENSION_LOW_CONFIDENCE_MAX_GAP:
            kind = "close"
            winner = left if left_score > right_score else right
        else:
            kind = "clear"
            winner = left if left_score > right_score else right
        rows.append({"pair": pair, "kind": kind, "winner": winner, "gap": gap})
    return rows


def build_result_profile(
    *,
    e: int,
    i: int,
    s: int,
    n: int,
    t: int,
    f: int,
    j: int,
    p: int,
    language: str,
    intent: str | None = None,
) -> dict[str, object]:
    lang = _language(language)
    scores = {"e": e, "i": i, "s": s, "n": n, "t": t, "f": f, "j": j, "p": p}
    rows = _readings(scores)
    # Aniq tomonlar oldinda, keyin ozgina ustunlari, teng chiqqanlari oxirida.
    ranked = sorted(rows, key=lambda row: int(row["gap"]), reverse=True)
    ambiguous_count = sum(1 for row in rows if row["kind"] != "clear")
    chosen_intent = intent if intent in INTENT_VALUES else None
    balanced = _BALANCED[lang]

    summary: list[str] = []
    for row in ranked:
        if row["kind"] == "clear":
            summary.append(_SUMMARY[lang][str(row["winner"])])
        elif row["kind"] == "close":
            summary.append(_LEAN[lang][str(row["winner"])])
        else:
            summary.append(balanced[str(row["pair"])]["summary"])

    notes = explain_dimensions(
        e=e, i=i, s=s, n=n, t=t, f=f, j=j, p=p, language=lang
    )
    for note, row in zip(notes, rows, strict=True):
        note["tie"] = row["winner"] is None
        note["example"] = (
            _EXAMPLE[lang][str(row["winner"])] if row["winner"] else balanced[str(row["pair"])]["example"]
        )

    # Bepul sahifa: har yo‘nalishga bitta karta — odat, foydasi, zarari, nima qilish kerak.
    cards = []
    for text, row in zip(summary, ranked, strict=True):
        good, harm, action = LIFE[lang][str(row["winner"] or row["pair"])]
        cards.append({"trait": text, "good": good, "harm": harm, "action": action})

    strengths = []
    for row in ranked[:3]:
        title, meaning, helps = (
            _STRENGTH[lang][str(row["winner"])] if row["winner"] else balanced[str(row["pair"])]["strength"]
        )
        strengths.append({"title": title, "meaning": meaning, "helps": helps})

    challenges = []
    for row in ranked[:2]:
        lead, response = (
            _CHALLENGE[lang][str(row["winner"])] if row["winner"] else balanced[str(row["pair"])]["challenge"]
        )
        challenges.append({"lead": lead, "response": response})

    tips = [
        _TIP[lang][str(row["winner"])] if row["winner"] else balanced[str(row["pair"])]["tip"]
        for row in ranked[:3]
    ]

    top = ranked[0]
    today = _TODAY[lang][str(top["winner"])] if top["winner"] else tips[0]
    portrait = _PORTRAIT[lang]
    traits = [portrait[str(row["winner"])] for row in ranked if row["winner"]][:2]
    portrait_text = (
        portrait["frame"].format(traits=portrait["join"].join(traits)) if traits else portrait["all_tie"]
    )
    if chosen_intent:
        prefix = _INTENT_PREFIX[lang][chosen_intent]
        if prefix:
            today = prefix + today[0].lower() + today[1:]

    return {
        "summary": summary,
        "show_type_heading": ambiguous_count < 2,
        "notes": notes,
        "strengths": strengths,
        "strength_note": "",
        "challenges": challenges,
        "challenge_note": "",
        "tips": tips,
        "today": today,
        "portrait": portrait_text,
        "cards": cards,
    }


def build_compact_result(profile: dict[str, object], language: str) -> dict[str, object]:
    """Free result: plain-language cards (trait, benefit, harm, what to do). No charts or percents."""
    if _language(language) == "ru":
        copy = {
            "heading": "Ваш характер",
            "cards_heading": "Когда характер помогает, а когда мешает",
            "good_label": "Польза",
            "harm_label": "Вред",
            "action_label": "Что делать",
            "tip_heading": "Попробуйте сегодня",
            "premium_note": "После подтверждения оплаты откроются подробный анализ и PDF. План на 7 дней доступен, когда предпочтения достаточно выражены.",
        }
    else:
        copy = {
            "heading": "Sizning xarakteringiz",
            "cards_heading": "Xarakteringiz qachon foyda, qachon zarar beradi",
            "good_label": "Foydasi",
            "harm_label": "Zarari",
            "action_label": "Nima qilish kerak",
            "tip_heading": "Bugun sinab ko‘ring",
            "premium_note": (
                "To‘lov tasdiqlangach, to‘liq natija, 7 kunlik reja va PDF ochiladi."
                if profile["show_type_heading"]
                else "To‘lov tasdiqlangach, to‘liq natija va PDF ochiladi. "
                "Javoblaringiz aralash chiqqani uchun 7 kunlik reja o‘rniga qisqa tavsiyalar beriladi."
            ),
        }
    return {**copy, "portrait": profile["portrait"], "cards": profile["cards"], "tip": profile["tips"][0]}
