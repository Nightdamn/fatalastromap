# Исследование geocult.ru для сервиса натальных карт

Дата: 2026-12-21. Источник: geocult.ru (с соблюдением robots.txt: crawl-delay 3 с, без URL с query-string; карты сайта разрешены).
Правило использования: берём только методику и смыслы. Все тезисы ниже пересказаны своими словами, это не цитаты. Тексты для продукта пишем заново.

---

## 1. Методика расчёта натальной карты

Источник: калькулятор https://geocult.ru/natalnaya-karta-onlayn-raschet (описание настроек на самой странице), плюс статьи раздела /natalnaya-karta/.

### 1.1. Система домов

- По умолчанию: **Плацидус** (сайт прямо пишет, что это дефолт и «классика большинства школ»).
- Доступно 20 систем: Плацидус, Кох, Равнодомная (Equal), Равная от ASC, Равная от MC, Равная от знака (whole sign), «1 дом = Овен», Алкабитиус, Кампанус, Картер, Крусинский, Порфирий, Региомонтан, Морин, Полич-Пейдж (Топоцентрическая), Велов, Шрипати, Горизонтальная, Меридианная, Ведическая.
- Время рождения неизвестно: карта строится без домов (и без ASC). В комментариях упоминается, что 12:00 используется как заглушка «время неизвестно».
- Часовой пояс: автоматически по базе GeoNames или вручную. Отдельная статья про летнее/декретное время: https://geocult.ru/natalnaya-karta/vremya-rozhdeniya

### 1.2. Точки карты

| Группа | Точки | Варианты |
|---|---|---|
| Планеты | Солнце, Луна, Меркурий, Венера, Марс, Юпитер, Сатурн, Уран, Нептун, Плутон | — |
| Лунные узлы | Северный (Раху) / Южный (Кету) | переключатель **средние / истинные** (какой дефолт — на странице не указано явно) |
| Лилит (Чёрная Луна) | — | переключатель **средняя / истинная**; оскулирующая (osculating) отдельно не упоминается |
| Селена (Белая Луна) | — | фиктивная точка (российская школа, Глоба/Шестопалов); метод расчёта на странице не раскрыт; отдельный калькулятор https://geocult.ru/onlayn-raschet-lilit-chernoy-lunyi |
| Хирон | есть | — |
| Арабские части | Парс Фортуны, Парс Духа | — |
| Прочее | Вертекс, Прозерпина (гипотетическая), Церера, Паллада, Юнона, Веста, Эрида, Фол, Несс, Эрос, Психея, Гигея | включаются в настройках |
| Углы | AC, MC, DC, IC | — |

Значения точек по сайту (кратко): Хирон — «двойственность/рана-исцеление»; Лилит — «тёмная» кармическая точка (негатив прошлого, искушения); Селена — «светлая» кармическая точка (заслуги, защита); Прозерпина — количественные изменения, ведущие к необратимому качественному скачку; Раху — путь развития, Кету — врождённые опоры. Источник: https://geocult.ru/natalnaya-karta/planet-v-natalnoy-karte

### 1.3. Аспекты

| Тип | Аспект | Угол | Характер (по сайту) |
|---|---|---|---|
| Мажорный (птолемеевский) | Соединение | 0° | зависит от планет: совместимые — поддержка, несовместимые — напряжение |
| Мажорный | Секстиль | 60° | гармоничный (зелёная линия) |
| Мажорный | Квадрат | 90° | напряжённый (красная линия) |
| Мажорный | Трин (тригон) | 120° | гармоничный (зелёная линия) |
| Мажорный | Оппозиция | 180° | напряжённый (красная линия) |
| Минорный | Полусекстиль | 30° | слабый; в силе — удача в мелочах, в поражении — искажения |
| Минорный | Квиконс (инконъюнкция) | 150° | повторяющиеся ситуации, знак зависит от контекста; в продуктовой логике обычно считается напряжённым/«корректирующим» |
| Минорный | Полуквадрат | 45° | (в калькуляторе есть, в статьях не описан; общепринято — напряжённый) |
| Минорный | Сесквиквадрат (полутораквадрат) | 135° | (общепринято — напряжённый) |
| Минорный | Квинтиль | 72° | (общепринято — творческий/гармоничный) |
| Минорный | Биквинтиль | 144° | (общепринято — творческий/гармоничный) |

Как geocult определяет «напряжённые»: по типу аспекта (квадрат, оппозиция — напряжённые; трин, секстиль — гармоничные), соединение — по природе планет. Минорные рисуются пунктиром, считаются слабее и влияют больше на личные черты, чем на внешние события. Источник: https://geocult.ru/natalnaya-karta/aspektyi-planet

Дополнительно на сайте:
- Таблица аспектов показывает фазу (сходящийся / расходящийся) и орбис.
- Конфигурации: Большой тригон, Тау-квадрат, Парус (Змей), Перст судьбы (йод), стеллиум.
- Сожжение: планета ближе ~4° к Солнцу — «сожжена» (действие уходит внутрь); ближе 0°30′ — «казими» (слияние с Солнцем). https://geocult.ru/natalnaya-karta/sozhzhenie-planet-i-kazimi
- Стеллиум: 3+ планет, орбис около 6°.
- «Король аспектов» (планета с наибольшим числом аспектов), «планеты без аспектов (в шахте)».

### 1.4. Орбисы

**Дефолтные числовые орбисы на geocult не опубликованы.** В калькуляторе есть только диапазоны для ручной настройки:

| Что | Диапазон в настройках |
|---|---|
| Солнце … Плутон (по точке) | 0,5°–8°, шаг 0,5° |
| Хирон, Лилит, Селена, узлы, Парс Фортуны, Вертекс, Парс Духа, астероиды | 0,5°–5° |
| AC, MC, DC, IC | 0,5°–5° |
| По типу аспекта | 0,5°–8°, шаг 0,5° |

В статьях встречаются только отдельные цифры: соединение «до 7°», пример квадрата «1–8°», стеллиум ~6°, сожжение 4°, казими 0°30′. Можно настраивать аспекты отдельно для каждой планеты; формат орбиса — десятичный или градусы/минуты.

Рекомендация для нашего сервиса (не с geocult, общепринятая практика, совместимая с их максимумами): мажорные аспекты — 8° для светил, 6–7° для личных планет, 5° для высших; минорные — 2–3°; фиктивные точки и углы — до 3–5°. Итог орбиса = min(орбис точки А, орбис точки Б, орбис аспекта) или среднее — выбрать и зафиксировать.

### 1.5. Достоинства планет

В калькуляторе отображаются: обитель («владение»), экзальтация, изгнание, падение, управители домов, управители лунных узлов.
Системы диспозиторов (на выбор): «Современная 10 планет + коуправители», «Современная 10 планет», «Традиционная 10 планет», «Традиционная 7 планет».

Таблица достоинств со страницы https://geocult.ru/natalnaya-karta/sila-planet (система — **современная, с высшими планетами**, в духе российской школы):

| Планета | Обитель | Экзальтация | Изгнание | Падение |
|---|---|---|---|---|
| Солнце | Лев | Овен | Водолей | Весы |
| Луна | Рак | Телец | Козерог | Скорпион |
| Меркурий | Близнецы, Дева | Водолей (!) | Стрелец, Рыбы | Лев (!) |
| Венера | Телец, Весы | Рыбы | Овен, Скорпион | Дева |
| Марс | Овен, Скорпион | Козерог | Весы, Телец | Рак |
| Юпитер | Стрелец, Рыбы | Рак | Близнецы, Дева | Козерог |
| Сатурн | Козерог, Водолей | Весы | Рак, Лев | Овен |
| Уран | Водолей | Скорпион | Лев | Телец |
| Нептун | Рыбы | Рак | Дева | Козерог |
| Плутон | Скорпион, Овен | Лев | Телец, Весы | Водолей |

Замечания и противоречия на самом сайте:
- Меркурий: экзальтация в Водолее и падение во Льве — это вариант российской школы; классика — экзальтация в Деве, падение в Рыбах (читатели на сайте на это указывают). Для нашего сервиса рекомендую классику (Дева/Рыбы) и явно это задокументировать.
- Луна: на странице про Луну в знаках (https://geocult.ru/natalnaya-karta/luna-v-znakah-zodiaka) падение — Козерог, изгнание — Скорпион, то есть наоборот по сравнению с таблицей выше. Классика: изгнание в Козероге, падение в Скорпионе.
- Нептун: экзальтация в Раке спорна (встречается и Водолей, и Лев); сайт признаёт разногласия.
- Плутон: вторая обитель Овен (коуправление с Марсом) — школа Глобы.
- На странице «Планеты в натальной карте» к коуправителям добавлены: Уран — Козерог, Нептун — Стрелец.
- Классические «старые» управители сохраняются как традиционные: Марс — Скорпион, Юпитер — Рыбы, Сатурн — Водолей.

Акцидентальная сила (по домам), там же: угловые I, X, VII, IV (сильнейшие) → последующие XI, II, V, VIII (нужно ~вдвое больше энергии) → падающие IX, III, VI, XII (~25% силы). Для сравнения приведён порядок У. Лилли. Балльной системы на странице нет; метод «Астродины» (сила и гармония) — отдельный калькулятор https://geocult.ru/goroskop-astrodinyi

Признаки ослабленной (поражённой) планеты, которые сайт использует в «проработке» и подборе камней: напряжённый аспект с «враждебной» планетой; знак чуждой стихии; положение в VI, VIII, XII домах; сожжение; знак изгнания/падения.

### 1.6. Что выдаёт калькулятор (структура отчёта — полезно как референс)

- Космограмма (колесо).
- Таблицы: планеты в знаках и домах; дома и их управители; аспекты с фазой и орбисом.
- Конфигурации аспектов.
- Баланс стихий и крестов, «большая тройка» (Солнце, Луна, ASC), синтетический знак, управитель ASC, «король аспектов», стеллиумы.
- Трактовка по формуле: планета = «что», знак = «как», дом = «где».
- Метод разбора: https://geocult.ru/natalnaya-karta/metod-razbora-natalnoy-kartyi

---

## 2. Смыслы: Солнце, Луна, Асцендент в знаках

Все тезисы пересказаны своими словами по страницам geocult (каждая позиция — отдельная страница, ссылки в разделе 4). Пометок «нет на geocult» нет: все 36 страниц существуют. Для Асцендента сайт использует страницы «1 дом в [знаке]».

### 2.1. Солнце в знаках

| Знак | Тезисы | Достоинство |
|---|---|---|
| Овен | Потребность действовать первым, а не раздумывать. Смелость, напор, умение начинать новое и вести за собой. Тень: нетерпение, импульсивность, желание доминировать. Рост: пауза перед рывком, эмпатия, дисциплина. | экзальтация |
| Телец | Стремление к устойчивости через тело, труд, материальный мир. Надёжность, упорство, практичность, вкус к простым радостям и красоте. Тень: страх перемен, цепляние за комфорт и вещи, застой. Рост: опора на внутреннюю ценность, а не на имущество. | — |
| Близнецы | Самовыражение через ум, слово, обмен информацией. Живость, гибкость, любопытство, умение объяснять сложное. Тень: разбросанность, поверхностность, тревожность, отрыв от чувств. Рост: углубление в одну тему, паузы и тишина, телесные практики. | — |
| Рак | Главное — безопасность, принадлежность, связь с семьёй и родом. Забота, эмпатия, интуиция, умение создать уют. Тень: перепады настроения, привязанность к прошлому, закрытость «в панцире». Рост: здоровые границы, чувствительность как сила. | — |
| Лев | Желание быть увиденным, творить и вести. Харизма, щедрость, верность, способность вдохновлять. Тень: зависимость от признания, гордыня, уязвимое самолюбие. Рост: действовать от сердца, ценить результат выше аплодисментов. | обитель |
| Дева | Стремление к порядку, точности, пользе и служению. Аналитика, практичность, организаторский и «целительский» талант. Тень: перфекционизм, самокритика, сдержанность чувств, забывание себя. Рост: принять несовершенство, беречь границы. | — |
| Весы | Поиск гармонии, справедливости и красоты через партнёрство. Дипломатия, обаяние, вкус, чувство меры. Тень: нерешительность, угодничество, избегание честного конфликта. Рост: баланс своих и чужих нужд, мягкая прямота. | падение |
| Скорпион | Жизнь через глубину, кризисы и внутреннее перерождение. Сила воли, проницательность, способность восстанавливаться. Тень: скрытность, ревность, контроль, мстительность из страха уязвимости. Рост: честность в чувствах, умение отпускать и доверять. | — |
| Стрелец | Поиск смысла, истины, свободы, расширения горизонтов. Оптимизм, широта, честность, щедрость. Тень: догматизм, бестактная прямота, бегство от рутины. Рост: проверять идеи практикой, слушать иные взгляды. | — |
| Козерог | Цель — построить долговечное, жить через ответственность. Терпение, дисциплина, стратегия, упорство. Тень: эмоциональная закрытость, перфекционизм, отождествление себя с успехом. Рост: доверие, отдых, место для чувств. | — |
| Водолей | Индивидуальность, проявленная ради общего дела и перемен. Оригинальность, объективность, терпимость, видение системы. Тень: отстранённость, холодность, упрямство, протест ради протеста. Рост: соединять ум с теплом, слушать людей. | изгнание |
| Рыбы | Тяга к единству, духовному смыслу, жизнь через чувства и интуицию. Сострадание, воображение, тонкая эмпатия. Тень: уход от реальности, размытые границы, идеализация. Рост: заземление, ясные границы, творчество вместо роли спасателя. | — |

### 2.2. Луна в знаках

Достоинства Луны (классика): обитель — Рак, экзальтация — Телец, изгнание — Козерог, падение — Скорпион (на сайте встречаются оба варианта для Козерога/Скорпиона, см. 1.5).

Примечание: страницы geocult о Луне частично уходят в здоровье («уязвимые органы»). В нашем продукте медицинских утверждений не делаем; ниже только психологические смыслы.

| Знак | Тезисы |
|---|---|
| Овен | Нужны новизна, движение, ощущение своей особенности. Эмоции вспыхивают быстро и видны сразу (радость, гнев, ревность). Разрядка через спорт и активность. Тень: вспыльчивость, нетерпеливость в чувствах. |
| Телец | Нужны стабильность, предсказуемость, дом. Реакции спокойные, но на спешку и перемены — упрямое сопротивление. Утешают уют, природа, телесный комфорт, красота вокруг. Тень: накопительство, цепляние за привычное. |
| Близнецы | Нужны общение, новости, разнообразие. Настроение переменчиво, легко заводится от внешних событий. Успокаивают разговоры, смена занятий, прогулки, поездки. Тень: нервная перегрузка, рассеянность, непостоянство в привязанностях. |
| Рак | Главное — безопасность, тепло семьи, свой дом. Очень чувствительна; обиду переживает, закрываясь. Утешают домашний уют, традиции, забота о близких. Тень: замкнутость, чрезмерная привязанность к дому и семье. |
| Лев | Нужны признание, восхищение, возможность сиять. Тёплая, щедрая на чувства, остро реагирует на похвалу и невнимание. Радуют праздники, творчество, красивая среда, искренняя любовь. Тень: зависимость от одобрения. |
| Дева | Нужны порядок, польза, ощущение движения к результату. При сбоях — раздражение, тревога, придирчивость. Успокаивают полезное дело, режим, забота о теле. Тень: навязчивые мысли о делах, критичность, отталкивающая близких. |
| Весы | Нужны мир, гармония, приятная компания. Стремится сгладить конфликт или уйти от неприятного; ранима к грубости мира. Утешают доверительный разговор, красота, искусство. Тень: тревожность, переживания из-за мелочей. |
| Скорпион | Нужны надёжность и признание своей силы. Переживания глубокие и интенсивные: ревность, недоверие, обидчивость. Разрядка через интенсивность — спорт, острые ощущения, самопознание. Тень: крайности, зависимости, затаённое беспокойство. |
| Стрелец | Нужны свобода, впечатления, дальние горизонты, иные культуры. Реакции оптимистичные, легко адаптируется, но тянет «сбежать» от рутины. Радуют путешествия, спорт, культурная жизнь. Тень: избыточность во всём, завышенные идеалы в любви. |
| Козерог | Чувства сдержанны и спрятаны; нужна уверенность в завтрашнем дне. На неожиданности реагирует настороженно, предпочитает всё просчитать. Успокаивают стабильность, режим, план. Тень: меланхолия, накопленные обиды, неумение заботиться о себе. |
| Водолей | Нужны свобода, независимость, круг единомышленников. Настроение непредсказуемо, реакции порой эксцентричны. Успокаивают воздух, движение, общение «по духу». Тень: перегруз контактами, нервное напряжение, эмоциональная дистанция. |
| Рыбы | Нужны уединение и искренняя близость. Очень ранима и переменчива; давление и жёсткие рамки вызывают желание исчезнуть. Утешают забота о других, творчество, вода, путешествия. Тень: бегство в иллюзии, самообман, страхи, нерешительность. |

### 2.3. Асцендент в знаках

На geocult есть две серии: «Асцендент в [знаке]» (`astsendent-v-ovne-voshodyashhiy-oven` и т.д., 12 шт.) и «1 дом в [знаке]» (`1-dom-v-ovne` и т.д.). Тезисы ниже собраны по страницам «1 дом в …» и сверены со страницей «Асцендент в Овне»: смыслы совпадают.

Примечание: geocult много пишет о внешности. В продукте лучше говорить о «первом впечатлении и манере», без категоричных описаний тела.

| Знак | Тезисы |
|---|---|
| Овен | Производит впечатление энергичного, уверенного, всегда в движении. Прямолинеен, напорист, любит спор и лидерство. Стремится быть первым, после падения быстро поднимается. Тень: эгоцентризм, вспыльчивость, импульсивность. |
| Телец | Кажется мягким, спокойным, внушающим доверие. Надёжен, но упрям и осторожен с новым. Идёт к цели основательно, ценит материальную стабильность и комфорт. Тень: медлительность, лень, собственничество. |
| Близнецы | Выглядит моложаво и подвижно. Контактен, остроумен, любопытен, может быть колким и любит поспорить. Растёт через знания, связи, переговоры, поездки. Тень: поверхностность, болтливость, хандра при неудаче. |
| Рак | Мягкий, на первый взгляд закрытый и застенчивый. Внутри сильные чувства и твёрдый характер. Жизнь строится вокруг семьи и рода, охотно помогает. Тень: ранимость, обидчивость, губка для чужих эмоций. |
| Лев | Заметный, с осанкой и «королевской» подачей. Стремится к центру внимания, действует властно и открыто. Вкладывается на полную, выбирает роли на виду. Тень: эгоцентризм, высокомерие. |
| Дева | Спокойный, серьёзный, с тихим обаянием. Собран, внимателен к деталям, строг к неидеальному. Предпочитает быть надёжным исполнителем и помощником, а не вождём. Тень: страх критики, робость, забывание о себе. |
| Весы | Привлекательный, изящный, сразу располагает. Вежлив и миролюбив, избегает ссор. Ведут красота, гармония, любовь, важно признание. Тень: настоящие желания скрыты за милой маской; резкие разрывы. |
| Скорпион | Магнетичный, «пронизывающий» взгляд. Внешне невозмутим, внутри очень чувствителен; с годами резче. Упорный, целеустремлённый, борется с несправедливостью. Тень: обидчивость, накопление эмоций, мстительность. |
| Стрелец | Крупный, громкий, с заразительным смехом, открытый. Прямолинеен до бестактности, вспыхивает и быстро прощает. Ставит масштабные цели, любит быть «лицом» дела. Тень: самоуверенность, фанатизм, избыточность. |
| Козерог | Сдержанный, строгий, выглядит старше своих лет. Замкнут, прячет эмоции и юмор. Движется к успеху постепенно — через дисциплину и труд. Тень: откладывание, уныние от нереализованных амбиций. |
| Водолей | Внешне скромный, но быстро располагает. Общителен, остроумен, любит необычный стиль. Главное — свобода и новизна, бегство от рутины. Тень: импульсивность, бунт против авторитетов, отстранённость. |
| Рыбы | Мягкий, «неземной» образ. Сопереживает, помогает, прощает. Путь — через служение и сострадание, а не карьерную гонку. Тень: неуверенность, ранимость, уход от проблем в иллюзии. |

---

## 3. Камни, металлы, цвета, дни недели, символы

### 3.1. Как geocult подбирает камни (методика)

Источники: https://geocult.ru/kamni-talismanyi/kamni-po-natalnoy-karte, https://geocult.ru/kamni-talismanyi/obzor-mineralov, https://geocult.ru/natalnaya-karta/prorabotka-planet-i-aspektov, https://geocult.ru/kamni-talismanyi/kamni-znakov-zodiaka

1. **Главная планета карты — управитель Асцендента.** Камень в первую очередь подбирается под неё (пример сайта: ASC в Раке → Луна).
2. **Проверка, ослаблена ли планета.** Если да — камень её «усиливает/проращивает». Критерии ослабления, которые приводит сайт:
   - дома: Солнце, Меркурий, Юпитер — в VI, VIII, XII; Венера — в VI, VIII; Сатурн — в VIII, XII; Уран — в I, V, VII, X (!); Плутон — в VI, VIII или с напряжённым аспектом Марса;
   - знаки: Солнце — Весы; Луна — Скорпион; Меркурий — Рыбы (в «проработке» ещё Телец); Венера — Дева; Марс — Рак; Юпитер — Козерог; Сатурн — Овен; Уран — Лев;
   - аспекты: Солнце и Марс с Сатурном; Венера с Солнцем (сожжение), Сатурном, Марсом; Нептун в квадрате с Сатурном или Марсом; Луна рядом с Солнцем (новолуние) или «одинокая» (без аспектов);
   - сожжение (близость к Солнцу).
3. **Логика силы:** сильная гармоничная планета — защищает; сильная, но напряжённая — может создавать проблемы (камень с осторожностью); слабая — малая роль (камень для усиления); поражённая — главный риск, учитывать в первую очередь.
4. **Оправа:** Солнце — золото; Луна — серебро или серебро с золотом. Для остальных металл не указан.
5. **Цвет камня по планете:** Солнце — тёплые тона; Луна — холодные; Меркурий — светлые, яркие; Марс — яркие, блестящие; Сатурн — тёмные; Нептун — морские оттенки.
6. **По знаку Солнца:** у каждого знака страница камней с разбивкой по **деканам**, каждый декан — со своей планетой-управителем (пример Овна: 1-й декан Марс, 2-й Солнце, 3-й Венера — халдейская схема «по триплицитету»). Плюс камни, которые знаку противопоказаны (камни противоположной стихии, чёрные камни), и рекомендации по полу и цели (любовь, карьера, защита). Альтернатива, которую сайт упоминает: брать камень самой слабой планеты карты.
7. **По дню недели:** камень планеты-управителя дня — для удачи и защиты.
8. **Смягчение аспектов:** отдельных «камней для аспектов» нет. Подход — «проработка»: при оппозиции развивать обе планеты; при квадрате — действовать по собственным (не навязанным) желаниям вопреки препятствиям, ставить цели в сферах обеих планет; при соединении — включать лучшие качества обеих. Камень берут для ослабленной/поражённой планеты аспекта.
9. Общие правила сайта: камень должен нравиться; без трещин и включений; не покупать в ломбардах; не носить много разных камней одновременно; лучше подарок или наследство.

### 3.2. Камни по планетам (сводно по двум страницам geocult)

| Планета | Камни |
|---|---|
| Солнце | рубин, топаз (золотой), хризолит, авантюрин, гелиодор / жёлтый берилл, алмаз (в т.ч. жёлтый), сердолик, красный циркон, янтарь, цитрин |
| Луна | жемчуг белый, лунный камень (адуляр), аквамарин, опал белый и голубоватый, беломорит, изумруд, голубой берилл, горный хрусталь, жадеит, кахолонг, селенит |
| Меркурий | изумруд, топаз, гелиотроп, яшма, аметист, сиреневый сапфир, апатит, цитрин, серпентин (змеевик), малахит, халцедон, хризолит |
| Венера | алмаз, лазурит, сапфир (синий), малахит, гранат, амазонит, жадеит, шпинель, жемчуг, кахолонг, циркон |
| Марс | рубин красный, гранат, алмаз, яшма, гематит, коралл (красный), сердолик |
| Юпитер | жёлтый сапфир, аметист, азурит, аквамарин, гранат, лазурит, голубой топаз, гелиотроп, бирюза |
| Сатурн | синий сапфир, обсидиан, оникс, агат, гагат, тёмный топаз, аметист, нефрит, шпинель, чёрный кварц (морион), лазурит |
| Уран | лазурит (главный), агат, обсидиан, хризопраз, янтарь, яшма, аметист |
| Нептун | топаз, аметист, адуляр, бирюза, серпентин, коралл, горный хрусталь, авантюрин |
| Плутон | турмалин, тёмный алмаз, раухтопаз |

«Главный» камень проработки (короткий список): Солнце — рубин/янтарь/цитрин; Луна — жемчуг; Меркурий — изумруд/хризолит; Венера — алмаз/циркон; Марс — красный коралл/сердолик; Юпитер — жёлтый сапфир; Сатурн — синий сапфир/лазурит. Это совпадает с ведической (джйотиш) навратной схемой — сайт явно на неё опирается.

### 3.3. Камни по дням недели (geocult)

| День | Планета | Камни |
|---|---|---|
| Понедельник | Луна | адуляр, белый жемчуг, селенит, горный хрусталь |
| Вторник | Марс | гиацинт, гранат, красный циркон, рубин, сардоникс, кровавая яшма |
| Среда | Меркурий | агат, амазонит, хризолит, циркон |
| Четверг | Юпитер | аквамарин, бирюза (голубая и зелёная), изумруд, лазурит, сапфир |
| Пятница | Венера | голубой берилл, малахит, нефрит, уваровит, чароит, шпинель |
| Суббота | Сатурн | агат, гагат, гематит, малахит, оникс, топаз, яшма |
| Воскресенье | Солнце | жёлтый алмаз, гранат, золотой топаз, рубин, хризолит, янтарь |

Планетарные часы: первый час дня принадлежит управителю дня, далее халдейский порядок (Сатурн → Юпитер → Марс → Солнце → Венера → Меркурий → Луна); сайт отмечает, что талисманы традиционно делают в день и час планеты. https://geocult.ru/kalkulyator-planetarnyih-chasov

### 3.4. Металлы, цвета, дни, символы по планетам

На geocult **нет единой таблицы** «планета — металл — цвет — символ — печать». Найдено только:
- Юпитер: металл — золото (так на сайте; в классике — олово), день — четверг, цвет — жёлтый, направление — северо-восток (ведическая схема, где Юпитер = золото/жёлтый).
- Солнце — золото, Луна — серебро (оправа камней).
- Солнце: проработка через жёлтую одежду/талисман и солнечный свет; Марс — через красный цвет в одежде/интерьере; Сатурн — синий и тёмно-изумрудный (чёрный, коричневый, серый допустимы, если Сатурн не поражён).
- Печати/пентакли/сигилы планет на geocult **не найдены**.

Поэтому ниже — **общепринятая** западная (герметическая) таблица, помечена как «не с geocult»; в колонке «geocult» — что совпадает или расходится.

| Планета | Металл (классика) | День | Цвета (общепринято) | Символ (глиф) | Магический квадрат / печать (классика, Агриппа) | geocult |
|---|---|---|---|---|---|---|
| Солнце | золото | воскресенье | золотой, жёлтый, оранжевый | ☉ круг с точкой | квадрат 6×6, сумма строки 111 | золото, тёплые тона, жёлтый — совпадает |
| Луна | серебро | понедельник | белый, серебристый, светло-голубой | ☽ полумесяц | квадрат 9×9, 369 | серебро, холодные тона — совпадает |
| Меркурий | ртуть | среда | жёлтый, светло-зелёный, пёстрые/переливчатые | ☿ | квадрат 8×8, 260 | светлые, яркие камни |
| Венера | медь | пятница | зелёный, розовый, голубой | ♀ | квадрат 7×7, 175 | нет данных |
| Марс | железо | вторник | красный, алый | ♂ | квадрат 5×5, 65 | красный — совпадает |
| Юпитер | олово | четверг | синий, фиолетовый, пурпурный | ♃ | квадрат 4×4, 34 | **золото и жёлтый** (ведическая традиция) — расходится |
| Сатурн | свинец | суббота | чёрный, тёмно-синий, коричневый, серый | ♄ | квадрат 3×3, 15 | тёмные, синий, тёмно-изумрудный |
| Уран | уран / платина / алюминий (современные, нет единства) | (нет; иногда среда) | электрик, бирюзовый, неон | ♅ или ⛢ | — | нет данных |
| Нептун | нептуний / платина (нет единства) | (нет; иногда понедельник/пятница) | морской, сине-зелёный, лиловый | ♆ | — | морские оттенки — совпадает |
| Плутон | плутоний / железо (нет единства) | (нет; иногда вторник) | тёмно-красный, бордовый, чёрный | ♇ или ⯓ | — | нет данных |

Для продукта: для высших планет дни/металлы — условные, лучше не давать или помечать как «современные соответствия».

### 3.5. Камни по знакам

Страница-хаб (https://geocult.ru/kamni-talismanyi/kamni-znakov-zodiaka) сама списков не содержит — только ссылки на 12 страниц знаков. Структура каждой страницы (проверено на Овне): камни по деканам с планетой-управителем декана; противопоказанные камни (противоположная стихия, чёрные); цвета для усиления/смягчения черт знака; рекомендации по полу и цели.

Пример Овна (декан — управитель — камни):
| Декан | Управитель | Камни |
|---|---|---|
| 21.03–31.03 | Марс | агат и яшма тёплых тонов, горный хрусталь, сердолик, амазонит, гематит, тигровый глаз |
| 01.04–11.04 | Солнце | гелиотроп (кровавик), янтарь, золотистый/розовый жемчуг, сардоникс |
| 12.04–20.04 | Венера | алмаз, рубин, циркон, сапфир |
Нельзя (Овну): холодные «водные» камни (белый жемчуг, голубой агат, лунный камень, аквамарин и др.), чёрные камни.

Страницы остальных знаков (для сбора тем же методом): kamni-teltsa, kamni-bliznetsov, kamni-raka, kamni-lva, kamni-devyi, kamni-vesov, kamni-skorpiona, kamni-streltsa, kamni-kozeroga, kamni-vodoleya, kamni-ryib (все под https://geocult.ru/kamni-talismanyi/).

Схема управителей деканов, которую стоит использовать (по триплицитету, современная, как у Овна на geocult): 1-й декан — управитель знака, 2-й — управитель следующего знака той же стихии, 3-й — управитель третьего знака стихии.

---

## 4. Карта URL трактовок geocult

Все URL — без query-string. Базовый префикс: https://geocult.ru/natalnaya-karta/

Полный список всех 1582 URL раздела /natalnaya-karta/ (из sitemap-pt-post-*.xml): C:/Users/user/AppData/Local/Temp/claude/s/531486260435/scratchpad/geocult_natal_urls.txt

### 4.1. Хабы и методика
- https://geocult.ru/natalnaya-karta/planet-v-natalnoy-karte
- https://geocult.ru/natalnaya-karta/aspektyi-planet
- https://geocult.ru/natalnaya-karta/doma-v-natalnoy-karte
- https://geocult.ru/natalnaya-karta/astsendent
- https://geocult.ru/natalnaya-karta/upravitel-astsendenta
- https://geocult.ru/natalnaya-karta/seredina-neba-ms
- https://geocult.ru/natalnaya-karta/upraviteli-domov-v-natalnoy-karte
- https://geocult.ru/natalnaya-karta/metod-razbora-natalnoy-kartyi
- https://geocult.ru/natalnaya-karta/sila-planet
- https://geocult.ru/natalnaya-karta/prorabotka-planet-i-aspektov
- https://geocult.ru/natalnaya-karta/stelliumyi-v-natalnoy-karte
- https://geocult.ru/natalnaya-karta/planetyi-bez-aspektov-ili-planetyi-v-shahte
- https://geocult.ru/natalnaya-karta/sozhzhenie-planet-i-kazimi
- https://geocult.ru/natalnaya-karta/planetyi-v-retrograde
- https://geocult.ru/natalnaya-karta/lunnyie-uzlyi
- https://geocult.ru/natalnaya-karta/pars-fortunyi
- https://geocult.ru/natalnaya-karta/verteks-v-natalnoy-karte
- https://geocult.ru/natalnaya-karta/nepodvizhnyie-zvezdyi
- https://geocult.ru/natalnaya-karta/bolshoy-trigon
- https://geocult.ru/natalnaya-karta/tau-kvadrat
- https://geocult.ru/natalnaya-karta/parus-zmey
- https://geocult.ru/natalnaya-karta/perst-sudbyi
- https://geocult.ru/natalnaya-karta/bolshoy-kvadrat-i-bolshoy-krest
- https://geocult.ru/natalnaya-karta/bisekstil
- https://geocult.ru/natalnaya-karta/v-kakoy-sisteme-domov-stroit-natalnuyu-kartu-tem-kto-rodilsya-za-polyarnyim-krugom
- https://geocult.ru/natalnaya-karta/vremya-rozhdeniya (ссылка со страниц сайта)

### 4.2. Планеты в знаках

Шаблон: `<планета>-v-<знак>`. Знаки в URL: ovne, teltse, bliznetsah, rake, znake-lva / vo-lve, deve, vesah, skorpione, streltse, znake-kozeroga / kozeroge, vodolee, ryibah (написание местами отличается, точные URL ниже).
Высших планет (Уран, Нептун, Плутон) в знаках и Хирона в знаках на сайте нет (кроме хабов). Есть: Солнце, Луна, Меркурий, Венера, Марс, Юпитер, Сатурн, Лунные узлы, Лилит, Селена, Асцендент, MC, Вертекс (хаб verteks-v-znakah-zodiaka).

**solntse** (12)
- https://geocult.ru/natalnaya-karta/solntse-v-bliznetsah
- https://geocult.ru/natalnaya-karta/solntse-v-deve
- https://geocult.ru/natalnaya-karta/solntse-v-ovne
- https://geocult.ru/natalnaya-karta/solntse-v-rake
- https://geocult.ru/natalnaya-karta/solntse-v-ryibah
- https://geocult.ru/natalnaya-karta/solntse-v-skorpione
- https://geocult.ru/natalnaya-karta/solntse-v-streltse
- https://geocult.ru/natalnaya-karta/solntse-v-teltse
- https://geocult.ru/natalnaya-karta/solntse-v-vesah
- https://geocult.ru/natalnaya-karta/solntse-v-vodolee
- https://geocult.ru/natalnaya-karta/solntse-v-znake-kozeroga
- https://geocult.ru/natalnaya-karta/solntse-v-znake-lva

**luna** (12)
- https://geocult.ru/natalnaya-karta/luna-v-bliznetsah
- https://geocult.ru/natalnaya-karta/luna-v-deve
- https://geocult.ru/natalnaya-karta/luna-v-ovne
- https://geocult.ru/natalnaya-karta/luna-v-rake
- https://geocult.ru/natalnaya-karta/luna-v-ryibah
- https://geocult.ru/natalnaya-karta/luna-v-skorpione
- https://geocult.ru/natalnaya-karta/luna-v-streltse
- https://geocult.ru/natalnaya-karta/luna-v-teltse
- https://geocult.ru/natalnaya-karta/luna-v-vesah
- https://geocult.ru/natalnaya-karta/luna-v-vodolee
- https://geocult.ru/natalnaya-karta/luna-v-znake-kozeroga
- https://geocult.ru/natalnaya-karta/luna-v-znake-lva

**merkuriy** (12)
- https://geocult.ru/natalnaya-karta/merkuriy-v-bliznetsah
- https://geocult.ru/natalnaya-karta/merkuriy-v-deve
- https://geocult.ru/natalnaya-karta/merkuriy-v-ovne
- https://geocult.ru/natalnaya-karta/merkuriy-v-rake
- https://geocult.ru/natalnaya-karta/merkuriy-v-ryibah
- https://geocult.ru/natalnaya-karta/merkuriy-v-skorpione
- https://geocult.ru/natalnaya-karta/merkuriy-v-streltse
- https://geocult.ru/natalnaya-karta/merkuriy-v-teltse
- https://geocult.ru/natalnaya-karta/merkuriy-v-vesah
- https://geocult.ru/natalnaya-karta/merkuriy-v-vodolee
- https://geocult.ru/natalnaya-karta/merkuriy-v-znake-kozeroga
- https://geocult.ru/natalnaya-karta/merkuriy-v-znake-lva

**venera** (12)
- https://geocult.ru/natalnaya-karta/venera-v-bliznetsah
- https://geocult.ru/natalnaya-karta/venera-v-deve
- https://geocult.ru/natalnaya-karta/venera-v-ovne
- https://geocult.ru/natalnaya-karta/venera-v-rake
- https://geocult.ru/natalnaya-karta/venera-v-ryibah
- https://geocult.ru/natalnaya-karta/venera-v-skorpione
- https://geocult.ru/natalnaya-karta/venera-v-streltse
- https://geocult.ru/natalnaya-karta/venera-v-teltse
- https://geocult.ru/natalnaya-karta/venera-v-vesah
- https://geocult.ru/natalnaya-karta/venera-v-vodolee
- https://geocult.ru/natalnaya-karta/venera-v-znake-kozeroga
- https://geocult.ru/natalnaya-karta/venera-v-znake-lva

**mars** (12)
- https://geocult.ru/natalnaya-karta/mars-v-bliznetsah
- https://geocult.ru/natalnaya-karta/mars-v-deve
- https://geocult.ru/natalnaya-karta/mars-v-ovne
- https://geocult.ru/natalnaya-karta/mars-v-rake
- https://geocult.ru/natalnaya-karta/mars-v-ryibah
- https://geocult.ru/natalnaya-karta/mars-v-skorpione
- https://geocult.ru/natalnaya-karta/mars-v-streltse
- https://geocult.ru/natalnaya-karta/mars-v-teltse
- https://geocult.ru/natalnaya-karta/mars-v-vesah
- https://geocult.ru/natalnaya-karta/mars-v-vodolee
- https://geocult.ru/natalnaya-karta/mars-v-znake-kozeroga
- https://geocult.ru/natalnaya-karta/mars-v-znake-lva

**yupiter** (12)
- https://geocult.ru/natalnaya-karta/yupiter-v-bliznetsah
- https://geocult.ru/natalnaya-karta/yupiter-v-deve
- https://geocult.ru/natalnaya-karta/yupiter-v-ovne
- https://geocult.ru/natalnaya-karta/yupiter-v-rake
- https://geocult.ru/natalnaya-karta/yupiter-v-ryibah
- https://geocult.ru/natalnaya-karta/yupiter-v-skorpione
- https://geocult.ru/natalnaya-karta/yupiter-v-streltse
- https://geocult.ru/natalnaya-karta/yupiter-v-teltse
- https://geocult.ru/natalnaya-karta/yupiter-v-vesah
- https://geocult.ru/natalnaya-karta/yupiter-v-vodolee
- https://geocult.ru/natalnaya-karta/yupiter-v-znake-kozeroga
- https://geocult.ru/natalnaya-karta/yupiter-v-znake-lva

**saturn** (12)
- https://geocult.ru/natalnaya-karta/saturn-v-bliznetsah
- https://geocult.ru/natalnaya-karta/saturn-v-deve
- https://geocult.ru/natalnaya-karta/saturn-v-ovne
- https://geocult.ru/natalnaya-karta/saturn-v-rake
- https://geocult.ru/natalnaya-karta/saturn-v-ryibah
- https://geocult.ru/natalnaya-karta/saturn-v-skorpione
- https://geocult.ru/natalnaya-karta/saturn-v-streltse
- https://geocult.ru/natalnaya-karta/saturn-v-teltse
- https://geocult.ru/natalnaya-karta/saturn-v-vesah
- https://geocult.ru/natalnaya-karta/saturn-v-vodolee
- https://geocult.ru/natalnaya-karta/saturn-v-znake-kozeroga
- https://geocult.ru/natalnaya-karta/saturn-v-znake-lva

**voshodyashhiy-uzel** (12)
- https://geocult.ru/natalnaya-karta/voshodyashhiy-uzel-v-bliznetsah-nishodyashhiy-uzel-v-streltse
- https://geocult.ru/natalnaya-karta/voshodyashhiy-uzel-v-deve-nishodyashhiy-v-ryibah
- https://geocult.ru/natalnaya-karta/voshodyashhiy-uzel-v-kozeroge-nishodyashhiy-v-rake
- https://geocult.ru/natalnaya-karta/voshodyashhiy-uzel-v-ovne-nishodyashhiy-uzel-v-vesah
- https://geocult.ru/natalnaya-karta/voshodyashhiy-uzel-v-rake-nishodyashhiy-uzel-v-kozeroge
- https://geocult.ru/natalnaya-karta/voshodyashhiy-uzel-v-ryibah-nishodyashhiy-uzel-v-deve
- https://geocult.ru/natalnaya-karta/voshodyashhiy-uzel-v-skorpione-nishodyashhiy-v-teltse
- https://geocult.ru/natalnaya-karta/voshodyashhiy-uzel-v-streltse-nishodyashhiy-v-bliznetsah
- https://geocult.ru/natalnaya-karta/voshodyashhiy-uzel-v-teltse-nishodyashhiy-uzel-v-skorpione
- https://geocult.ru/natalnaya-karta/voshodyashhiy-uzel-v-vesah-nishodyashhiy-v-ovne
- https://geocult.ru/natalnaya-karta/voshodyashhiy-uzel-v-vodolee-nishodyashhiy-uzel-vo-lve
- https://geocult.ru/natalnaya-karta/voshodyashhiy-uzel-vo-lve-nishodyashhiy-uzel-v-vodolee

**lilit** (11)
- https://geocult.ru/natalnaya-karta/lilit-chernaya-luna-v-bliznetsah
- https://geocult.ru/natalnaya-karta/lilit-chernaya-luna-v-deve
- https://geocult.ru/natalnaya-karta/lilit-chernaya-luna-v-kozeroge
- https://geocult.ru/natalnaya-karta/lilit-chernaya-luna-v-rake
- https://geocult.ru/natalnaya-karta/lilit-chernaya-luna-v-ryibah
- https://geocult.ru/natalnaya-karta/lilit-chernaya-luna-v-skorpione
- https://geocult.ru/natalnaya-karta/lilit-chernaya-luna-v-streltse
- https://geocult.ru/natalnaya-karta/lilit-chernaya-luna-v-vesah
- https://geocult.ru/natalnaya-karta/lilit-chernaya-luna-v-vodolee
- https://geocult.ru/natalnaya-karta/lilit-chernaya-luna-vo-lve
- https://geocult.ru/natalnaya-karta/lilit-v-teltse

**selena-belaya-luna** (12)
- https://geocult.ru/natalnaya-karta/selena-belaya-luna-v-bliznetsah
- https://geocult.ru/natalnaya-karta/selena-belaya-luna-v-deve
- https://geocult.ru/natalnaya-karta/selena-belaya-luna-v-kozeroge
- https://geocult.ru/natalnaya-karta/selena-belaya-luna-v-ovne
- https://geocult.ru/natalnaya-karta/selena-belaya-luna-v-rake
- https://geocult.ru/natalnaya-karta/selena-belaya-luna-v-ryibah
- https://geocult.ru/natalnaya-karta/selena-belaya-luna-v-skorpione
- https://geocult.ru/natalnaya-karta/selena-belaya-luna-v-streltse
- https://geocult.ru/natalnaya-karta/selena-belaya-luna-v-teltse
- https://geocult.ru/natalnaya-karta/selena-belaya-luna-v-vesah
- https://geocult.ru/natalnaya-karta/selena-belaya-luna-v-vodolee
- https://geocult.ru/natalnaya-karta/selena-belaya-luna-vo-lve

**chernaya-luna** (1)
- https://geocult.ru/natalnaya-karta/chernaya-luna-lilit-v-ovne

**astsendent** (12)
- https://geocult.ru/natalnaya-karta/astsendent-v-bliznetsah-voshodyashhie-bliznetsyi
- https://geocult.ru/natalnaya-karta/astsendent-v-deve-voshodyashhaya-deva
- https://geocult.ru/natalnaya-karta/astsendent-v-kozeroge-voshodyashhiy-kozerog
- https://geocult.ru/natalnaya-karta/astsendent-v-ovne-voshodyashhiy-oven
- https://geocult.ru/natalnaya-karta/astsendent-v-rake-voshodyashhiy-rak
- https://geocult.ru/natalnaya-karta/astsendent-v-ryibah-voshodyashhie-ryibyi
- https://geocult.ru/natalnaya-karta/astsendent-v-skorpione-voshodyashhiy-skorpion
- https://geocult.ru/natalnaya-karta/astsendent-v-streltse-voshodyashhiy-strelets
- https://geocult.ru/natalnaya-karta/astsendent-v-teltse-voshodyashhiy-telets
- https://geocult.ru/natalnaya-karta/astsendent-v-vesah-voshodyashhie-vesyi
- https://geocult.ru/natalnaya-karta/astsendent-v-vodolee-voshodyashhiy-vodoley
- https://geocult.ru/natalnaya-karta/astsendent-vo-lve-voshodyashhiy-lev

**mc** (12)
- https://geocult.ru/natalnaya-karta/mc-v-bliznetsah
- https://geocult.ru/natalnaya-karta/mc-v-deve
- https://geocult.ru/natalnaya-karta/mc-v-kozeroge
- https://geocult.ru/natalnaya-karta/mc-v-lve
- https://geocult.ru/natalnaya-karta/mc-v-ovne
- https://geocult.ru/natalnaya-karta/mc-v-rake
- https://geocult.ru/natalnaya-karta/mc-v-ryibah
- https://geocult.ru/natalnaya-karta/mc-v-skorpione
- https://geocult.ru/natalnaya-karta/mc-v-streltse
- https://geocult.ru/natalnaya-karta/mc-v-teltse
- https://geocult.ru/natalnaya-karta/mc-v-vesah
- https://geocult.ru/natalnaya-karta/mc-v-vodolee

Хабы: https://geocult.ru/natalnaya-karta/solntse-v-znakah-zodiaka, https://geocult.ru/natalnaya-karta/luna-v-znakah-zodiaka, https://geocult.ru/natalnaya-karta/verteks-v-znakah-zodiaka

### 4.3. Планеты в домах

Шаблон: `<планета>-v-<N>-dome` (для 2-го дома — `vo-2-dome`). Есть для Луны, Меркурия, Венеры, Марса, Юпитера, Сатурна, Урана, Нептуна, Плутона, Хирона, Лилит, Селены, узлов (парой Раху/Кету); у Солнца — словесный шаблон `solntse-v-pervom-dome`, ... Также отдельные серии для карты релокации (`...-v-N-dome-kartyi-relokatsii-pereezda`), «N дом в знаке» (`N-dom-v-<знак>` — куспиды всех 12 домов) и «управитель N дома в M доме» (`upravitel-N-doma-v-M-dome`).

**solntse** (12)
- https://geocult.ru/natalnaya-karta/solntse-v-chetvertom-dome
- https://geocult.ru/natalnaya-karta/solntse-v-desyatom-dome
- https://geocult.ru/natalnaya-karta/solntse-v-devyatom-dome
- https://geocult.ru/natalnaya-karta/solntse-v-dvenadtsatom-dome
- https://geocult.ru/natalnaya-karta/solntse-v-odinnadtsatom-dome
- https://geocult.ru/natalnaya-karta/solntse-v-pervom-dome
- https://geocult.ru/natalnaya-karta/solntse-v-pyatom-dome
- https://geocult.ru/natalnaya-karta/solntse-v-sedmom-dome
- https://geocult.ru/natalnaya-karta/solntse-v-shestom-dome
- https://geocult.ru/natalnaya-karta/solntse-v-tretem-dome
- https://geocult.ru/natalnaya-karta/solntse-v-vosmom-dome
- https://geocult.ru/natalnaya-karta/solntse-vo-vtorom-dome

**luna** (12)
- https://geocult.ru/natalnaya-karta/luna-v-1-dome
- https://geocult.ru/natalnaya-karta/luna-v-10-dome
- https://geocult.ru/natalnaya-karta/luna-v-11-dome
- https://geocult.ru/natalnaya-karta/luna-v-12-dome
- https://geocult.ru/natalnaya-karta/luna-v-2-dome
- https://geocult.ru/natalnaya-karta/luna-v-3-dome
- https://geocult.ru/natalnaya-karta/luna-v-4-dome
- https://geocult.ru/natalnaya-karta/luna-v-5-dome
- https://geocult.ru/natalnaya-karta/luna-v-6-dome
- https://geocult.ru/natalnaya-karta/luna-v-7-dome
- https://geocult.ru/natalnaya-karta/luna-v-8-dome
- https://geocult.ru/natalnaya-karta/luna-v-9-dome

**merkuriy** (12)
- https://geocult.ru/natalnaya-karta/merkuriy-v-1-dome
- https://geocult.ru/natalnaya-karta/merkuriy-v-10-dome
- https://geocult.ru/natalnaya-karta/merkuriy-v-11-dome
- https://geocult.ru/natalnaya-karta/merkuriy-v-12-dome
- https://geocult.ru/natalnaya-karta/merkuriy-v-2-dome
- https://geocult.ru/natalnaya-karta/merkuriy-v-3-dome
- https://geocult.ru/natalnaya-karta/merkuriy-v-4-dome
- https://geocult.ru/natalnaya-karta/merkuriy-v-5-dome
- https://geocult.ru/natalnaya-karta/merkuriy-v-6-dome
- https://geocult.ru/natalnaya-karta/merkuriy-v-7-dome
- https://geocult.ru/natalnaya-karta/merkuriy-v-8-dome
- https://geocult.ru/natalnaya-karta/merkuriy-v-9-dome

**venera** (12)
- https://geocult.ru/natalnaya-karta/venera-v-1-dome
- https://geocult.ru/natalnaya-karta/venera-v-10-dome
- https://geocult.ru/natalnaya-karta/venera-v-11-dome
- https://geocult.ru/natalnaya-karta/venera-v-12-dome
- https://geocult.ru/natalnaya-karta/venera-v-2-dome
- https://geocult.ru/natalnaya-karta/venera-v-3-dome
- https://geocult.ru/natalnaya-karta/venera-v-4-dome
- https://geocult.ru/natalnaya-karta/venera-v-5-dome
- https://geocult.ru/natalnaya-karta/venera-v-6-dome
- https://geocult.ru/natalnaya-karta/venera-v-7-dome
- https://geocult.ru/natalnaya-karta/venera-v-8-dome
- https://geocult.ru/natalnaya-karta/venera-v-9-dome

**mars** (12)
- https://geocult.ru/natalnaya-karta/mars-v-1-dome
- https://geocult.ru/natalnaya-karta/mars-v-10-dome
- https://geocult.ru/natalnaya-karta/mars-v-11-dome
- https://geocult.ru/natalnaya-karta/mars-v-12-dome
- https://geocult.ru/natalnaya-karta/mars-v-2-dome
- https://geocult.ru/natalnaya-karta/mars-v-3-dome
- https://geocult.ru/natalnaya-karta/mars-v-4-dome
- https://geocult.ru/natalnaya-karta/mars-v-5-dome
- https://geocult.ru/natalnaya-karta/mars-v-6-dome
- https://geocult.ru/natalnaya-karta/mars-v-7-dome
- https://geocult.ru/natalnaya-karta/mars-v-8-dome
- https://geocult.ru/natalnaya-karta/mars-v-9-dome

**yupiter** (12)
- https://geocult.ru/natalnaya-karta/yupiter-v-1-dome
- https://geocult.ru/natalnaya-karta/yupiter-v-10-dome
- https://geocult.ru/natalnaya-karta/yupiter-v-11-dome
- https://geocult.ru/natalnaya-karta/yupiter-v-12-dome
- https://geocult.ru/natalnaya-karta/yupiter-v-2-dome
- https://geocult.ru/natalnaya-karta/yupiter-v-3-dome
- https://geocult.ru/natalnaya-karta/yupiter-v-4-dome
- https://geocult.ru/natalnaya-karta/yupiter-v-5-dome
- https://geocult.ru/natalnaya-karta/yupiter-v-6-dome
- https://geocult.ru/natalnaya-karta/yupiter-v-7-dome
- https://geocult.ru/natalnaya-karta/yupiter-v-8-dome
- https://geocult.ru/natalnaya-karta/yupiter-v-9-dome

**saturn** (12)
- https://geocult.ru/natalnaya-karta/saturn-v-1-dome
- https://geocult.ru/natalnaya-karta/saturn-v-10-dome
- https://geocult.ru/natalnaya-karta/saturn-v-11-dome
- https://geocult.ru/natalnaya-karta/saturn-v-12-dome
- https://geocult.ru/natalnaya-karta/saturn-v-2-dome
- https://geocult.ru/natalnaya-karta/saturn-v-3-dome
- https://geocult.ru/natalnaya-karta/saturn-v-4-dome
- https://geocult.ru/natalnaya-karta/saturn-v-5-dome
- https://geocult.ru/natalnaya-karta/saturn-v-6-dome
- https://geocult.ru/natalnaya-karta/saturn-v-7-dome
- https://geocult.ru/natalnaya-karta/saturn-v-8-dome
- https://geocult.ru/natalnaya-karta/saturn-v-9-dome

**uran** (12)
- https://geocult.ru/natalnaya-karta/uran-v-1-dome
- https://geocult.ru/natalnaya-karta/uran-v-10-dome
- https://geocult.ru/natalnaya-karta/uran-v-11-dome
- https://geocult.ru/natalnaya-karta/uran-v-12-dome
- https://geocult.ru/natalnaya-karta/uran-v-2-dome
- https://geocult.ru/natalnaya-karta/uran-v-3-dome
- https://geocult.ru/natalnaya-karta/uran-v-4-dome
- https://geocult.ru/natalnaya-karta/uran-v-5-dome
- https://geocult.ru/natalnaya-karta/uran-v-6-dome
- https://geocult.ru/natalnaya-karta/uran-v-7-dome
- https://geocult.ru/natalnaya-karta/uran-v-8-dome
- https://geocult.ru/natalnaya-karta/uran-v-9-dome

**neptun** (12)
- https://geocult.ru/natalnaya-karta/neptun-v-1-dome
- https://geocult.ru/natalnaya-karta/neptun-v-10-dome
- https://geocult.ru/natalnaya-karta/neptun-v-11-dome
- https://geocult.ru/natalnaya-karta/neptun-v-12-dome
- https://geocult.ru/natalnaya-karta/neptun-v-3-dome
- https://geocult.ru/natalnaya-karta/neptun-v-4-dome
- https://geocult.ru/natalnaya-karta/neptun-v-5-dome
- https://geocult.ru/natalnaya-karta/neptun-v-6-dome
- https://geocult.ru/natalnaya-karta/neptun-v-7-dome
- https://geocult.ru/natalnaya-karta/neptun-v-8-dome
- https://geocult.ru/natalnaya-karta/neptun-v-9-dome
- https://geocult.ru/natalnaya-karta/neptun-vo-2-dome

**pluton** (12)
- https://geocult.ru/natalnaya-karta/pluton-v-1-dome
- https://geocult.ru/natalnaya-karta/pluton-v-10-dome
- https://geocult.ru/natalnaya-karta/pluton-v-11-dome
- https://geocult.ru/natalnaya-karta/pluton-v-12-dome
- https://geocult.ru/natalnaya-karta/pluton-v-3-dome
- https://geocult.ru/natalnaya-karta/pluton-v-4-dome
- https://geocult.ru/natalnaya-karta/pluton-v-5-dome
- https://geocult.ru/natalnaya-karta/pluton-v-6-dome
- https://geocult.ru/natalnaya-karta/pluton-v-7-dome
- https://geocult.ru/natalnaya-karta/pluton-v-8-dome
- https://geocult.ru/natalnaya-karta/pluton-v-9-dome
- https://geocult.ru/natalnaya-karta/pluton-vo-2-dome

**hiron** (12)
- https://geocult.ru/natalnaya-karta/hiron-v-1-dome
- https://geocult.ru/natalnaya-karta/hiron-v-10-dome
- https://geocult.ru/natalnaya-karta/hiron-v-11-dome
- https://geocult.ru/natalnaya-karta/hiron-v-12-dome
- https://geocult.ru/natalnaya-karta/hiron-v-3-dome
- https://geocult.ru/natalnaya-karta/hiron-v-4-dome
- https://geocult.ru/natalnaya-karta/hiron-v-5-dome
- https://geocult.ru/natalnaya-karta/hiron-v-6-dome
- https://geocult.ru/natalnaya-karta/hiron-v-7-dome
- https://geocult.ru/natalnaya-karta/hiron-v-8-dome
- https://geocult.ru/natalnaya-karta/hiron-v-9-dome
- https://geocult.ru/natalnaya-karta/hiron-vo-2-dome

**lilit** (12)
- https://geocult.ru/natalnaya-karta/lilit-chernaya-luna-v-1-dome
- https://geocult.ru/natalnaya-karta/lilit-chernaya-luna-v-10-dome
- https://geocult.ru/natalnaya-karta/lilit-chernaya-luna-v-11-dome
- https://geocult.ru/natalnaya-karta/lilit-chernaya-luna-v-12-dome
- https://geocult.ru/natalnaya-karta/lilit-chernaya-luna-v-3-dome
- https://geocult.ru/natalnaya-karta/lilit-chernaya-luna-v-4-dome
- https://geocult.ru/natalnaya-karta/lilit-chernaya-luna-v-5-dome
- https://geocult.ru/natalnaya-karta/lilit-chernaya-luna-v-6-dome
- https://geocult.ru/natalnaya-karta/lilit-chernaya-luna-v-7-dome
- https://geocult.ru/natalnaya-karta/lilit-chernaya-luna-v-8-dome
- https://geocult.ru/natalnaya-karta/lilit-chernaya-luna-v-9-dome
- https://geocult.ru/natalnaya-karta/lilit-chernaya-luna-vo-2-dome

**selena** (12)
- https://geocult.ru/natalnaya-karta/selena-belaya-luna-v-1-dome
- https://geocult.ru/natalnaya-karta/selena-belaya-luna-v-10-dome
- https://geocult.ru/natalnaya-karta/selena-belaya-luna-v-11-dome
- https://geocult.ru/natalnaya-karta/selena-belaya-luna-v-12-dome
- https://geocult.ru/natalnaya-karta/selena-belaya-luna-v-2-dome
- https://geocult.ru/natalnaya-karta/selena-belaya-luna-v-3-dome
- https://geocult.ru/natalnaya-karta/selena-belaya-luna-v-4-dome
- https://geocult.ru/natalnaya-karta/selena-belaya-luna-v-5-dome-blagorodnyiy-ryitsar
- https://geocult.ru/natalnaya-karta/selena-belaya-luna-v-6-dome
- https://geocult.ru/natalnaya-karta/selena-belaya-luna-v-7-dome
- https://geocult.ru/natalnaya-karta/selena-belaya-luna-v-8-dome
- https://geocult.ru/natalnaya-karta/selena-belaya-luna-v-9-dome

**voshodyashhiy-uzel** (12)
- https://geocult.ru/natalnaya-karta/voshodyashhiy-uzel-v-1-dome-nishodyashhiy-v-7-dome
- https://geocult.ru/natalnaya-karta/voshodyashhiy-uzel-v-10-dome-nishodyashhiy-uzel-v-4-dome
- https://geocult.ru/natalnaya-karta/voshodyashhiy-uzel-v-11-dome-nishodyashhiy-uzel-v-5-dome
- https://geocult.ru/natalnaya-karta/voshodyashhiy-uzel-v-12-dome-nishodyashhiy-uzel-v-6-dome
- https://geocult.ru/natalnaya-karta/voshodyashhiy-uzel-v-3-dome-nishodyashhiy-uzel-v-9-dome
- https://geocult.ru/natalnaya-karta/voshodyashhiy-uzel-v-4-dome-nishodyashhiy-uzel-v-10-dome
- https://geocult.ru/natalnaya-karta/voshodyashhiy-uzel-v-5-dome-nishodyashhiy-uzel-v-11-dome
- https://geocult.ru/natalnaya-karta/voshodyashhiy-uzel-v-6-dome-nishodyashhiy-uzel-v-12-dome
- https://geocult.ru/natalnaya-karta/voshodyashhiy-uzel-v-7-dome-nishodyashhiy-uzel-v-1-dome
- https://geocult.ru/natalnaya-karta/voshodyashhiy-uzel-v-8-dome-nishodyashhiy-uzel-v-2-dome
- https://geocult.ru/natalnaya-karta/voshodyashhiy-uzel-v-9-dome-nishodyashhiy-uzel-v-3-dome
- https://geocult.ru/natalnaya-karta/voshodyashhiy-uzel-vo-2-dome-nishodyashhiy-uzel-v-8-dome

Хабы «планеты в N доме»:
- https://geocult.ru/natalnaya-karta/planetyi-v-chetvertom-dome
- https://geocult.ru/natalnaya-karta/planetyi-v-desyatom-dome
- https://geocult.ru/natalnaya-karta/planetyi-v-devyatom-dome
- https://geocult.ru/natalnaya-karta/planetyi-v-dvenadtsatom-dome
- https://geocult.ru/natalnaya-karta/planetyi-v-odinnadtsatom-dome
- https://geocult.ru/natalnaya-karta/planetyi-v-pervom-dome
- https://geocult.ru/natalnaya-karta/planetyi-v-pyatom-dome
- https://geocult.ru/natalnaya-karta/planetyi-v-retrograde
- https://geocult.ru/natalnaya-karta/planetyi-v-sedmom-dome
- https://geocult.ru/natalnaya-karta/planetyi-v-shestom-dome
- https://geocult.ru/natalnaya-karta/planetyi-v-tretem-dome
- https://geocult.ru/natalnaya-karta/planetyi-v-vosmom-dome
- https://geocult.ru/natalnaya-karta/planetyi-vo-vtorom-dome

Дома (общие):
- https://geocult.ru/natalnaya-karta/chetvertyiy-dom-goroskopa
- https://geocult.ru/natalnaya-karta/desyatyiy-dom-goroskopa
- https://geocult.ru/natalnaya-karta/devyatyiy-dom-goroskopa
- https://geocult.ru/natalnaya-karta/dvenadtsatyiy-dom-goroskopa
- https://geocult.ru/natalnaya-karta/odinnadtsatyiy-dom-goroskopa
- https://geocult.ru/natalnaya-karta/pervyiy-dom-goroskopa
- https://geocult.ru/natalnaya-karta/pyatyiy-dom-goroskopa
- https://geocult.ru/natalnaya-karta/sedmoy-dom-goroskopa
- https://geocult.ru/natalnaya-karta/shestoy-dom-goroskopa
- https://geocult.ru/natalnaya-karta/tretiy-dom-goroskopa
- https://geocult.ru/natalnaya-karta/vosmoy-dom-goroskopa
- https://geocult.ru/natalnaya-karta/vtoroy-dom-goroskopa

Куспиды «N дом в знаке»: 144 страниц, пример https://geocult.ru/natalnaya-karta/7-dom-v-vesah; «управитель N дома в M доме»: 13 страниц, пример https://geocult.ru/natalnaya-karta/upravitel-1-doma-v-1-dome; релокация: 84 страниц.

### 4.4. Аспекты

Шаблон: `<аспект>-<планета1>-<планета2>`, аспекты в URL: soedinenie, sekstil, kvadrat (иногда kvadratura), trigon, oppozitsiya, kvikons. Счёт: соединение 103, секстиль 100, квадрат 98, трин 98, оппозиция 98, квиконс 63. Участвуют планеты, Хирон, Лилит, Селена, узлы, ASC, MC. Часть аспектов с IC/DS/Селеной — на форуме (/forum/NNNNN/...).

Хабы аспектов по паре планет:
- https://geocult.ru/natalnaya-karta/aspektyi-lunyi
- https://geocult.ru/natalnaya-karta/aspektyi-lunyi-i-astsendenta
- https://geocult.ru/natalnaya-karta/aspektyi-lunyi-i-marsa
- https://geocult.ru/natalnaya-karta/aspektyi-lunyi-i-merkuriya
- https://geocult.ru/natalnaya-karta/aspektyi-lunyi-i-neptuna
- https://geocult.ru/natalnaya-karta/aspektyi-lunyi-i-plutona
- https://geocult.ru/natalnaya-karta/aspektyi-lunyi-i-saturna
- https://geocult.ru/natalnaya-karta/aspektyi-lunyi-i-urana
- https://geocult.ru/natalnaya-karta/aspektyi-lunyi-i-veneryi
- https://geocult.ru/natalnaya-karta/aspektyi-lunyi-i-yupiterom
- https://geocult.ru/natalnaya-karta/aspektyi-marsa
- https://geocult.ru/natalnaya-karta/aspektyi-marsa-i-astsendenta
- https://geocult.ru/natalnaya-karta/aspektyi-marsa-i-neptuna
- https://geocult.ru/natalnaya-karta/aspektyi-marsa-i-plutona
- https://geocult.ru/natalnaya-karta/aspektyi-marsa-i-saturna
- https://geocult.ru/natalnaya-karta/aspektyi-marsa-i-urana
- https://geocult.ru/natalnaya-karta/aspektyi-marsa-i-yupitera
- https://geocult.ru/natalnaya-karta/aspektyi-merkuriya
- https://geocult.ru/natalnaya-karta/aspektyi-merkuriya-i-astsendenta
- https://geocult.ru/natalnaya-karta/aspektyi-merkuriya-i-marsa
- https://geocult.ru/natalnaya-karta/aspektyi-merkuriya-i-neptuna
- https://geocult.ru/natalnaya-karta/aspektyi-merkuriya-i-plutona
- https://geocult.ru/natalnaya-karta/aspektyi-merkuriya-i-saturna
- https://geocult.ru/natalnaya-karta/aspektyi-merkuriya-i-urana
- https://geocult.ru/natalnaya-karta/aspektyi-merkuriya-i-veneryi
- https://geocult.ru/natalnaya-karta/aspektyi-merkuriya-i-yupitera
- https://geocult.ru/natalnaya-karta/aspektyi-neptuna
- https://geocult.ru/natalnaya-karta/aspektyi-neptuna-i-astsendenta
- https://geocult.ru/natalnaya-karta/aspektyi-neptuna-i-plutona
- https://geocult.ru/natalnaya-karta/aspektyi-planet
- https://geocult.ru/natalnaya-karta/aspektyi-plutona
- https://geocult.ru/natalnaya-karta/aspektyi-plutona-i-astsendenta
- https://geocult.ru/natalnaya-karta/aspektyi-saturna
- https://geocult.ru/natalnaya-karta/aspektyi-saturna-i-astsendenta
- https://geocult.ru/natalnaya-karta/aspektyi-saturna-i-neptuna
- https://geocult.ru/natalnaya-karta/aspektyi-saturna-i-plutona
- https://geocult.ru/natalnaya-karta/aspektyi-saturna-i-uranom
- https://geocult.ru/natalnaya-karta/aspektyi-solntsa
- https://geocult.ru/natalnaya-karta/aspektyi-solntsa-i-astsendenta
- https://geocult.ru/natalnaya-karta/aspektyi-solntsa-i-lunyi
- https://geocult.ru/natalnaya-karta/aspektyi-solntsa-i-marsa
- https://geocult.ru/natalnaya-karta/aspektyi-solntsa-i-neptuna
- https://geocult.ru/natalnaya-karta/aspektyi-solntsa-i-plutona
- https://geocult.ru/natalnaya-karta/aspektyi-solntsa-i-saturna
- https://geocult.ru/natalnaya-karta/aspektyi-solntsa-i-urana
- https://geocult.ru/natalnaya-karta/aspektyi-solntsa-i-veneryi
- https://geocult.ru/natalnaya-karta/aspektyi-solntsa-i-yupitera
- https://geocult.ru/natalnaya-karta/aspektyi-urana
- https://geocult.ru/natalnaya-karta/aspektyi-urana-i-astsendenta
- https://geocult.ru/natalnaya-karta/aspektyi-urana-i-neptuna
- https://geocult.ru/natalnaya-karta/aspektyi-urana-i-plutona
- https://geocult.ru/natalnaya-karta/aspektyi-veneryi
- https://geocult.ru/natalnaya-karta/aspektyi-veneryi-i-astsendenta
- https://geocult.ru/natalnaya-karta/aspektyi-veneryi-i-marsa
- https://geocult.ru/natalnaya-karta/aspektyi-veneryi-i-neptuna
- https://geocult.ru/natalnaya-karta/aspektyi-veneryi-i-plutona
- https://geocult.ru/natalnaya-karta/aspektyi-veneryi-i-saturna
- https://geocult.ru/natalnaya-karta/aspektyi-veneryi-i-urana
- https://geocult.ru/natalnaya-karta/aspektyi-veneryi-i-yupitera
- https://geocult.ru/natalnaya-karta/aspektyi-yupitera


**soedinenie**
- https://geocult.ru/natalnaya-karta/soedinenie-astsendent-lilit
- https://geocult.ru/natalnaya-karta/soedinenie-astsendent-selena
- https://geocult.ru/natalnaya-karta/soedinenie-hiron-lilit
- https://geocult.ru/natalnaya-karta/soedinenie-hiron-luna
- https://geocult.ru/natalnaya-karta/soedinenie-hiron-mars
- https://geocult.ru/natalnaya-karta/soedinenie-hiron-merkuriy
- https://geocult.ru/natalnaya-karta/soedinenie-hiron-neptun
- https://geocult.ru/natalnaya-karta/soedinenie-hiron-pluton
- https://geocult.ru/natalnaya-karta/soedinenie-hiron-selena
- https://geocult.ru/natalnaya-karta/soedinenie-hiron-solntse
- https://geocult.ru/natalnaya-karta/soedinenie-hiron-uran
- https://geocult.ru/natalnaya-karta/soedinenie-hiron-venera
- https://geocult.ru/natalnaya-karta/soedinenie-hiron-yupiter
- https://geocult.ru/natalnaya-karta/soedinenie-luna-astsendent
- https://geocult.ru/natalnaya-karta/soedinenie-luna-lilit
- https://geocult.ru/natalnaya-karta/soedinenie-luna-mars
- https://geocult.ru/natalnaya-karta/soedinenie-luna-merkuriy
- https://geocult.ru/natalnaya-karta/soedinenie-luna-ms
- https://geocult.ru/natalnaya-karta/soedinenie-luna-neptun
- https://geocult.ru/natalnaya-karta/soedinenie-luna-pluton
- https://geocult.ru/natalnaya-karta/soedinenie-luna-saturn
- https://geocult.ru/natalnaya-karta/soedinenie-luna-selena
- https://geocult.ru/natalnaya-karta/soedinenie-luna-uran
- https://geocult.ru/natalnaya-karta/soedinenie-luna-venera
- https://geocult.ru/natalnaya-karta/soedinenie-luna-yupiter
- https://geocult.ru/natalnaya-karta/soedinenie-mars-astsendent
- https://geocult.ru/natalnaya-karta/soedinenie-mars-lilit
- https://geocult.ru/natalnaya-karta/soedinenie-mars-ms
- https://geocult.ru/natalnaya-karta/soedinenie-mars-neptun
- https://geocult.ru/natalnaya-karta/soedinenie-mars-pluton
- https://geocult.ru/natalnaya-karta/soedinenie-mars-saturn
- https://geocult.ru/natalnaya-karta/soedinenie-mars-selena
- https://geocult.ru/natalnaya-karta/soedinenie-mars-uran
- https://geocult.ru/natalnaya-karta/soedinenie-mars-yupiter
- https://geocult.ru/natalnaya-karta/soedinenie-merkuriy-astsendent
- https://geocult.ru/natalnaya-karta/soedinenie-merkuriy-lilit
- https://geocult.ru/natalnaya-karta/soedinenie-merkuriy-mars
- https://geocult.ru/natalnaya-karta/soedinenie-merkuriy-ms
- https://geocult.ru/natalnaya-karta/soedinenie-merkuriy-neptun
- https://geocult.ru/natalnaya-karta/soedinenie-merkuriy-pluton
- https://geocult.ru/natalnaya-karta/soedinenie-merkuriy-saturn
- https://geocult.ru/natalnaya-karta/soedinenie-merkuriy-selena
- https://geocult.ru/natalnaya-karta/soedinenie-merkuriy-uran
- https://geocult.ru/natalnaya-karta/soedinenie-merkuriy-venera
- https://geocult.ru/natalnaya-karta/soedinenie-merkuriy-yupiter
- https://geocult.ru/natalnaya-karta/soedinenie-ms-lilit
- https://geocult.ru/natalnaya-karta/soedinenie-ms-selena
- https://geocult.ru/natalnaya-karta/soedinenie-neptun-astsendent
- https://geocult.ru/natalnaya-karta/soedinenie-neptun-lilit
- https://geocult.ru/natalnaya-karta/soedinenie-neptun-ms
- https://geocult.ru/natalnaya-karta/soedinenie-neptun-pluton
- https://geocult.ru/natalnaya-karta/soedinenie-neptun-selena
- https://geocult.ru/natalnaya-karta/soedinenie-pluton-astsendent
- https://geocult.ru/natalnaya-karta/soedinenie-pluton-lilit
- https://geocult.ru/natalnaya-karta/soedinenie-pluton-ms
- https://geocult.ru/natalnaya-karta/soedinenie-pluton-selena
- https://geocult.ru/natalnaya-karta/soedinenie-saturn-astsendent
- https://geocult.ru/natalnaya-karta/soedinenie-saturn-hiron
- https://geocult.ru/natalnaya-karta/soedinenie-saturn-lilit
- https://geocult.ru/natalnaya-karta/soedinenie-saturn-ms
- https://geocult.ru/natalnaya-karta/soedinenie-saturn-neptun
- https://geocult.ru/natalnaya-karta/soedinenie-saturn-pluton
- https://geocult.ru/natalnaya-karta/soedinenie-saturn-selena
- https://geocult.ru/natalnaya-karta/soedinenie-saturn-uran
- https://geocult.ru/natalnaya-karta/soedinenie-selena-lilit
- https://geocult.ru/natalnaya-karta/soedinenie-selena-solntse
- https://geocult.ru/natalnaya-karta/soedinenie-solntse-astsendent
- https://geocult.ru/natalnaya-karta/soedinenie-solntse-lilit
- https://geocult.ru/natalnaya-karta/soedinenie-solntse-luna
- https://geocult.ru/natalnaya-karta/soedinenie-solntse-mars
- https://geocult.ru/natalnaya-karta/soedinenie-solntse-merkuriy
- https://geocult.ru/natalnaya-karta/soedinenie-solntse-ms
- https://geocult.ru/natalnaya-karta/soedinenie-solntse-neptun
- https://geocult.ru/natalnaya-karta/soedinenie-solntse-pluton
- https://geocult.ru/natalnaya-karta/soedinenie-solntse-saturn
- https://geocult.ru/natalnaya-karta/soedinenie-solntse-uran
- https://geocult.ru/natalnaya-karta/soedinenie-solntse-venera
- https://geocult.ru/natalnaya-karta/soedinenie-solntse-yupiter
- https://geocult.ru/natalnaya-karta/soedinenie-uran-astsendent
- https://geocult.ru/natalnaya-karta/soedinenie-uran-lilit
- https://geocult.ru/natalnaya-karta/soedinenie-uran-ms
- https://geocult.ru/natalnaya-karta/soedinenie-uran-neptun
- https://geocult.ru/natalnaya-karta/soedinenie-uran-pluton
- https://geocult.ru/natalnaya-karta/soedinenie-uran-selena
- https://geocult.ru/natalnaya-karta/soedinenie-venera-astsendent
- https://geocult.ru/natalnaya-karta/soedinenie-venera-lilit
- https://geocult.ru/natalnaya-karta/soedinenie-venera-mars
- https://geocult.ru/natalnaya-karta/soedinenie-venera-ms
- https://geocult.ru/natalnaya-karta/soedinenie-venera-neptun
- https://geocult.ru/natalnaya-karta/soedinenie-venera-pluton
- https://geocult.ru/natalnaya-karta/soedinenie-venera-saturn
- https://geocult.ru/natalnaya-karta/soedinenie-venera-selena
- https://geocult.ru/natalnaya-karta/soedinenie-venera-uran
- https://geocult.ru/natalnaya-karta/soedinenie-venera-yupiter
- https://geocult.ru/natalnaya-karta/soedinenie-yupiter-astsendent
- https://geocult.ru/natalnaya-karta/soedinenie-yupiter-lilit
- https://geocult.ru/natalnaya-karta/soedinenie-yupiter-ms
- https://geocult.ru/natalnaya-karta/soedinenie-yupiter-neptun
- https://geocult.ru/natalnaya-karta/soedinenie-yupiter-pluton
- https://geocult.ru/natalnaya-karta/soedinenie-yupiter-saturn
- https://geocult.ru/natalnaya-karta/soedinenie-yupiter-selena
- https://geocult.ru/natalnaya-karta/soedinenie-yupiter-uran
- https://geocult.ru/natalnaya-karta/soedinenie-yupitera-s-selenoy

**sekstil**
- https://geocult.ru/natalnaya-karta/sekstil-astsendent-lilit
- https://geocult.ru/natalnaya-karta/sekstil-hiron-lilit
- https://geocult.ru/natalnaya-karta/sekstil-hiron-luna
- https://geocult.ru/natalnaya-karta/sekstil-hiron-mars
- https://geocult.ru/natalnaya-karta/sekstil-hiron-merkuriy
- https://geocult.ru/natalnaya-karta/sekstil-hiron-neptun
- https://geocult.ru/natalnaya-karta/sekstil-hiron-pluton
- https://geocult.ru/natalnaya-karta/sekstil-hiron-saturn
- https://geocult.ru/natalnaya-karta/sekstil-hiron-solntse
- https://geocult.ru/natalnaya-karta/sekstil-hiron-uran
- https://geocult.ru/natalnaya-karta/sekstil-hiron-venera
- https://geocult.ru/natalnaya-karta/sekstil-luna-astsendent
- https://geocult.ru/natalnaya-karta/sekstil-luna-lilit
- https://geocult.ru/natalnaya-karta/sekstil-luna-mars
- https://geocult.ru/natalnaya-karta/sekstil-luna-merkuriy
- https://geocult.ru/natalnaya-karta/sekstil-luna-ms
- https://geocult.ru/natalnaya-karta/sekstil-luna-neptun
- https://geocult.ru/natalnaya-karta/sekstil-luna-pluton
- https://geocult.ru/natalnaya-karta/sekstil-luna-saturn
- https://geocult.ru/natalnaya-karta/sekstil-luna-uran
- https://geocult.ru/natalnaya-karta/sekstil-luna-venera
- https://geocult.ru/natalnaya-karta/sekstil-luna-yupiter
- https://geocult.ru/natalnaya-karta/sekstil-mars-astsendent
- https://geocult.ru/natalnaya-karta/sekstil-mars-lilit
- https://geocult.ru/natalnaya-karta/sekstil-mars-ms
- https://geocult.ru/natalnaya-karta/sekstil-mars-neptun
- https://geocult.ru/natalnaya-karta/sekstil-mars-pluton
- https://geocult.ru/natalnaya-karta/sekstil-mars-saturn
- https://geocult.ru/natalnaya-karta/sekstil-mars-uran
- https://geocult.ru/natalnaya-karta/sekstil-mars-yupiter
- https://geocult.ru/natalnaya-karta/sekstil-merkuriy-astsendent
- https://geocult.ru/natalnaya-karta/sekstil-merkuriy-lilit
- https://geocult.ru/natalnaya-karta/sekstil-merkuriy-mars
- https://geocult.ru/natalnaya-karta/sekstil-merkuriy-ms
- https://geocult.ru/natalnaya-karta/sekstil-merkuriy-neptun
- https://geocult.ru/natalnaya-karta/sekstil-merkuriy-pluton
- https://geocult.ru/natalnaya-karta/sekstil-merkuriy-saturn
- https://geocult.ru/natalnaya-karta/sekstil-merkuriy-uran
- https://geocult.ru/natalnaya-karta/sekstil-merkuriy-venera
- https://geocult.ru/natalnaya-karta/sekstil-merkuriy-yupiter
- https://geocult.ru/natalnaya-karta/sekstil-ms-lilit
- https://geocult.ru/natalnaya-karta/sekstil-neptun-astsendent
- https://geocult.ru/natalnaya-karta/sekstil-neptun-lilit
- https://geocult.ru/natalnaya-karta/sekstil-neptun-ms
- https://geocult.ru/natalnaya-karta/sekstil-neptun-pluton
- https://geocult.ru/natalnaya-karta/sekstil-pluton-astsendent
- https://geocult.ru/natalnaya-karta/sekstil-pluton-lilit
- https://geocult.ru/natalnaya-karta/sekstil-pluton-ms
- https://geocult.ru/natalnaya-karta/sekstil-saturn-astsendent
- https://geocult.ru/natalnaya-karta/sekstil-saturn-lilit
- https://geocult.ru/natalnaya-karta/sekstil-saturn-ms
- https://geocult.ru/natalnaya-karta/sekstil-saturn-neptun
- https://geocult.ru/natalnaya-karta/sekstil-saturn-pluton
- https://geocult.ru/natalnaya-karta/sekstil-saturn-uran
- https://geocult.ru/natalnaya-karta/sekstil-solntse-astsendent
- https://geocult.ru/natalnaya-karta/sekstil-solntse-lilit
- https://geocult.ru/natalnaya-karta/sekstil-solntse-luna
- https://geocult.ru/natalnaya-karta/sekstil-solntse-mars
- https://geocult.ru/natalnaya-karta/sekstil-solntse-ms
- https://geocult.ru/natalnaya-karta/sekstil-solntse-neptun
- https://geocult.ru/natalnaya-karta/sekstil-solntse-pluton
- https://geocult.ru/natalnaya-karta/sekstil-solntse-saturn
- https://geocult.ru/natalnaya-karta/sekstil-solntse-uran
- https://geocult.ru/natalnaya-karta/sekstil-solntse-yupiter
- https://geocult.ru/natalnaya-karta/sekstil-uran-astsendent
- https://geocult.ru/natalnaya-karta/sekstil-uran-lilit
- https://geocult.ru/natalnaya-karta/sekstil-uran-ms
- https://geocult.ru/natalnaya-karta/sekstil-uran-neptun
- https://geocult.ru/natalnaya-karta/sekstil-uran-pluton
- https://geocult.ru/natalnaya-karta/sekstil-venera-astsendent
- https://geocult.ru/natalnaya-karta/sekstil-venera-lilit
- https://geocult.ru/natalnaya-karta/sekstil-venera-mars
- https://geocult.ru/natalnaya-karta/sekstil-venera-ms
- https://geocult.ru/natalnaya-karta/sekstil-venera-neptun
- https://geocult.ru/natalnaya-karta/sekstil-venera-pluton
- https://geocult.ru/natalnaya-karta/sekstil-venera-saturn
- https://geocult.ru/natalnaya-karta/sekstil-venera-uran
- https://geocult.ru/natalnaya-karta/sekstil-venera-yupiter
- https://geocult.ru/natalnaya-karta/sekstil-voshodyashhiy-nishodyashhiy-uzel-astsendent
- https://geocult.ru/natalnaya-karta/sekstil-voshodyashhiy-nishodyashhiy-uzel-hiron
- https://geocult.ru/natalnaya-karta/sekstil-voshodyashhiy-nishodyashhiy-uzel-lilit
- https://geocult.ru/natalnaya-karta/sekstil-voshodyashhiy-nishodyashhiy-uzel-luna
- https://geocult.ru/natalnaya-karta/sekstil-voshodyashhiy-nishodyashhiy-uzel-mars
- https://geocult.ru/natalnaya-karta/sekstil-voshodyashhiy-nishodyashhiy-uzel-merkuriy
- https://geocult.ru/natalnaya-karta/sekstil-voshodyashhiy-nishodyashhiy-uzel-neptun
- https://geocult.ru/natalnaya-karta/sekstil-voshodyashhiy-nishodyashhiy-uzel-pluton
- https://geocult.ru/natalnaya-karta/sekstil-voshodyashhiy-nishodyashhiy-uzel-saturn
- https://geocult.ru/natalnaya-karta/sekstil-voshodyashhiy-nishodyashhiy-uzel-selena
- https://geocult.ru/natalnaya-karta/sekstil-voshodyashhiy-nishodyashhiy-uzel-seredinyi-neba
- https://geocult.ru/natalnaya-karta/sekstil-voshodyashhiy-nishodyashhiy-uzel-uran
- https://geocult.ru/natalnaya-karta/sekstil-voshodyashhiy-nishodyashhiy-uzel-venera
- https://geocult.ru/natalnaya-karta/sekstil-voshodyashhiy-nishodyashhiy-uzel-yupiter
- https://geocult.ru/natalnaya-karta/sekstil-yupiter-astsendent
- https://geocult.ru/natalnaya-karta/sekstil-yupiter-hiron
- https://geocult.ru/natalnaya-karta/sekstil-yupiter-lilit
- https://geocult.ru/natalnaya-karta/sekstil-yupiter-ms
- https://geocult.ru/natalnaya-karta/sekstil-yupiter-neptun
- https://geocult.ru/natalnaya-karta/sekstil-yupiter-pluton
- https://geocult.ru/natalnaya-karta/sekstil-yupiter-saturn
- https://geocult.ru/natalnaya-karta/sekstil-yupiter-uran

**kvadrat**
- https://geocult.ru/natalnaya-karta/kvadrat-hiron-lilit
- https://geocult.ru/natalnaya-karta/kvadrat-hiron-luna
- https://geocult.ru/natalnaya-karta/kvadrat-hiron-mars
- https://geocult.ru/natalnaya-karta/kvadrat-hiron-merkuriy
- https://geocult.ru/natalnaya-karta/kvadrat-hiron-neptun
- https://geocult.ru/natalnaya-karta/kvadrat-hiron-pluton
- https://geocult.ru/natalnaya-karta/kvadrat-hiron-saturn
- https://geocult.ru/natalnaya-karta/kvadrat-hiron-solntse
- https://geocult.ru/natalnaya-karta/kvadrat-hiron-uran
- https://geocult.ru/natalnaya-karta/kvadrat-hiron-venera
- https://geocult.ru/natalnaya-karta/kvadrat-hiron-yupiter
- https://geocult.ru/natalnaya-karta/kvadrat-luna-astsendent
- https://geocult.ru/natalnaya-karta/kvadrat-luna-lilit
- https://geocult.ru/natalnaya-karta/kvadrat-luna-mars
- https://geocult.ru/natalnaya-karta/kvadrat-luna-merkuriy
- https://geocult.ru/natalnaya-karta/kvadrat-luna-ms
- https://geocult.ru/natalnaya-karta/kvadrat-luna-neptun
- https://geocult.ru/natalnaya-karta/kvadrat-luna-pluton
- https://geocult.ru/natalnaya-karta/kvadrat-luna-saturn
- https://geocult.ru/natalnaya-karta/kvadrat-luna-uran
- https://geocult.ru/natalnaya-karta/kvadrat-luna-venera
- https://geocult.ru/natalnaya-karta/kvadrat-luna-yupiter
- https://geocult.ru/natalnaya-karta/kvadrat-mars-astsendent
- https://geocult.ru/natalnaya-karta/kvadrat-mars-lilit
- https://geocult.ru/natalnaya-karta/kvadrat-mars-ms
- https://geocult.ru/natalnaya-karta/kvadrat-mars-neptun
- https://geocult.ru/natalnaya-karta/kvadrat-mars-pluton
- https://geocult.ru/natalnaya-karta/kvadrat-mars-saturn
- https://geocult.ru/natalnaya-karta/kvadrat-mars-uran
- https://geocult.ru/natalnaya-karta/kvadrat-mars-yupiter
- https://geocult.ru/natalnaya-karta/kvadrat-merkuriy-astsendent
- https://geocult.ru/natalnaya-karta/kvadrat-merkuriy-lilit
- https://geocult.ru/natalnaya-karta/kvadrat-merkuriy-mars
- https://geocult.ru/natalnaya-karta/kvadrat-merkuriy-ms
- https://geocult.ru/natalnaya-karta/kvadrat-merkuriy-neptun
- https://geocult.ru/natalnaya-karta/kvadrat-merkuriy-pluton
- https://geocult.ru/natalnaya-karta/kvadrat-merkuriy-saturn
- https://geocult.ru/natalnaya-karta/kvadrat-merkuriy-uran
- https://geocult.ru/natalnaya-karta/kvadrat-merkuriy-yupiter
- https://geocult.ru/natalnaya-karta/kvadrat-neptun-astsendent
- https://geocult.ru/natalnaya-karta/kvadrat-neptun-lilit
- https://geocult.ru/natalnaya-karta/kvadrat-neptun-ms
- https://geocult.ru/natalnaya-karta/kvadrat-neptun-pluton
- https://geocult.ru/natalnaya-karta/kvadrat-pluton-astsendent
- https://geocult.ru/natalnaya-karta/kvadrat-pluton-lilit
- https://geocult.ru/natalnaya-karta/kvadrat-pluton-ms
- https://geocult.ru/natalnaya-karta/kvadrat-saturn-astsendent
- https://geocult.ru/natalnaya-karta/kvadrat-saturn-lilit
- https://geocult.ru/natalnaya-karta/kvadrat-saturn-ms
- https://geocult.ru/natalnaya-karta/kvadrat-saturn-neptun
- https://geocult.ru/natalnaya-karta/kvadrat-saturn-pluton
- https://geocult.ru/natalnaya-karta/kvadrat-saturn-uran
- https://geocult.ru/natalnaya-karta/kvadrat-solntse-astsendent
- https://geocult.ru/natalnaya-karta/kvadrat-solntse-lilit
- https://geocult.ru/natalnaya-karta/kvadrat-solntse-ms
- https://geocult.ru/natalnaya-karta/kvadrat-uran-astsendent
- https://geocult.ru/natalnaya-karta/kvadrat-uran-lilit
- https://geocult.ru/natalnaya-karta/kvadrat-uran-ms
- https://geocult.ru/natalnaya-karta/kvadrat-uran-neptun
- https://geocult.ru/natalnaya-karta/kvadrat-uran-pluton
- https://geocult.ru/natalnaya-karta/kvadrat-venera-astsendent
- https://geocult.ru/natalnaya-karta/kvadrat-venera-lilit
- https://geocult.ru/natalnaya-karta/kvadrat-venera-mars
- https://geocult.ru/natalnaya-karta/kvadrat-venera-ms
- https://geocult.ru/natalnaya-karta/kvadrat-venera-neptun
- https://geocult.ru/natalnaya-karta/kvadrat-venera-pluton
- https://geocult.ru/natalnaya-karta/kvadrat-venera-saturn
- https://geocult.ru/natalnaya-karta/kvadrat-venera-uran
- https://geocult.ru/natalnaya-karta/kvadrat-venera-yupiter
- https://geocult.ru/natalnaya-karta/kvadrat-voshodyashhiy-nishodyashhiy-uzel-astsendent
- https://geocult.ru/natalnaya-karta/kvadrat-voshodyashhiy-nishodyashhiy-uzel-hiron
- https://geocult.ru/natalnaya-karta/kvadrat-voshodyashhiy-nishodyashhiy-uzel-lilit
- https://geocult.ru/natalnaya-karta/kvadrat-voshodyashhiy-nishodyashhiy-uzel-luna
- https://geocult.ru/natalnaya-karta/kvadrat-voshodyashhiy-nishodyashhiy-uzel-mars
- https://geocult.ru/natalnaya-karta/kvadrat-voshodyashhiy-nishodyashhiy-uzel-merkuriy
- https://geocult.ru/natalnaya-karta/kvadrat-voshodyashhiy-nishodyashhiy-uzel-ms-seredina-neba
- https://geocult.ru/natalnaya-karta/kvadrat-voshodyashhiy-nishodyashhiy-uzel-neptun
- https://geocult.ru/natalnaya-karta/kvadrat-voshodyashhiy-nishodyashhiy-uzel-pluton
- https://geocult.ru/natalnaya-karta/kvadrat-voshodyashhiy-nishodyashhiy-uzel-saturn
- https://geocult.ru/natalnaya-karta/kvadrat-voshodyashhiy-nishodyashhiy-uzel-selena
- https://geocult.ru/natalnaya-karta/kvadrat-voshodyashhiy-nishodyashhiy-uzel-solntse
- https://geocult.ru/natalnaya-karta/kvadrat-voshodyashhiy-nishodyashhiy-uzel-uran
- https://geocult.ru/natalnaya-karta/kvadrat-voshodyashhiy-nishodyashhiy-uzel-venera
- https://geocult.ru/natalnaya-karta/kvadrat-voshodyashhiy-nishodyashhiy-uzel-yupiter
- https://geocult.ru/natalnaya-karta/kvadrat-yupiter-astsendent
- https://geocult.ru/natalnaya-karta/kvadrat-yupiter-lilit
- https://geocult.ru/natalnaya-karta/kvadrat-yupiter-ms
- https://geocult.ru/natalnaya-karta/kvadrat-yupiter-neptun
- https://geocult.ru/natalnaya-karta/kvadrat-yupiter-pluton
- https://geocult.ru/natalnaya-karta/kvadrat-yupiter-saturn
- https://geocult.ru/natalnaya-karta/kvadrat-yupiter-uran
- https://geocult.ru/natalnaya-karta/kvadratura-solntse-luna
- https://geocult.ru/natalnaya-karta/kvadratura-solntse-mars
- https://geocult.ru/natalnaya-karta/kvadratura-solntse-neptun
- https://geocult.ru/natalnaya-karta/kvadratura-solntse-pluton
- https://geocult.ru/natalnaya-karta/kvadratura-solntse-saturn
- https://geocult.ru/natalnaya-karta/kvadratura-solntse-uran
- https://geocult.ru/natalnaya-karta/kvadratura-solntse-yupiter

**trigon**
- https://geocult.ru/natalnaya-karta/trigon-hiron-lilit
- https://geocult.ru/natalnaya-karta/trigon-hiron-mars
- https://geocult.ru/natalnaya-karta/trigon-hiron-neptun
- https://geocult.ru/natalnaya-karta/trigon-hiron-pluton
- https://geocult.ru/natalnaya-karta/trigon-hiron-saturn
- https://geocult.ru/natalnaya-karta/trigon-hiron-uran
- https://geocult.ru/natalnaya-karta/trigon-hiron-venera
- https://geocult.ru/natalnaya-karta/trigon-hiron-yupiter
- https://geocult.ru/natalnaya-karta/trigon-luna-astsendent
- https://geocult.ru/natalnaya-karta/trigon-luna-hiron
- https://geocult.ru/natalnaya-karta/trigon-luna-lilit
- https://geocult.ru/natalnaya-karta/trigon-luna-mars
- https://geocult.ru/natalnaya-karta/trigon-luna-merkuriy
- https://geocult.ru/natalnaya-karta/trigon-luna-ms
- https://geocult.ru/natalnaya-karta/trigon-luna-neptun
- https://geocult.ru/natalnaya-karta/trigon-luna-pluton
- https://geocult.ru/natalnaya-karta/trigon-luna-saturn
- https://geocult.ru/natalnaya-karta/trigon-luna-uran
- https://geocult.ru/natalnaya-karta/trigon-luna-venera
- https://geocult.ru/natalnaya-karta/trigon-luna-yupiter
- https://geocult.ru/natalnaya-karta/trigon-mars-astsendent
- https://geocult.ru/natalnaya-karta/trigon-mars-lilit
- https://geocult.ru/natalnaya-karta/trigon-mars-ms
- https://geocult.ru/natalnaya-karta/trigon-mars-neptun
- https://geocult.ru/natalnaya-karta/trigon-mars-pluton
- https://geocult.ru/natalnaya-karta/trigon-mars-saturn
- https://geocult.ru/natalnaya-karta/trigon-mars-uran
- https://geocult.ru/natalnaya-karta/trigon-mars-yupiter
- https://geocult.ru/natalnaya-karta/trigon-merkuriy-astsendent
- https://geocult.ru/natalnaya-karta/trigon-merkuriy-hiron
- https://geocult.ru/natalnaya-karta/trigon-merkuriy-lilit
- https://geocult.ru/natalnaya-karta/trigon-merkuriy-mars
- https://geocult.ru/natalnaya-karta/trigon-merkuriy-ms
- https://geocult.ru/natalnaya-karta/trigon-merkuriy-neptun
- https://geocult.ru/natalnaya-karta/trigon-merkuriy-pluton
- https://geocult.ru/natalnaya-karta/trigon-merkuriy-saturn
- https://geocult.ru/natalnaya-karta/trigon-merkuriy-uran
- https://geocult.ru/natalnaya-karta/trigon-merkuriy-yupiter
- https://geocult.ru/natalnaya-karta/trigon-neptun-astsendent
- https://geocult.ru/natalnaya-karta/trigon-neptun-lilit
- https://geocult.ru/natalnaya-karta/trigon-neptun-ms
- https://geocult.ru/natalnaya-karta/trigon-neptun-pluton
- https://geocult.ru/natalnaya-karta/trigon-pluton-astsendent
- https://geocult.ru/natalnaya-karta/trigon-pluton-lilit
- https://geocult.ru/natalnaya-karta/trigon-pluton-ms
- https://geocult.ru/natalnaya-karta/trigon-saturn-astsendent
- https://geocult.ru/natalnaya-karta/trigon-saturn-lilit
- https://geocult.ru/natalnaya-karta/trigon-saturn-ms
- https://geocult.ru/natalnaya-karta/trigon-saturn-neptun
- https://geocult.ru/natalnaya-karta/trigon-saturn-pluton
- https://geocult.ru/natalnaya-karta/trigon-saturn-uran
- https://geocult.ru/natalnaya-karta/trigon-solntse-astsendent
- https://geocult.ru/natalnaya-karta/trigon-solntse-hiron
- https://geocult.ru/natalnaya-karta/trigon-solntse-lilit
- https://geocult.ru/natalnaya-karta/trigon-solntse-luna
- https://geocult.ru/natalnaya-karta/trigon-solntse-mars
- https://geocult.ru/natalnaya-karta/trigon-solntse-ms
- https://geocult.ru/natalnaya-karta/trigon-solntse-neptun
- https://geocult.ru/natalnaya-karta/trigon-solntse-pluton
- https://geocult.ru/natalnaya-karta/trigon-solntse-saturn
- https://geocult.ru/natalnaya-karta/trigon-solntse-uran
- https://geocult.ru/natalnaya-karta/trigon-solntse-yupiter
- https://geocult.ru/natalnaya-karta/trigon-uran-astsendent
- https://geocult.ru/natalnaya-karta/trigon-uran-lilit
- https://geocult.ru/natalnaya-karta/trigon-uran-ms
- https://geocult.ru/natalnaya-karta/trigon-uran-neptun
- https://geocult.ru/natalnaya-karta/trigon-uran-pluton
- https://geocult.ru/natalnaya-karta/trigon-venera-astsendent
- https://geocult.ru/natalnaya-karta/trigon-venera-lilit
- https://geocult.ru/natalnaya-karta/trigon-venera-mars
- https://geocult.ru/natalnaya-karta/trigon-venera-ms
- https://geocult.ru/natalnaya-karta/trigon-venera-neptun
- https://geocult.ru/natalnaya-karta/trigon-venera-pluton
- https://geocult.ru/natalnaya-karta/trigon-venera-saturn
- https://geocult.ru/natalnaya-karta/trigon-venera-uran
- https://geocult.ru/natalnaya-karta/trigon-venera-yupiter
- https://geocult.ru/natalnaya-karta/trigon-voshodyashhiy-nishodyashhiy-uzel-astsendent
- https://geocult.ru/natalnaya-karta/trigon-voshodyashhiy-nishodyashhiy-uzel-hiron
- https://geocult.ru/natalnaya-karta/trigon-voshodyashhiy-nishodyashhiy-uzel-lilit
- https://geocult.ru/natalnaya-karta/trigon-voshodyashhiy-nishodyashhiy-uzel-luna
- https://geocult.ru/natalnaya-karta/trigon-voshodyashhiy-nishodyashhiy-uzel-mars
- https://geocult.ru/natalnaya-karta/trigon-voshodyashhiy-nishodyashhiy-uzel-meridian-seredinyi-neba
- https://geocult.ru/natalnaya-karta/trigon-voshodyashhiy-nishodyashhiy-uzel-merkuriy
- https://geocult.ru/natalnaya-karta/trigon-voshodyashhiy-nishodyashhiy-uzel-neptun
- https://geocult.ru/natalnaya-karta/trigon-voshodyashhiy-nishodyashhiy-uzel-pluton
- https://geocult.ru/natalnaya-karta/trigon-voshodyashhiy-nishodyashhiy-uzel-saturn
- https://geocult.ru/natalnaya-karta/trigon-voshodyashhiy-nishodyashhiy-uzel-selena
- https://geocult.ru/natalnaya-karta/trigon-voshodyashhiy-nishodyashhiy-uzel-solntse
- https://geocult.ru/natalnaya-karta/trigon-voshodyashhiy-nishodyashhiy-uzel-uran
- https://geocult.ru/natalnaya-karta/trigon-voshodyashhiy-nishodyashhiy-uzel-venera
- https://geocult.ru/natalnaya-karta/trigon-voshodyashhiy-nishodyashhiy-uzel-yupiter
- https://geocult.ru/natalnaya-karta/trigon-yupiter-astsendent
- https://geocult.ru/natalnaya-karta/trigon-yupiter-lilit
- https://geocult.ru/natalnaya-karta/trigon-yupiter-ms
- https://geocult.ru/natalnaya-karta/trigon-yupiter-neptun
- https://geocult.ru/natalnaya-karta/trigon-yupiter-pluton
- https://geocult.ru/natalnaya-karta/trigon-yupiter-saturn
- https://geocult.ru/natalnaya-karta/trigon-yupiter-uran

**oppozitsiya**
- https://geocult.ru/natalnaya-karta/oppozitsiya-hiron-lilit
- https://geocult.ru/natalnaya-karta/oppozitsiya-hiron-luna
- https://geocult.ru/natalnaya-karta/oppozitsiya-hiron-mars
- https://geocult.ru/natalnaya-karta/oppozitsiya-hiron-merkuriy
- https://geocult.ru/natalnaya-karta/oppozitsiya-hiron-neptun
- https://geocult.ru/natalnaya-karta/oppozitsiya-hiron-pluton
- https://geocult.ru/natalnaya-karta/oppozitsiya-hiron-saturn
- https://geocult.ru/natalnaya-karta/oppozitsiya-hiron-solntse
- https://geocult.ru/natalnaya-karta/oppozitsiya-hiron-uran
- https://geocult.ru/natalnaya-karta/oppozitsiya-hiron-venera
- https://geocult.ru/natalnaya-karta/oppozitsiya-hiron-yupiter
- https://geocult.ru/natalnaya-karta/oppozitsiya-luna-astsendent
- https://geocult.ru/natalnaya-karta/oppozitsiya-luna-lilit
- https://geocult.ru/natalnaya-karta/oppozitsiya-luna-mars
- https://geocult.ru/natalnaya-karta/oppozitsiya-luna-merkuriy
- https://geocult.ru/natalnaya-karta/oppozitsiya-luna-ms
- https://geocult.ru/natalnaya-karta/oppozitsiya-luna-neptun
- https://geocult.ru/natalnaya-karta/oppozitsiya-luna-pluton
- https://geocult.ru/natalnaya-karta/oppozitsiya-luna-saturn
- https://geocult.ru/natalnaya-karta/oppozitsiya-luna-uran
- https://geocult.ru/natalnaya-karta/oppozitsiya-luna-venera
- https://geocult.ru/natalnaya-karta/oppozitsiya-luna-yupiter
- https://geocult.ru/natalnaya-karta/oppozitsiya-mars-astsendent
- https://geocult.ru/natalnaya-karta/oppozitsiya-mars-lilit
- https://geocult.ru/natalnaya-karta/oppozitsiya-mars-ms
- https://geocult.ru/natalnaya-karta/oppozitsiya-mars-neptun
- https://geocult.ru/natalnaya-karta/oppozitsiya-mars-pluton
- https://geocult.ru/natalnaya-karta/oppozitsiya-mars-saturn
- https://geocult.ru/natalnaya-karta/oppozitsiya-mars-uran
- https://geocult.ru/natalnaya-karta/oppozitsiya-mars-yupiter
- https://geocult.ru/natalnaya-karta/oppozitsiya-merkuriy-astsendent
- https://geocult.ru/natalnaya-karta/oppozitsiya-merkuriy-lilit
- https://geocult.ru/natalnaya-karta/oppozitsiya-merkuriy-mars
- https://geocult.ru/natalnaya-karta/oppozitsiya-merkuriy-ms
- https://geocult.ru/natalnaya-karta/oppozitsiya-merkuriy-neptun
- https://geocult.ru/natalnaya-karta/oppozitsiya-merkuriy-pluton
- https://geocult.ru/natalnaya-karta/oppozitsiya-merkuriy-saturn
- https://geocult.ru/natalnaya-karta/oppozitsiya-merkuriy-uran
- https://geocult.ru/natalnaya-karta/oppozitsiya-merkuriy-yupiter
- https://geocult.ru/natalnaya-karta/oppozitsiya-neptun-astsendent
- https://geocult.ru/natalnaya-karta/oppozitsiya-neptun-lilit
- https://geocult.ru/natalnaya-karta/oppozitsiya-neptun-ms
- https://geocult.ru/natalnaya-karta/oppozitsiya-neptun-pluton
- https://geocult.ru/natalnaya-karta/oppozitsiya-pluton-astsendent
- https://geocult.ru/natalnaya-karta/oppozitsiya-pluton-lilit
- https://geocult.ru/natalnaya-karta/oppozitsiya-pluton-ms
- https://geocult.ru/natalnaya-karta/oppozitsiya-saturn-astsendent
- https://geocult.ru/natalnaya-karta/oppozitsiya-saturn-lilit
- https://geocult.ru/natalnaya-karta/oppozitsiya-saturn-ms
- https://geocult.ru/natalnaya-karta/oppozitsiya-saturn-neptun
- https://geocult.ru/natalnaya-karta/oppozitsiya-saturn-pluton
- https://geocult.ru/natalnaya-karta/oppozitsiya-saturn-uran
- https://geocult.ru/natalnaya-karta/oppozitsiya-solntse-astsendent
- https://geocult.ru/natalnaya-karta/oppozitsiya-solntse-lilit
- https://geocult.ru/natalnaya-karta/oppozitsiya-solntse-luna
- https://geocult.ru/natalnaya-karta/oppozitsiya-solntse-mars
- https://geocult.ru/natalnaya-karta/oppozitsiya-solntse-ms
- https://geocult.ru/natalnaya-karta/oppozitsiya-solntse-neptun
- https://geocult.ru/natalnaya-karta/oppozitsiya-solntse-pluton
- https://geocult.ru/natalnaya-karta/oppozitsiya-solntse-saturn
- https://geocult.ru/natalnaya-karta/oppozitsiya-solntse-uran
- https://geocult.ru/natalnaya-karta/oppozitsiya-solntse-yupiter
- https://geocult.ru/natalnaya-karta/oppozitsiya-uran-astsendent
- https://geocult.ru/natalnaya-karta/oppozitsiya-uran-lilit
- https://geocult.ru/natalnaya-karta/oppozitsiya-uran-ms
- https://geocult.ru/natalnaya-karta/oppozitsiya-uran-neptun
- https://geocult.ru/natalnaya-karta/oppozitsiya-uran-pluton
- https://geocult.ru/natalnaya-karta/oppozitsiya-venera-astsendent
- https://geocult.ru/natalnaya-karta/oppozitsiya-venera-lilit
- https://geocult.ru/natalnaya-karta/oppozitsiya-venera-mars
- https://geocult.ru/natalnaya-karta/oppozitsiya-venera-ms
- https://geocult.ru/natalnaya-karta/oppozitsiya-venera-neptun
- https://geocult.ru/natalnaya-karta/oppozitsiya-venera-pluton
- https://geocult.ru/natalnaya-karta/oppozitsiya-venera-saturn
- https://geocult.ru/natalnaya-karta/oppozitsiya-venera-uran
- https://geocult.ru/natalnaya-karta/oppozitsiya-venera-yupiter
- https://geocult.ru/natalnaya-karta/oppozitsiya-voshodyashhiy-nishodyashhiy-uzel-astsendent
- https://geocult.ru/natalnaya-karta/oppozitsiya-voshodyashhiy-nishodyashhiy-uzel-hiron
- https://geocult.ru/natalnaya-karta/oppozitsiya-voshodyashhiy-nishodyashhiy-uzel-lilit
- https://geocult.ru/natalnaya-karta/oppozitsiya-voshodyashhiy-nishodyashhiy-uzel-luna
- https://geocult.ru/natalnaya-karta/oppozitsiya-voshodyashhiy-nishodyashhiy-uzel-mars
- https://geocult.ru/natalnaya-karta/oppozitsiya-voshodyashhiy-nishodyashhiy-uzel-merkuriy
- https://geocult.ru/natalnaya-karta/oppozitsiya-voshodyashhiy-nishodyashhiy-uzel-ms
- https://geocult.ru/natalnaya-karta/oppozitsiya-voshodyashhiy-nishodyashhiy-uzel-neptun
- https://geocult.ru/natalnaya-karta/oppozitsiya-voshodyashhiy-nishodyashhiy-uzel-pluton
- https://geocult.ru/natalnaya-karta/oppozitsiya-voshodyashhiy-nishodyashhiy-uzel-saturn
- https://geocult.ru/natalnaya-karta/oppozitsiya-voshodyashhiy-nishodyashhiy-uzel-selena
- https://geocult.ru/natalnaya-karta/oppozitsiya-voshodyashhiy-nishodyashhiy-uzel-solntse
- https://geocult.ru/natalnaya-karta/oppozitsiya-voshodyashhiy-nishodyashhiy-uzel-uran
- https://geocult.ru/natalnaya-karta/oppozitsiya-voshodyashhiy-nishodyashhiy-uzel-venera
- https://geocult.ru/natalnaya-karta/oppozitsiya-voshodyashhiy-nishodyashhiy-uzel-yupiter
- https://geocult.ru/natalnaya-karta/oppozitsiya-yupiter-astsendent
- https://geocult.ru/natalnaya-karta/oppozitsiya-yupiter-lilit
- https://geocult.ru/natalnaya-karta/oppozitsiya-yupiter-ms
- https://geocult.ru/natalnaya-karta/oppozitsiya-yupiter-neptun
- https://geocult.ru/natalnaya-karta/oppozitsiya-yupiter-pluton
- https://geocult.ru/natalnaya-karta/oppozitsiya-yupiter-saturn
- https://geocult.ru/natalnaya-karta/oppozitsiya-yupiter-uran

**kvikons**
- https://geocult.ru/natalnaya-karta/kvikons-luna-astsendent-ya-v-domike
- https://geocult.ru/natalnaya-karta/kvikons-luna-hiron
- https://geocult.ru/natalnaya-karta/kvikons-luna-mars
- https://geocult.ru/natalnaya-karta/kvikons-luna-merkuriy
- https://geocult.ru/natalnaya-karta/kvikons-luna-neptun
- https://geocult.ru/natalnaya-karta/kvikons-luna-pluton
- https://geocult.ru/natalnaya-karta/kvikons-luna-saturn
- https://geocult.ru/natalnaya-karta/kvikons-luna-uran
- https://geocult.ru/natalnaya-karta/kvikons-luna-venera
- https://geocult.ru/natalnaya-karta/kvikons-luna-yupiter
- https://geocult.ru/natalnaya-karta/kvikons-mars-astsendent
- https://geocult.ru/natalnaya-karta/kvikons-mars-hiron
- https://geocult.ru/natalnaya-karta/kvikons-mars-neptun
- https://geocult.ru/natalnaya-karta/kvikons-mars-pluton
- https://geocult.ru/natalnaya-karta/kvikons-mars-saturn
- https://geocult.ru/natalnaya-karta/kvikons-mars-uran
- https://geocult.ru/natalnaya-karta/kvikons-mars-yupiter
- https://geocult.ru/natalnaya-karta/kvikons-merkuriy
- https://geocult.ru/natalnaya-karta/kvikons-merkuriy-astsendent
- https://geocult.ru/natalnaya-karta/kvikons-merkuriy-hiron
- https://geocult.ru/natalnaya-karta/kvikons-merkuriy-mars
- https://geocult.ru/natalnaya-karta/kvikons-merkuriy-neptun
- https://geocult.ru/natalnaya-karta/kvikons-merkuriy-saturn
- https://geocult.ru/natalnaya-karta/kvikons-merkuriy-uran
- https://geocult.ru/natalnaya-karta/kvikons-merkuriy-yupiter
- https://geocult.ru/natalnaya-karta/kvikons-neptun-astsendent
- https://geocult.ru/natalnaya-karta/kvikons-neptun-hiron
- https://geocult.ru/natalnaya-karta/kvikons-neptun-pluton
- https://geocult.ru/natalnaya-karta/kvikons-pluton-astsendent
- https://geocult.ru/natalnaya-karta/kvikons-pluton-hiron
- https://geocult.ru/natalnaya-karta/kvikons-saturn-astsendent
- https://geocult.ru/natalnaya-karta/kvikons-saturn-hiron
- https://geocult.ru/natalnaya-karta/kvikons-saturn-neptun
- https://geocult.ru/natalnaya-karta/kvikons-saturn-pluton
- https://geocult.ru/natalnaya-karta/kvikons-saturn-uran
- https://geocult.ru/natalnaya-karta/kvikons-solntse-astsendent
- https://geocult.ru/natalnaya-karta/kvikons-solntse-hiron
- https://geocult.ru/natalnaya-karta/kvikons-solntse-luna
- https://geocult.ru/natalnaya-karta/kvikons-solntse-mars
- https://geocult.ru/natalnaya-karta/kvikons-solntse-ms-meridian
- https://geocult.ru/natalnaya-karta/kvikons-solntse-neptun
- https://geocult.ru/natalnaya-karta/kvikons-solntse-pluton
- https://geocult.ru/natalnaya-karta/kvikons-solntse-saturn
- https://geocult.ru/natalnaya-karta/kvikons-solntse-uran
- https://geocult.ru/natalnaya-karta/kvikons-solntse-yupiter
- https://geocult.ru/natalnaya-karta/kvikons-uran-astsendent
- https://geocult.ru/natalnaya-karta/kvikons-uran-hiron
- https://geocult.ru/natalnaya-karta/kvikons-uran-neptun
- https://geocult.ru/natalnaya-karta/kvikons-uran-pluton
- https://geocult.ru/natalnaya-karta/kvikons-venera-astsendent
- https://geocult.ru/natalnaya-karta/kvikons-venera-hiron
- https://geocult.ru/natalnaya-karta/kvikons-venera-mars
- https://geocult.ru/natalnaya-karta/kvikons-venera-neptun
- https://geocult.ru/natalnaya-karta/kvikons-venera-pluton
- https://geocult.ru/natalnaya-karta/kvikons-venera-saturn
- https://geocult.ru/natalnaya-karta/kvikons-venera-uran
- https://geocult.ru/natalnaya-karta/kvikons-venera-yupiter
- https://geocult.ru/natalnaya-karta/kvikons-yupiter-astsendent
- https://geocult.ru/natalnaya-karta/kvikons-yupiter-hiron
- https://geocult.ru/natalnaya-karta/kvikons-yupiter-neptun
- https://geocult.ru/natalnaya-karta/kvikons-yupiter-pluton
- https://geocult.ru/natalnaya-karta/kvikons-yupiter-saturn
- https://geocult.ru/natalnaya-karta/kvikons-yupiter-uran

### 4.5. Прочее полезное
- Неподвижные звёзды: ~243 страниц (шаблон `<звезда>-v-natalnoy-karte`).
- Проработка планет: https://geocult.ru/natalnaya-karta/prorabotka-<planet>-v-natalnoy-karte (solntsa, lunyi, merkuriya, veneryi, marsa, yupitera, saturna, urana, neptuna, plutona, lilit).
- Камни: https://geocult.ru/kamni-talismanyi/kamni-po-natalnoy-karte, /kamni-znakov-zodiaka, /obzor-mineralov, /kamni-<знак> (12 шт.)
- Планетарные часы: https://geocult.ru/kalkulyator-planetarnyih-chasov

