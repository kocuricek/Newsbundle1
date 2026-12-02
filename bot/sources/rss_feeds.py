"""Список RSS-лент для мониторинга.

Каждая запись: (название_издания, url_rss, категория)
Категории: federal, regional, international, industry

Версия 2.0 — исправлены битые ссылки (проверено 02.12.2026).
"""

RSS_FEEDS = [
    # =====================================================================
    # ФЕДЕРАЛЬНЫЕ ДЕЛОВЫЕ ИЗДАНИЯ
    # =====================================================================
    ("Интерфакс (главная)", "https://www.interfax.ru/rss.asp", "federal"),
    ("РИА Новости (лента)", "https://ria.ru/export/rss2/archive/index.xml", "federal"),
    ("Прайм (агентство)", "https://1prime.ru/export/rss2/index.xml", "federal"),
    ("Forbes Россия", "https://www.forbes.ru/newrss.xml", "federal"),
    ("Ведомости", "https://www.vedomosti.ru/rss/news", "federal"),
    ("РБК", "https://rssexport.rbc.ru/rbc/news/20/full.rss", "federal"),
    ("Регнум", "https://regnum.ru/rss/", "federal"),
    ("СенатИнформ", "https://senatinform.ru/rss/", "federal"),
    ("МК (Московский комсомолец)", "https://www.mk.ru/rss/news/index.xml", "federal"),
    ("Свободная пресса", "https://svpressa.ru/rss/", "federal"),
    ("Взгляд", "https://vz.ru/rss.xml", "federal"),
    ("Газета.Ru", "https://www.gazeta.ru/rss/lenta.xml", "federal"),
    ("Lenta.ru", "https://lenta.ru/rss/last24.rss", "federal"),

    # =====================================================================
    # ОТРАСЛЕВЫЕ / ГОСЗАКУПКИ
    # =====================================================================
    ("ФАС России (новости)", "https://fas.gov.ru/rss/news", "industry"),
    ("Минпромторг", "https://minpromtorg.gov.ru/rss/news/", "industry"),
    ("Минстрой", "https://minstroyrf.gov.ru/rss/news/", "industry"),
    ("Минэкономразвития", "https://economy.gov.ru/rss/news/", "industry"),
    ("Минфин России", "https://minfin.gov.ru/rss/news/", "industry"),
    ("Счётная палата", "https://ach.gov.ru/rss/news/", "industry"),
    ("Госзаказ (журнал)", "https://goszakaz.ru/rss/", "industry"),
    ("Портал поставщиков", "https://zakupki.gov.ru/epz/main/public/rss.xml", "industry"),

    # =====================================================================
    # РЕГИОНАЛЬНЫЕ — федеральные агрегаторы по округам
    # =====================================================================
    ("Интерфакс (регионы)", "https://www.interfax-russia.ru/rss.asp", "regional"),
    ("ФедералПресс", "https://fedpress.ru/rss/all.xml", "regional"),
    ("Региональные комментарии (РК)", "https://rkrp-rpk.ru/rss/", "regional"),

    # =====================================================================
    # РЕГИОНАЛЬНЫЕ — сеть «Эксперт»
    # =====================================================================
    ("Эксперт Северо-Запад", "https://expertnw.com/rss.php", "regional"),

    # =====================================================================
    # РЕГИОНАЛЬНЫЕ — деловые издания городов
    # =====================================================================
    # Москва и МО
    ("Москва 24", "https://www.m24.ru/rss.xml", "regional"),
    # СПб и ЛО
    ("Фонтанка.ру", "https://www.fontanka.ru/fontanka.rss", "regional"),
    ("Деловой Петербург", "https://www.dp.ru/rss/", "regional"),
    ("РБК Санкт-Петербург", "https://spb.rbc.ru/rss/", "regional"),
    ("Петербургский дневник", "https://spbdnevnik.ru/rss/", "regional"),
    ("Online47 (Ленобласть)", "https://online47.ru/rss/", "regional"),
    # Татарстан
    ("Бизнес Online (Казань)", "https://www.business-gazeta.ru/rss", "regional"),
    ("Реальное время (Казань)", "https://realnoevremya.ru/rss/", "regional"),
    ("Татар-информ", "https://www.tatar-inform.ru/rss/", "regional"),
    ("РБК Татарстан", "https://kazan.rbc.ru/rss/", "regional"),
    # Башкортостан
    ("РБК Уфа", "https://ufa.rbc.ru/rss/", "regional"),
    ("Башинформ", "https://www.bashinform.ru/rss/", "regional"),
    # Нижний Новгород
    ("РБК Нижний Новгород", "https://nn.rbc.ru/rss/", "regional"),
    ("NewsNN (Нижний Новгород)", "https://newsnn.ru/rss/", "regional"),
    # Самара
    ("РБК Самара", "https://samara.rbc.ru/rss/", "regional"),
    ("Волга Ньюс (Самара)", "https://volga.news/rss/", "regional"),
    # Саратов
    ("РБК Саратов", "https://saratov.rbc.ru/rss/", "regional"),
    ("СаратовБизнесКонсалтинг", "https://sarbc.ru/rss/", "regional"),
    # Пермь
    ("РБК Пермь", "https://perm.rbc.ru/rss/", "regional"),
    ("Business Class (Пермь)", "https://business-class.su/rss/", "regional"),
    ("Новый компаньон (Пермь)", "https://newsko.ru/rss/", "regional"),
    # Екатеринбург / Урал
    ("РБК Екатеринбург", "https://ekb.rbc.ru/rss/", "regional"),
    ("Деловой квартал (Екатеринбург)", "https://ekb.dk.ru/rss/", "regional"),
    ("JustMedia (Екатеринбург)", "https://justmedia.ru/rss/", "regional"),
    ("66.ru (Екатеринбург)", "https://66.ru/rss/", "regional"),
    ("УралИнформБюро", "https://uralinform.ru/rss/", "regional"),
    ("Накануне.РУ (Екатеринбург)", "https://nakanune.ru/rss/", "regional"),
    # Тюмень
    ("РБК Тюмень", "https://tyumen.rbc.ru/rss/", "regional"),
    ("Вслух.ру (Тюмень)", "https://vsluh.ru/rss/", "regional"),
    # Челябинск
    ("РБК Челябинск", "https://chelyabinsk.rbc.ru/rss/", "regional"),
    ("74.ru (Челябинск)", "https://74.ru/rss/", "regional"),
    ("Деловой квартал (Челябинск)", "https://chel.dk.ru/rss/", "regional"),
    # Краснодар / Юг
    ("РБК Краснодар", "https://kuban.rbc.ru/rss/", "regional"),
    ("Кубанские новости", "https://kubnews.ru/rss/", "regional"),
    ("Югополис (Краснодар)", "https://ugopolis.ru/rss/", "regional"),
    ("Деловая газета.Юг", "https://delovaya-gazeta-yug.ru/rss/", "regional"),
    # Ростов-на-Дону
    ("РБК Ростов", "https://rostov.rbc.ru/rss/", "regional"),
    ("Город N (Ростов-на-Дону)", "https://gorodn.ru/rss/", "regional"),
    ("DonDay (Ростов-на-Дону)", "https://donday.ru/rss/", "regional"),
    # Волгоград
    ("V1.ру (Волгоград)", "https://v1.ru/rss/", "regional"),
    ("Блокнот Волгоград", "https://bloknot-volgograd.ru/rss/", "regional"),
    ("Волгоградская правда", "https://vpravda.ru/rss/", "regional"),
    # Новосибирск / Сибирь
    ("РБК Новосибирск", "https://nsk.rbc.ru/rss/", "regional"),
    ("Деловой квартал (Новосибирск)", "https://nsk.dk.ru/rss/", "regional"),
    ("Континент Сибирь", "https://ksonline.ru/rss/", "regional"),
    ("Infopro54 (Новосибирск)", "https://infopro54.ru/rss/", "regional"),
    # Красноярск
    ("РБК Красноярск", "https://krasnoyarsk.rbc.ru/rss/", "regional"),
    ("Дела (Красноярск)", "https://dela.ru/rss/", "regional"),
    # Иркутск
    ("РБК Иркутск", "https://irkutsk.rbc.ru/rss/", "regional"),
    ("Иркутск Медиа", "https://irkutskmedia.ru/rss/", "regional"),
    ("Байкал24 (Иркутск)", "https://baikal24.ru/rss/", "regional"),
    # Кемерово / Кузбасс
    ("РБК Кемерово", "https://kemerovo.rbc.ru/rss/", "regional"),
    ("Сибдепо (Кемерово)", "https://sibdepo.ru/rss/", "regional"),
    # Омск
    ("РБК Омск", "https://omsk.rbc.ru/rss/", "regional"),
    ("Омск-Информ", "https://omskinform.ru/rss/", "regional"),
    ("БК55 (Омск)", "https://bk55.ru/rss/", "regional"),
    # Томск
    ("РБК Томск", "https://tomsk.rbc.ru/rss/", "regional"),
    ("Томский обзор", "https://obzor.tomsk.ru/rss/", "regional"),
    # Владивосток / Дальний Восток
    ("РБК Владивосток", "https://vladivostok.rbc.ru/rss/", "regional"),
    ("Primamedia (Владивосток)", "https://primamedia.ru/rss/", "regional"),
    ("Золотой Рог (Владивосток)", "https://zrpress.ru/rss/", "regional"),
    ("Новости Владивостока (VL.ru)", "https://vl.ru/rss/", "regional"),
    # Хабаровск
    ("РБК Хабаровск", "https://khabarovsk.rbc.ru/rss/", "regional"),
    ("Transsibinfo (Хабаровск)", "https://transsibinfo.ru/rss/", "regional"),
    # Якутия
    ("Якутия.Инфо", "https://yakutia.info/rss/", "regional"),
    ("News.Ykt.Ru (Якутск)", "https://news.ykt.ru/rss/", "regional"),
    # Калининград
    ("Новый Калининград", "https://newkaliningrad.ru/rss/", "regional"),
    ("Клопс (Калининград)", "https://klops.ru/rss/", "regional"),
    # Воронеж / Черноземье
    ("РИА Воронеж", "https://riavrn.ru/rss/", "regional"),
    ("Абирег (Воронеж)", "https://abireg.ru/rss/", "regional"),
    ("De Facto (Воронеж)", "https://defacto.ru/rss/", "regional"),
    # Крым
    ("МК в Крыму", "https://crimea.mk.ru/rss/", "regional"),
    ("КрымИнформ", "https://kryminform.ru/rss/", "regional"),
    ("ForPost (Севастополь)", "https://sevastopol.su/rss/", "regional"),
    # Другие регионы
    ("76.ru (Ярославль)", "https://76.ru/rss/", "regional"),
    ("Амурская правда", "https://ampravda.ru/rss/", "regional"),
    ("Порт Амур (Благовещенск)", "https://portamur.ru/rss/", "regional"),
    ("Сахалин.Инфо", "https://sakhalin.info/rss/", "regional"),
    ("АСТВ (Южно-Сахалинск)", "https://astv.ru/rss/", "regional"),
    ("Камчатка-Информ", "https://kamchatinfo.com/rss/", "regional"),
    ("Мурманский вестник", "https://mvestnik.ru/rss/", "regional"),
    ("СеверПост (Мурманск)", "https://severpost.ru/rss/", "regional"),
    ("Карелинформ", "https://karelinform.ru/rss/", "regional"),
    ("Комиинформ", "https://komiinform.ru/rss/", "regional"),
    ("Псковская лента новостей (ПЛН)", "https://pln-pskov.ru/rss/", "regional"),
    ("Новгородские ведомости", "https://novvedomosti.ru/rss/", "regional"),
    ("Тверские ведомости", "https://tvervedomosti.ru/rss/", "regional"),
    ("Ярославский регион", "https://yarreg.ru/rss/", "regional"),
    ("Владимирские ведомости", "https://vedom.ru/rss/", "regional"),
    ("Зебра ТВ (Владимир)", "https://zebra-tv.ru/rss/", "regional"),
    ("Калужские новости (kp40)", "https://kp40.ru/rss/", "regional"),
    ("Рязанские ведомости", "https://rv-ryazan.ru/rss/", "regional"),
    ("7info (Рязань)", "https://7info.ru/rss/", "regional"),
    ("LipetskMedia", "https://lipetskmedia.ru/rss/", "regional"),
    ("Gorod48 (Липецк)", "https://gorod48.ru/rss/", "regional"),
    ("Тамбовская жизнь", "https://tamlife.ru/rss/", "regional"),
    ("Курские известия", "https://kursk-izvestia.ru/rss/", "regional"),
    ("Друг для друга (Курск)", "https://dddkursk.ru/rss/", "regional"),
    ("ИвановоNews", "https://ivanovonews.ru/rss/", "regional"),
    ("SmolNarod", "https://smolnarod.ru/rss/", "regional"),
    ("Рабочий путь (Смоленск)", "https://rabochy-put.ru/rss/", "regional"),
    ("Оренбург Медиа", "https://orenburg.media/rss/", "regional"),
    ("Урал56 (Орск)", "https://ural56.ru/rss/", "regional"),
    ("Пенза-Пресс", "https://penza-press.ru/rss/", "regional"),
    ("ПензаИнформ", "https://penzainform.ru/rss/", "regional"),
    ("Ульяновская правда", "https://ulpravda.ru/rss/", "regional"),
    ("73online (Ульяновск)", "https://73online.ru/rss/", "regional"),
    ("Кировская правда", "https://kirovpravda.ru/rss/", "regional"),
    ("Свойкировский (Киров)", "https://svoykirovsky.ru/rss/", "regional"),
    ("Марийская правда", "https://mariyskaya-pravda.ru/rss/", "regional"),
    ("Известия Мордовии", "https://izvmor.ru/rss/", "regional"),
    ("Правда ПФО (Чебоксары)", "https://pravdapfo.ru/rss/", "regional"),
    ("Udm-info (Ижевск)", "https://udm-info.ru/rss/", "regional"),
    ("Ставропольская правда", "https://stavprav.ru/rss/", "regional"),
    ("Блокнот Ставрополь", "https://bloknot-stavropol.ru/rss/", "regional"),
    ("Астраханские новости", "https://astrakhan-news.ru/rss/", "regional"),
    ("КаспийИнфо (Астрахань)", "https://kaspyinfo.ru/rss/", "regional"),
    ("Курган и курганцы", "https://kikonline.ru/rss/", "regional"),
    ("Область45 (Курган)", "https://oblast45.ru/rss/", "regional"),
    ("Хакасия (газета)", "https://gazeta19.ru/rss/", "regional"),
    ("Чита.Ру", "https://chita.ru/rss/", "regional"),
    ("Алтапресс (Барнаул)", "https://altapress.ru/rss/", "regional"),
    ("Толк (Барнаул)", "https://tolknews.ru/rss/", "regional"),
    ("Буряад Үнэн (Улан-Удэ)", "https://burunen.ru/rss/", "regional"),
    ("Новая Бурятия (Улан-Удэ)", "https://newbur.ru/rss/", "regional"),
    ("Вести Томск", "https://vestitomsk.ru/rss/", "regional"),
    ("Магаданская правда", "https://magadanpravda.ru/rss/", "regional"),
    ("Весьма (Магадан)", "https://vesma.today/rss/", "regional"),
    ("Город на Бире (Биробиджан)", "https://gorodnabire.ru/rss/", "regional"),
    ("Чукотка (Анадырь)", "https://chukotka.rf/rss/", "regional"),
    ("Донецкое агентство новостей", "https://dan-news.ru/rss/", "regional"),
    ("Луганское информационное агентство", "https://lug-info.com/rss/", "regional"),
    ("Запорожское агентство новостей", "https://zapnews.ru/rss/", "regional"),
    ("Херсонское информационное агентство", "https://herson-news.ru/rss/", "regional"),

    # =====================================================================
    # МЕЖДУНАРОДНЫЕ (экономика РФ и СНГ)
    # =====================================================================
    ("Интерфакс (СНГ)", "https://www.interfax.by/rss.asp", "international"),
    ("Sputnik (экономика)", "https://sputnik.by/export/rss2/economy/index.xml", "international"),
    ("ЕЭК (Евразийская экономическая комиссия)", "https://eec.eaeunion.org/rss/news/", "international"),
    ("БЕЛТА — Экономика", "https://www.belta.by/rss/economics.xml", "international"),
    ("Informburo (Казахстан)", "https://informburo.kz/rss/", "international"),
    ("Курсив (Казахстан)", "https://kursiv.media/rss/", "international"),
    ("Газета.uz (Узбекистан)", "https://www.gazeta.uz/rss/", "international"),
    ("Spot (Узбекистан)", "https://spot.uz/rss/", "international"),
    ("АКИpress (Кыргызстан)", "https://akipress.org/rss/", "international"),
    ("АрмИнфо (Армения)", "https://arminfo.info/rss/", "international"),
    ("Sputnik Армения — Экономика", "https://ru.armeniasputnik.am/rss/economy.xml", "international"),
    ("Азия-Плюс (Таджикистан)", "https://asiaplustj.info/rss/", "international"),
    ("Point.md (Молдова)", "https://point.md/rss/", "international"),
]

# Сайты без RSS — будем парсить HTML (резерв)
HTML_SOURCES = []