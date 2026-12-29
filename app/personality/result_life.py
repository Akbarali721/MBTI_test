"""Bepul natija matni: har bir odat qachon foyda, qachon zarar beradi va nima qilish kerak.

Kalitlar: bitta harf — shu tomon ustun; juftlik (ei, sn, tf, jp) — ikki tomon teng.
Tartib: (foydasi, zarari, nima qilish kerak). Bu kundalik maslahat, tashxis emas.
"""

LIFE: dict[str, dict[str, tuple[str, str, str]]] = {
    "uz": {
        "e": (
            "Xursandchilik yoki g‘amni aytib, yengillashasiz. Odamlar ham sizga yaqinlashadi va kerak paytda yordam beradi.",
            "Jahl ustida yoki o‘ylamay aytsangiz, gapingiz boshqalarga tarqalib ketishi mumkin. Keyin aytganingizga afsuslanasiz.",
            "Shaxsiy gapni bir-ikki ishonchli odamga ayting. Aytishdan oldin o‘ylang: «buni hamma bilsa, menga zarar bo‘ladimi?»",
        ),
        "i": (
            "O‘ylab gapirganingiz uchun ortiqcha gap aytib qo‘ymaysiz. Odamlar sizga sirini ishonishi osonroq.",
            "Hammasini ichingizda saqlasangiz, g‘am yig‘ilib qoladi. Yaqinlaringiz sizga yordam kerakligini bilmaydi.",
            "Og‘ir kuningizda bitta ishonchli odamga «menga qiyin bo‘lyapti» deb ayting. Hammasini tushuntirish shart emas.",
        ),
        "s": (
            "Narxi, sifati va shartini tekshirasiz. Shuning uchun sizni aldash qiyinroq va pulingiz behuda ketmaydi.",
            "Faqat bugungi holatga qarasangiz, kelajakda foyda beradigan ishni «hozir foydasi yo‘q» deb rad etishingiz mumkin.",
            "Yangi taklifni darrov rad etmang. Avval so‘rang: «bir yildan keyin bu menga nima beradi?»",
        ),
        "n": (
            "Boshqalar ko‘rmagan imkoniyatni ko‘rasiz. Eski usul ish bermasa, yangi yo‘l topasiz.",
            "Ko‘p ishni boshlab, birortasini ham tugatmasligingiz mumkin. Pul va vaqt hisobdan chiqib ketadi.",
            "Bir vaqtda bitta yangi ishni boshlang. Boshlashdan oldin qancha pul va vaqt ketishini yozing.",
        ),
        "t": (
            "Hissiyotga berilmay tanlaysiz. Pul va ishga oid qarorda kamroq xato qilasiz.",
            "Yaqin odamingiz dardini aytsa-yu, siz darrov yechim aytsangiz, u «meni tushunmadi» deb sizdan uzoqlashishi mumkin.",
            "Avval so‘rang: «senga maslahat kerakmi yoki shunchaki tinglaymi?» Keyin gapiring.",
        ),
        "f": (
            "Odamning ahvolini sezasiz. Shuning uchun odamlar sizga ishonadi va yoningizda o‘zini yaxshi his qiladi.",
            "Birovni xafa qilmay deb, «yo‘q» deya olmasangiz, boshqalarning ishi sizga qoladi. O‘zingiz esa charchaysiz.",
            "Darrov rozi bo‘lmang. «O‘ylab ko‘rib, ertaga aytaman» deng va o‘zingizga to‘g‘ri kelsagina rozi bo‘ling.",
        ),
        "j": (
            "Ishingiz vaqtida bitadi. Odamlar sizga ishonib, muhim ishni topshiradi.",
            "Reja buzilsa, ko‘p asabiylashasiz. Boshqalardan ham shunday tartib kutsangiz, janjal chiqishi mumkin.",
            "Har kuni bir soatni bo‘sh qoldiring. Reja buzilsa, faqat bitta eng muhim ishni saqlab qoling.",
        ),
        "p": (
            "Kutilmagan vaziyatda gangib qolmaysiz. Reja buzilsa ham, tez boshqa yo‘l topasiz.",
            "Ishni keyinga sursangiz, oxirgi kuni shoshib qolasiz. Va’da kechiksa, odamlarning ishonchi kamayadi.",
            "Muhim ishga o‘zingiz muddat qo‘ying: haqiqiy muddatdan ikki kun oldin. Boshlash kunini ham yozing.",
        ),
        "ei": (
            "Ko‘pchilik orasida ham, yolg‘iz ham ishlay olasiz. Turli odamlar bilan til topishish sizga osonroq.",
            "Charchaganingizda ham odamlar davrasida qolib ketsangiz, yaqinlaringizga jahl qilib yuborishingiz mumkin.",
            "Charchaganingizni sezsangiz, yarim soat yolg‘iz qoling. G‘am bossa, aksincha, bir yaqiningizga qo‘ng‘iroq qiling.",
        ),
        "sn": (
            "Yangi fikrni ham topasiz, uni hayotda qilsa bo‘lishini ham tekshirasiz. Shuning uchun quruq orzuga berilmaysiz.",
            "Ham mayda narsani, ham kelajakni o‘ylayverib, ishni boshlamay qolishingiz mumkin.",
            "O‘ylashga muddat qo‘ying, masalan, uch kun. Keyin eng kichik birinchi qadamni qiling.",
        ),
        "tf": (
            "Foydani ham, odamlarning ko‘nglini ham o‘ylaysiz. Shuning uchun janjalda odamlarni kelishtira olasiz.",
            "Aqlingiz bir narsani, ko‘nglingiz boshqa narsani desa, qaror cho‘ziladi. Siz kutguncha imkoniyat o‘tib ketadi.",
            "Pulga oid qarorda avval hisobga qarang. Yaqin odamga oid qarorda avval uning ko‘nglini o‘ylang.",
        ),
        "jp": (
            "Rejangiz bor, lekin u buzilsa ham to‘xtab qolmaysiz. Bu ish ko‘p o‘zgaradigan joyda juda foydali.",
            "Ba’zan rejaga amal qilib, ba’zan uni tashlab yuborsangiz, odamlar sizga qachon ishonishni bilmay qoladi.",
            "Boshqalarga bergan va’dangizni albatta vaqtida bajaring. O‘zingizga tegishli ishlarda erkin bo‘ling.",
        ),
    },
    "ru": {
        "e": (
            "Поделившись радостью или бедой, вы чувствуете облегчение. Люди становятся вам ближе и помогают, когда нужно.",
            "Если сказать в гневе или не подумав, ваши слова могут разойтись дальше. Потом вы об этом жалеете.",
            "Личным делитесь с одним-двумя надёжными людьми. Сначала спросите себя: «если об этом узнают все, мне это навредит?»",
        ),
        "i": (
            "Вы думаете, прежде чем сказать, поэтому не говорите лишнего. Людям легче доверить вам секрет.",
            "Если всё держать в себе, тяжесть копится. Близкие не знают, что вам нужна помощь.",
            "В трудный день скажите одному надёжному человеку: «мне сейчас тяжело». Объяснять всё не обязательно.",
        ),
        "s": (
            "Вы проверяете цену, качество и условия. Поэтому вас труднее обмануть, и деньги не уходят впустую.",
            "Если смотреть только на сегодня, можно отказаться от дела, которое принесёт пользу позже.",
            "Не отказывайтесь от нового сразу. Сначала спросите: «что мне это даст через год?»",
        ),
        "n": (
            "Вы видите возможности, которых не замечают другие. Если старый способ не работает, находите новый.",
            "Можно начать много дел и не закончить ни одного. Деньги и время уходят незаметно.",
            "Начинайте одно новое дело за раз. Сначала запишите, сколько денег и времени оно займёт.",
        ),
        "t": (
            "Вы выбираете без лишних эмоций. В решениях о деньгах и работе ошибок меньше.",
            "Если близкий делится болью, а вы сразу даёте совет, он может решить, что его не поняли, и отдалиться.",
            "Сначала спросите: «тебе нужен совет или просто выслушать?» Потом говорите.",
        ),
        "f": (
            "Вы чувствуете состояние человека. Поэтому вам доверяют и рядом с вами хорошо.",
            "Если из страха обидеть не говорить «нет», чужие дела достанутся вам, и вы устанете.",
            "Не соглашайтесь сразу. Скажите: «подумаю и отвечу завтра» — и соглашайтесь, только если вам подходит.",
        ),
        "j": (
            "Ваши дела готовы в срок. Люди доверяют вам важное.",
            "Если план сорвался, вы сильно нервничаете. Если ждать такого же порядка от других, возможны ссоры.",
            "Оставляйте свободным один час в день. Если план сорвался, сохраните только одно самое важное дело.",
        ),
        "p": (
            "В неожиданной ситуации вы не теряетесь. Даже если план сорвался, быстро находите другой путь.",
            "Если откладывать дело, в последний день придётся спешить. Если обещание запаздывает, доверие снижается.",
            "Поставьте себе срок на два дня раньше настоящего. Запишите и день начала.",
        ),
        "ei": (
            "Вы можете работать и среди людей, и в одиночку. Вам легче найти общий язык с разными людьми.",
            "Если остаться в компании, когда вы устали, можно сорваться на близких.",
            "Заметили усталость — побудьте полчаса одни. Если грустно, наоборот, позвоните близкому человеку.",
        ),
        "sn": (
            "Вы и находите идею, и проверяете, выполнима ли она. Поэтому не увлекаетесь пустыми мечтами.",
            "Думая сразу и о мелочах, и о будущем, можно так и не начать дело.",
            "Дайте себе срок на раздумья, например три дня. Потом сделайте самый маленький первый шаг.",
        ),
        "tf": (
            "Вы думаете и о пользе, и о чувствах людей. Поэтому умеете мирить людей в споре.",
            "Если ум говорит одно, а сердце другое, решение затягивается. Пока вы ждёте, возможность уходит.",
            "В решениях о деньгах сначала смотрите на расчёт. В решениях о близких сначала думайте об их чувствах.",
        ),
        "jp": (
            "У вас есть план, но если он сорвался, вы не останавливаетесь. Это очень полезно там, где всё меняется.",
            "Если то держаться плана, то бросать его, люди не понимают, когда на вас можно положиться.",
            "Обещания другим выполняйте строго в срок. В своих личных делах будьте свободнее.",
        ),
    },
}
