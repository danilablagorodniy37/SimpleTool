"""What changed in each version, in the three languages. After an update SimpleTool shows the notes of every
version newer than the one that ran before, once; Help → What's new shows them again.

CHANGELOG.md has the full list for GitHub; these are the few lines a user wants to know.
"""
from updates import parse_version

NOTES = {
    "0.17": {
        "en": [
            "Packages: a new page that finds the components your programs and games need and this PC lacks (Visual "
            "C++, .NET, DirectX, OpenAL, PhysX) and installs them, updates installed programs through winget, "
            "starting with the versions that have known vulnerabilities, and shows the updates and drivers waiting "
            "in Windows Update.",
            "Disk space: a new page that shows what takes the space on each drive, what can be cleared and how to do "
            "it properly. SimpleTool itself deletes nothing there.",
            "Troubleshooting has seven new checks: missing components, vulnerable programs, versions without "
            "support, Resizable BAR, GPU scheduling, a network card speed set by hand, and environment variables.",
            "The terms of use have changed: they now cover installing components and updates. Please read them "
            "again.",
        ],
        "ru": [
            "«Пакеты»: новая страница, которая находит компоненты, нужные вашим программам и играм, но не "
            "установленные на этом ПК (Visual C++, .NET, DirectX, OpenAL, PhysX), и ставит их, обновляет "
            "установленные программы через winget, начиная с версий с известными уязвимостями, и показывает "
            "обновления и драйверы, которые ждут в Центре обновления.",
            "«Место на диске»: новая страница, которая показывает, что занимает место на каждом диске, что можно "
            "очистить и как сделать это правильно. Сам SimpleTool там ничего не удаляет.",
            "В «Поиске проблем» семь новых проверок: недостающие компоненты, уязвимые программы, версии без "
            "поддержки, Resizable BAR, планирование графического процессора, заданная вручную скорость сетевой карты "
            "и переменные среды.",
            "Пользовательское соглашение изменилось: теперь в нём есть установка компонентов и обновлений. "
            "Прочитайте его ещё раз.",
        ],
        "uk": [
            "«Пакети»: нова сторінка, яка знаходить компоненти, потрібні вашим програмам та іграм, але не "
            "встановлені на цьому ПК (Visual C++, .NET, DirectX, OpenAL, PhysX), і ставить їх, оновлює встановлені "
            "програми через winget, починаючи з версій із відомими вразливостями, і показує оновлення й драйвери, що "
            "чекають у Центрі оновлення.",
            "«Місце на диску»: нова сторінка, яка показує, що займає місце на кожному диску, що можна очистити і як "
            "зробити це правильно. Сам SimpleTool там нічого не видаляє.",
            "У «Пошуку проблем» сім нових перевірок: компоненти, яких бракує, вразливі програми, версії без "
            "підтримки, Resizable BAR, планування графічного процесора, задана вручну швидкість мережевої карти та "
            "змінні середовища.",
            "Угода користувача змінилася: тепер у ній є встановлення компонентів і оновлень. Прочитайте її ще раз.",
        ],
    },
    "0.16.1": {
        "en": [
            "A revision of the whole program: dozens of mistakes found and fixed.",
            "Troubleshooting is more accurate: it no longer reports harmless things such as a hard disk waking up, a "
            "laptop on battery or a network that blocks pings, says so when something could not be read, and notices "
            "more real problems.",
            "Removing programs is safer and does not wait for a browser the uninstaller opened. Backups survive when "
            "another program holds the file.",
            "Ctrl+A, Ctrl+F and the clipboard shortcuts work with the Russian and Ukrainian keyboard layouts.",
        ],
        "ru": [
            "Ревизия всей программы: найдены и исправлены десятки ошибок.",
            "«Поиск проблем» стал точнее: не сообщает о безобидном, вроде просыпающегося жёсткого диска, ноутбука от "
            "батареи или сети, которая блокирует пинг, говорит, если что-то не удалось прочитать, и замечает больше "
            "настоящих проблем.",
            "Удаление программ безопаснее и не ждёт браузер, который открыл деинсталлятор. Резервные копии не "
            "пострадают, если файл занят другой программой.",
            "Ctrl+A, Ctrl+F и клавиши буфера обмена работают и в русской раскладке.",
        ],
        "uk": [
            "Ревізія всієї програми: знайдено й виправлено десятки помилок.",
            "«Пошук проблем» став точнішим: не повідомляє про безпечне, як-от жорсткий диск, що прокидається, ноутбук "
            "від батареї чи мережу, яка блокує пінг, каже, якщо щось не вдалося прочитати, і помічає більше справжніх "
            "проблем.",
            "Видалення програм безпечніше й не чекає на браузер, який відкрив деінсталятор. Резервні копії не "
            "постраждають, якщо файл зайнятий іншою програмою.",
            "Ctrl+A, Ctrl+F і клавіші буфера обміну працюють і в українській розкладці.",
        ],
    },
    "0.16": {
        "en": [
            "Troubleshooting now ends with live tests, so the check takes about two minutes: half a "
            "minute of watching the PC (pauses of the whole system, drives answering late, memory running out, the "
            "processor and the graphics card at their limits, programs that stop responding and what they wait for), "
            "a minute of full processor load to see whether it is held back by heat or power, the drive's real read "
            "speed, and the connection to the router and the internet.",
            "Run the check during a game or right when the PC slows down: what happens meanwhile goes into the "
            "findings. The window stays usable while it runs.",
        ],
        "ru": [
            "«Поиск проблем» теперь заканчивается живыми тестами, поэтому проверка занимает около двух минут: полминуты наблюдения за компьютером (паузы всей системы, диски, отвечающие с опозданием, "
            "нехватка памяти, процессор и видеокарта на пределе, программы, которые перестают отвечать, и чего они "
            "ждут), минута полной нагрузки на процессор, чтобы увидеть, не сдерживают ли его нагрев или питание, "
            "настоящая скорость чтения диска и связь с роутером и интернетом.",
            "Запускайте проверку во время игры или сразу, когда компьютер тормозит: всё, что происходит в это "
            "время, попадёт в находки. Окном можно пользоваться, пока она идёт.",
        ],
        "uk": [
            "«Пошук проблем» тепер закінчується живими тестами, тож перевірка триває близько двох хвилин: півхвилини спостереження за комп’ютером (паузи всієї системи, диски, що відповідають із "
            "запізненням, нестача пам’яті, процесор і відеокарта на межі, програми, які перестають відповідати, і "
            "чого вони чекають), хвилина повного навантаження на процесор, щоб побачити, чи не стримують його нагрів "
            "або живлення, справжня швидкість читання диска та з’єднання з роутером і інтернетом.",
            "Запускайте перевірку під час гри або одразу, коли комп’ютер гальмує: усе, що відбувається в цей час, "
            "потрапить у знахідки. Вікном можна користуватися, поки вона триває.",
        ],
    },
    "0.15": {
        "en": [
            "Startup: a new page with every program that starts when you sign in, what it costs at the start, and a "
            "switch to turn it off as Task Manager does. Entries that lead nowhere can be removed.",
            "Programs: Microsoft Store apps too, with their own logos, removed one at a time or several at once.",
            "Taskbar and Start: a new page with 10 tweaks, from the Start button on the left to no web results in "
            "search; System has three more. Recommended ticks the safe tweaks of a page.",
            "Search finds any tweak from the sidebar (Ctrl+F), a tweak set carries your tweaks to another PC, the "
            "overview shows what Troubleshooting found, your programs and startup at a glance, and the window is "
            "smoother.",
        ],
        "ru": [
            "«Автозагрузка»: новая страница со всеми программами, которые запускаются при входе, тем, сколько они "
            "отнимают при запуске, и переключателем, который выключает их, как Диспетчер задач. Записи, которые "
            "никуда не ведут, можно убрать.",
            "«Программы»: теперь и приложения Microsoft Store, с их логотипами, — удаляются по одному или "
            "несколько сразу.",
            "«Панель задач и Пуск»: новая страница с 10 твиками — от кнопки «Пуск» слева до поиска без результатов "
            "из интернета; в «Системе» ещё три. «Рекомендуемые» отмечают безопасные твики страницы.",
            "Поиск в боковой панели находит любой твик (Ctrl+F), набор твиков переносит ваши твики на другой ПК, "
            "обзор показывает найденные проблемы, программы и автозагрузку с первого взгляда, а окно стало "
            "плавнее.",
        ],
        "uk": [
            "«Автозавантаження»: нова сторінка з усіма програмами, які запускаються під час входу, тим, скільки вони "
            "забирають під час запуску, і перемикачем, який вимикає їх, як Диспетчер завдань. Записи, що нікуди не "
            "ведуть, можна прибрати.",
            "«Програми»: тепер і застосунки Microsoft Store, з їхніми логотипами, — видаляються по одному або "
            "кілька одразу.",
            "«Панель завдань і Пуск»: нова сторінка з 10 твіками — від кнопки «Пуск» ліворуч до пошуку без "
            "результатів з інтернету; у «Системі» ще три. «Рекомендовані» позначають безпечні твіки сторінки.",
            "Пошук у бічній панелі знаходить будь-який твік (Ctrl+F), набір твіків переносить ваші твіки на інший "
            "ПК, огляд показує знайдені проблеми, програми й автозавантаження з першого погляду, а вікно стало "
            "плавнішим.",
        ],
    },
    "0.14.1": {
        "en": [
            "The buttons for the ticked programs are now at the bottom of the window, in sight wherever the list is "
            "scrolled.",
        ],
        "ru": [
            "Кнопки для отмеченных программ теперь внизу окна и видны, как бы далеко ни был прокручен список.",
        ],
        "uk": [
            "Кнопки для позначених програм тепер унизу вікна й видні, хоч куди прокручено список.",
        ],
    },
    "0.14": {
        "en": [
            "Programs: tick several programs and uninstall them together. The uninstallers run one after another in "
            "their own window, and everything they left is shown in one list.",
            "Open file location shows a program's folder, and the list keeps its place after an uninstall.",
        ],
        "ru": [
            "«Программы»: отметьте несколько программ и удалите их разом. Деинсталляторы запускаются по очереди в "
            "отдельном окне, а всё, что они оставили, показывается одним списком.",
            "«Расположение файла» открывает папку программы, а список больше не прыгает в начало после удаления.",
        ],
        "uk": [
            "«Програми»: позначте кілька програм і видаліть їх разом. Деінсталятори запускаються по черзі в окремому "
            "вікні, а все, що вони залишили, показується одним списком.",
            "«Розташування файлу» відкриває теку програми, а список більше не стрибає на початок після видалення.",
        ],
    },
    "0.13.2": {
        "en": [
            "A new build of 0.13.1: Microsoft Defender mistakenly took the previous file for unwanted software and "
            "could remove SimpleTool while it updated itself.",
        ],
        "ru": [
            "Новая сборка 0.13.1: Microsoft Defender по ошибке принимал прежний файл за нежелательную программу и мог "
            "удалить SimpleTool во время обновления.",
        ],
        "uk": [
            "Нова збірка 0.13.1: Microsoft Defender помилково вважав попередній файл небажаною програмою й міг "
            "видалити SimpleTool під час оновлення.",
        ],
    },
    "0.13.1": {
        "en": [
            "Some context menu items have new names: Block in the firewall, Unblock in the firewall and Checksum. "
            "Menus added before keep their old names until you apply the tweak again.",
        ],
        "ru": [
            "У некоторых пунктов контекстного меню новые названия: «Заблокировать в брандмауэре», «Разблокировать в "
            "брандмауэре», «Контрольная сумма» и «Получить права владельца». Меню, добавленные раньше, сохранят "
            "старые названия, пока вы не примените твик снова.",
        ],
        "uk": [
            "Деякі пункти контекстного меню мають нові назви: «Заблокувати в брандмауері», «Розблокувати в "
            "брандмауері», «Контрольна сума» та «Отримати права власника». Меню, додані раніше, збережуть старі "
            "назви, доки ви не застосуєте твік знову.",
        ],
    },
    "0.13": {
        "en": [
            "New Programs page: every installed program with its own icon. Uninstall runs the program's own "
            "uninstaller, then SimpleTool finds the folders, registry keys, shortcuts and startup entries it left and "
            "removes the ones you tick: keys are saved to .reg files and files go to the Recycle Bin.",
            "SimpleTool also finds what programs removed without it left behind, through Windows settings or their "
            "own uninstaller.",
        ],
        "ru": [
            "Новый раздел «Программы»: все установленные программы с их собственными значками. «Удалить» запускает "
            "деинсталлятор самой программы, затем SimpleTool находит оставленные ею папки, ключи реестра, ярлыки и "
            "записи автозагрузки и удаляет отмеченные: ключи сохраняются в .reg-файлы, а файлы уходят в Корзину.",
            "SimpleTool находит и то, что оставили программы, удалённые без него: через параметры Windows или их "
            "собственный деинсталлятор.",
        ],
        "uk": [
            "Новий розділ «Програми»: усі встановлені програми з їхніми власними значками. «Видалити» запускає "
            "деінсталятор самої програми, потім SimpleTool знаходить залишені нею теки, ключі реєстру, ярлики й "
            "записи автозавантаження та видаляє позначені: ключі зберігаються в .reg-файли, а файли йдуть до Кошика.",
            "SimpleTool знаходить і те, що залишили програми, видалені без нього: через параметри Windows або їхній "
            "власний деінсталятор.",
        ],
    },
    "0.12.1": {
        "en": [
            "Troubleshooting without administrator rights is more careful: the Microsoft Defender check no longer "
            "reports on exclusions it could not read, and Drive connection no longer shows a PCIe generation it "
            "could not measure.",
        ],
        "ru": [
            "«Поиск проблем» без прав администратора стал аккуратнее: проверка Microsoft Defender больше не говорит "
            "об исключениях, которые не смогла прочитать, а «Подключение дисков» не показывает поколение PCIe, "
            "которое не удалось измерить.",
        ],
        "uk": [
            "«Пошук проблем» без прав адміністратора став обережнішим: перевірка Microsoft Defender більше не каже "
            "про виключення, які не змогла прочитати, а «Підключення дисків» не показує покоління PCIe, яке не "
            "вдалося виміряти.",
        ],
    },
    "0.12": {
        "en": [
            "Troubleshooting checks protection and recovery: threats Microsoft Defender did not remove and risky "
            "exclusions, browser settings forced by adware, added root certificates, risky accounts, the firewall, "
            "SMB1 and Remote Desktop, remote control programs scammers ask for, BitLocker and its recovery key, the "
            "recovery environment, the clock and the new Secure Boot certificates.",
        ],
        "ru": [
            "«Поиск проблем» проверяет защиту и восстановление: угрозы, которые Microsoft Defender не удалил, и "
            "опасные исключения, навязанные рекламными программами настройки браузеров, добавленные корневые "
            "сертификаты, опасные учётные записи, брандмауэр, SMB1 и удалённый рабочий стол, программы удалённого "
            "управления, о которых просят мошенники, BitLocker и ключ восстановления, среду восстановления, часы и "
            "новые сертификаты безопасной загрузки.",
        ],
        "uk": [
            "«Пошук проблем» перевіряє захист і відновлення: загрози, які Microsoft Defender не видалив, і небезпечні "
            "виключення, нав’язані рекламними програмами налаштування браузерів, додані кореневі сертифікати, "
            "небезпечні облікові записи, брандмауер, SMB1 і віддалений робочий стіл, програми віддаленого керування, "
            "про які просять шахраї, BitLocker і ключ відновлення, середовище відновлення, годинник і нові "
            "сертифікати безпечного завантаження.",
        ],
    },
    "0.11": {
        "en": [
            "Troubleshooting finds what other tweaking tools broke: programs blocked from starting (such as Windows "
            "Security), protection turned off by policies, blocked updates, removed parts of Windows such as the "
            "Store or WebView2, sleep taken away and the network settings Xbox games need.",
            "Drives report their own health, as CrystalDiskInfo reads it, and an NVMe drive in a slower slot is "
            "noticed. New checks show what slows the start of Windows down, the startup programs that cost the "
            "most, interrupts that make sound crackle and file system errors Windows found.",
        ],
        "ru": [
            "«Поиск проблем» находит, что сломали другие твикеры: программы, которым запрещён запуск (например, "
            "«Безопасность Windows»), защиту, отключённую политиками, заблокированные обновления, удалённые части "
            "Windows вроде Store или WebView2, отключённый сон и сетевые настройки, нужные играм Xbox.",
            "Диски сообщают своё состояние напрямую, как в CrystalDiskInfo, и замечается NVMe-диск в более "
            "медленном слоте. Новые проверки показывают, что замедляет запуск Windows, самые «дорогие» программы "
            "автозагрузки, прерывания, из-за которых трещит звук, и ошибки файловой системы.",
        ],
        "uk": [
            "«Пошук проблем» знаходить, що зламали інші твікери: програми, яким заборонено запуск (наприклад, "
            "«Безпека Windows»), захист, вимкнений політиками, заблоковані оновлення, видалені частини Windows на "
            "кшталт Store або WebView2, вимкнений сон і мережеві налаштування, потрібні іграм Xbox.",
            "Диски повідомляють свій стан напряму, як у CrystalDiskInfo, і помічається NVMe-диск у повільнішому "
            "слоті. Нові перевірки показують, що сповільнює запуск Windows, найбільш «дорогі» програми "
            "автозавантаження, переривання, через які тріщить звук, і помилки файлової системи.",
        ],
    },
    "0.10.3": {
        "en": [
            "Smooth circles: the ring on the tweaks tile, the scan animation and the activity indicator are drawn "
            "with antialiasing now, instead of the jagged circles Tk draws by itself.",
        ],
        "ru": [
            "Гладкие круги: кольцо на плитке твиков, анимация сканирования и индикатор активности теперь рисуются "
            "со сглаживанием вместо зубчатых кругов, которые Tk рисует сам.",
        ],
        "uk": [
            "Гладкі кола: кільце на плитці твіків, анімація сканування та індикатор активності тепер малюються зі "
            "згладжуванням замість зубчастих кіл, які Tk малює сам.",
        ],
    },
    "0.10.2": {
        "en": [
            "Colored tiles: the counters at the top of System overview and Troubleshooting are tinted in their own "
            "color, and the tweaks tile shows the share of applied tweaks as a ring in the brand gradient.",
        ],
        "ru": [
            "Цветные плитки: счётчики вверху «Обзора системы» и «Поиска проблем» подкрашены своим цветом, а плитка "
            "твиков показывает долю применённых кольцом в фирменном градиенте.",
        ],
        "uk": [
            "Кольорові плитки: лічильники вгорі «Огляду системи» та «Пошуку проблем» підфарбовані своїм кольором, а "
            "плитка твіків показує частку застосованих кільцем у фірмовому градієнті.",
        ],
    },
    "0.10.1": {
        "en": [
            "Crisper text: on Windows 11 the interface uses Segoe UI Variable Text, the system font made for small "
            "sizes; descriptions, notes and the sidebar are one step larger, and secondary text and card borders "
            "have more contrast in every theme.",
            "System overview: the card of a running service carries a blue bar along its left edge, like applied "
            "tweaks carry a teal one; a service that could not be checked carries an orange bar.",
        ],
        "ru": [
            "Чётче текст: в Windows 11 интерфейс использует Segoe UI Variable Text, системный шрифт для мелких "
            "размеров; описания, заметки и боковая панель стали на шаг крупнее, а второстепенный текст и границы "
            "карточек контрастнее во всех темах.",
            "Обзор системы: у карточки работающей службы слева синяя полоса, как бирюзовая у применённых твиков; у "
            "службы, которую не удалось проверить, — оранжевая.",
        ],
        "uk": [
            "Чіткіший текст: у Windows 11 інтерфейс використовує Segoe UI Variable Text, системний шрифт для дрібних "
            "розмірів; описи, нотатки й бічна панель стали на крок більшими, а другорядний текст і межі карток "
            "контрастніші в усіх темах.",
            "Огляд системи: у картки працюючої служби ліворуч синя смуга, як бірюзова в застосованих твіків; у "
            "служби, яку не вдалося перевірити, — помаранчева.",
        ],
    },
    "0.10": {
        "en": [
            "Pages read at a glance: every tweak page starts with “Applied: N of M” and a bar that fills up, applied "
            "tweaks get a teal bar along the left edge of their card, partly applied ones an orange bar, and "
            "troubleshooting findings a bar in the color of their severity.",
            "Turn off settings sync now also sets the Windows policy, so it works for Windows 11's “Remember my "
            "preferences” too; applied with an earlier version it shows Partly: select it and press Apply. Turn off "
            "Microsoft experiments warns that it also turns off Known Issue Rollback.",
            "Drive errors of a memory stick or phone unplugged since are a note, not a problem.",
        ],
        "ru": [
            "Страницы читаются с первого взгляда: каждая страница твиков начинается с «Применено: N из M» и полоски, "
            "которая заполняется; у применённых твиков слева от карточки бирюзовая полоса, у частично применённых — "
            "оранжевая, а у находок «Поиска проблем» — полоса цвета их серьёзности.",
            "«Отключить синхронизацию настроек» теперь задаёт и политику Windows, поэтому работает и для «Запоминать "
            "мои настройки» в Windows 11; применённый прежней версией твик показывает «Частично» — выберите его и "
            "нажмите «Применить». «Отключить эксперименты Microsoft» предупреждает, что отключает и Known Issue "
            "Rollback.",
            "Ошибки диска от флешки или телефона, которые с тех пор отключили, — заметка, а не проблема.",
        ],
        "uk": [
            "Сторінки читаються з першого погляду: кожна сторінка твіків починається із «Застосовано: N з M» і "
            "смужки, що заповнюється; у застосованих твіків ліворуч від картки бірюзова смуга, у частково "
            "застосованих — помаранчева, а в знахідок «Пошуку проблем» — смуга кольору їхньої серйозності.",
            "«Вимкнути синхронізацію налаштувань» тепер задає й політику Windows, тому працює і для «Запам’ятати мої "
            "параметри» у Windows 11; застосований попередньою версією твік показує «Частково» — виберіть його й "
            "натисніть «Застосувати». «Вимкнути експерименти Microsoft» попереджає, що вимикає й Known Issue "
            "Rollback.",
            "Помилки диска від флешки або телефона, які відтоді відключили, — нотатка, а не проблема.",
        ],
    },
    "0.9": {
        "en": [
            "Troubleshooting now sees crashes that never reach the Windows log: the crash reports Chromium browsers, "
            "Electron apps (Discord, VS Code, Teams), Steam, Epic, Riot and others keep themselves, and the live kernel "
            "dumps of drivers that hung without a blue screen.",
            "A new check names installed programs and drivers with documented problems: Nahimic, the inpoutx64 driver, "
            "Killer, cFosSpeed, an old RivaTuner next to Overwolf, unwanted “optimizers” and more. Temporary files say "
            "who litters, and program crashes list the saved dumps.",
        ],
        "ru": [
            "«Поиск проблем» видит сбои, которых нет в журнале Windows: отчёты, которые браузеры на Chromium, программы "
            "на Electron (Discord, VS Code, Teams), Steam, Epic, Riot и другие хранят сами, и живые дампы ядра от "
            "драйверов, зависших без синего экрана.",
            "Новая проверка называет установленные программы и драйверы с известными проблемами: Nahimic, драйвер "
            "inpoutx64, Killer, cFosSpeed, старый RivaTuner рядом с Overwolf, нежелательные «оптимизаторы» и другие. "
            "Временные файлы говорят, кто мусорит, а сбои программ показывают сохранённые дампы.",
        ],
        "uk": [
            "«Пошук проблем» бачить збої, яких немає в журналі Windows: звіти, які браузери на Chromium, програми на "
            "Electron (Discord, VS Code, Teams), Steam, Epic, Riot та інші зберігають самі, і живі дампи ядра від "
            "драйверів, що зависли без синього екрана.",
            "Нова перевірка називає встановлені програми й драйвери з відомими проблемами: Nahimic, драйвер inpoutx64, "
            "Killer, cFosSpeed, старий RivaTuner поруч з Overwolf, небажані «оптимізатори» та інші. Тимчасові файли "
            "кажуть, хто смітить, а збої програм показують збережені дампи.",
        ],
    },
    "0.8": {
        "en": [
            "Six new tweaks: the classic right-click menu of Windows 11 (SimpleTool restarts Explorer, so it shows at "
            "once), Copy to folder and Move to folder, no Microsoft Store in Open with, no “Learn about this picture” "
            "icon, automatic registry backups and detailed sign-in and shutdown messages.",
            "After Apply, SimpleTool says exactly what a change still needs: Explorer was restarted, sign out and back "
            "in, or restart the PC.",
        ],
        "ru": [
            "Шесть новых твиков: классическое контекстное меню Windows 11 (SimpleTool перезапускает Проводник, и оно "
            "появляется сразу), «Копировать в папку» и «Переместить в папку», без Microsoft Store в «Открыть с "
            "помощью», без значка «Подробнее об этом изображении», автоматические копии реестра и подробные сообщения "
            "при входе и выключении.",
            "После применения SimpleTool говорит точно, что ещё нужно изменению: Проводник перезапущен, выйти из "
            "системы и войти снова или перезагрузить компьютер.",
        ],
        "uk": [
            "Шість нових твіків: класичне контекстне меню Windows 11 (SimpleTool перезапускає Провідник, і воно "
            "з’являється одразу), «Копіювати до папки» та «Перемістити до папки», без Microsoft Store у «Відкрити за "
            "допомогою», без значка «Докладніше про це зображення», автоматичні копії реєстру та докладні повідомлення "
            "під час входу й вимкнення.",
            "Після застосування SimpleTool каже точно, що ще потрібно зміні: Провідник перезапущено, вийти із системи й "
            "увійти знову або перезавантажити комп’ютер.",
        ],
    },
    "0.7": {
        "en": [
            "New Troubleshooting page: almost fifty checks look for what makes the PC lag, freeze or crash — memory, "
            "the processor, drives, drivers, the graphics card, the event logs, conflicting programs and settings "
            "left behind by “optimizers”.",
            "Every finding explains what it means and how to fix it, with a button that opens the right Windows tool. "
            "The check only reads and changes nothing.",
        ],
        "ru": [
            "Новая страница «Поиск проблем»: почти пятьдесят проверок ищут, из-за чего компьютер тормозит, зависает "
            "или падает, — память, процессор, диски, драйверы, видеокарта, журналы событий, конфликтующие программы "
            "и настройки, оставленные «оптимизаторами».",
            "Каждая находка объясняет, что она значит и как это исправить, а кнопка открывает нужный инструмент "
            "Windows. Проверка только читает и ничего не меняет.",
        ],
        "uk": [
            "Нова сторінка «Пошук проблем»: майже п’ятдесят перевірок шукають, через що комп’ютер гальмує, зависає "
            "або падає, — пам’ять, процесор, диски, драйвери, відеокарта, журнали подій, конфліктні програми й "
            "налаштування, залишені «оптимізаторами».",
            "Кожна знахідка пояснює, що вона означає і як це виправити, а кнопка відкриває потрібний інструмент "
            "Windows. Перевірка лише читає й нічого не змінює.",
        ],
    },
    "0.6.4": {
        "en": [
            "Updating from inside SimpleTool now starts the new version cleanly: before, the previous version could "
            "linger in the background and its file stayed next to the new one.",
            "Restart as administrator starts SimpleTool cleanly in the same way.",
        ],
        "ru": [
            "Обновление из SimpleTool теперь запускает новую версию начисто: раньше прежняя версия могла остаться "
            "висеть в фоне, а её файл — лежать рядом с новым.",
            "«Перезапустить от имени администратора» так же запускает SimpleTool начисто.",
        ],
        "uk": [
            "Оновлення з SimpleTool тепер запускає нову версію начисто: раніше попередня версія могла залишатися у "
            "фоні, а її файл — лежати поруч із новим.",
            "«Перезапустити від імені адміністратора» так само запускає SimpleTool начисто.",
        ],
    },
    "0.6.3": {
        "en": [
            "Updates in one click: when a new version is out, SimpleTool downloads it, checks it against the "
            "published checksum and restarts into it. Settings, backups and snapshots stay where they are.",
            "Once a day at start SimpleTool quietly checks for a new version and marks Help with a dot when there is "
            "one. Help → Check for updates daily turns this off.",
            "The terms of use now describe the updates, which is why SimpleTool asked you to accept them again.",
        ],
        "ru": [
            "Обновление в один клик: когда выходит новая версия, SimpleTool сам скачивает её, сверяет с "
            "опубликованной контрольной суммой и перезапускается. Настройки, резервные копии и снимки остаются на "
            "месте.",
            "Раз в день при запуске SimpleTool тихо проверяет, вышла ли новая версия, и отмечает «Справку» точкой. "
            "Выключить: «Справка» → «Проверять обновления раз в день».",
            "Пользовательское соглашение теперь описывает обновления, поэтому SimpleTool попросил принять его заново.",
        ],
        "uk": [
            "Оновлення в один клік: коли виходить нова версія, SimpleTool сам завантажує її, звіряє з опублікованою "
            "контрольною сумою і перезапускається. Налаштування, резервні копії та знімки залишаються на місці.",
            "Раз на день під час запуску SimpleTool тихо перевіряє, чи вийшла нова версія, і позначає «Довідку» "
            "крапкою. Вимкнути: «Довідка» → «Перевіряти оновлення щодня».",
            "Угода користувача тепер описує оновлення, тому SimpleTool попросив прийняти її знову.",
        ],
    },
    "0.6.2": {
        "en": [
            "The Help button at the top of the window (before, an ⓘ icon without a name) has Check for updates, "
            "Report a problem, What's new and the terms of use.",
            "After an update SimpleTool shows what is new, like now. Help → What's new opens it again.",
            "Report a problem adds the PC's specifications to the letter (processor, graphics card, memory, "
            "Windows version) and shows them before you send it.",
        ],
        "ru": [
            "Кнопка «Справка» вверху окна (раньше — значок ⓘ без подписи): в ней «Проверить обновления», "
            "«Сообщить о проблеме», «Что нового» и пользовательское соглашение.",
            "После обновления SimpleTool показывает, что нового, — как сейчас. «Справка» → «Что нового» откроет это "
            "окно снова.",
            "«Сообщить о проблеме» добавляет в письмо характеристики компьютера (процессор, видеокарту, память, "
            "версию Windows) и показывает их до отправки.",
        ],
        "uk": [
            "Кнопка «Довідка» вгорі вікна (раніше — значок ⓘ без підпису): у ній «Перевірити оновлення», "
            "«Повідомити про проблему», «Що нового» та угода користувача.",
            "Після оновлення SimpleTool показує, що нового, — як зараз. «Довідка» → «Що нового» відкриє це вікно "
            "знову.",
            "«Повідомити про проблему» додає до листа характеристики комп’ютера (процесор, відеокарту, пам’ять, "
            "версію Windows) і показує їх до надсилання.",
        ],
    },
}


def since(seen, current):
    """[(version, notes by language)] newer than seen and not newer than current, newest first. With seen
    unknown (an update from a version that did not record itself) only the current version's notes."""
    now = parse_version(current)
    before = parse_version(seen) if seen else None
    found = []
    for version, notes in NOTES.items():
        number = parse_version(version)
        if number is None or number > now:
            continue
        if (before is None and number == now) or (before is not None and number > before):
            found.append((number, version, notes))
    return [(version, notes) for _, version, notes in sorted(found, reverse=True)]
