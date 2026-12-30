"""The terms of use in English, Russian and Ukrainian. SimpleTool asks to accept them on the first run.

Change VERSION whenever the text changes: SimpleTool then shows the terms again and asks to accept the new version.
TERMS.md in the repository root is generated from this file: python tools/terms_md.py
"""

VERSION = "2026-12-30-2"  # the second one of that day

TERMS = {
    "en": {
        "title": "Terms of use",
        "updated": "Last updated: 30 December 2026",
        "intro": "Please read these terms before you use SimpleTool. By pressing “I accept” you agree to them. If "
                 "you do not agree, press “Exit” and do not use SimpleTool.",
        "sections": [
            ("What SimpleTool is",
             "SimpleTool is a free program for Windows 10 and 11 made by blagotech (blagotech.uk). It changes Windows "
             "settings: registry values, services, scheduled tasks and the context menu; it can limit how much memory "
             "other programs use, remove installed programs and Microsoft Store apps with what they leave behind, "
             "install components and updates of other programs with Microsoft's winget, and turn the programs that "
             "start with Windows on and off. This is a beta version: it is still being tested and may contain errors."),
            ("You use it at your own risk",
             "SimpleTool is provided “as is” and “as available”, without warranty of any kind, express or implied, "
             "including any warranty that it is fit for a particular purpose, works without errors or suits your "
             "computer. You choose which changes to make, and you are responsible for that choice and its "
             "consequences."),
            ("Before you change anything",
             "Back up your important files. Before SimpleTool applies tweaks, removes a program or installs "
             "components and updates, it asks for a Windows restore point and offers to create one; if System "
             "Protection is off for the Windows drive, it turns it on for that. You may choose to continue without a "
             "restore point, and if you do, you accept that a change may leave no way back. Microsoft Store apps are "
             "removed without a restore point, because a restore point cannot bring them back; Microsoft Store can "
             "install them again. Turning a program on or off at startup needs none either: the same switch undoes "
             "it. Read the description of every tweak before you apply it, and the list of a program's leftovers "
             "before you remove them. Use SimpleTool only on a computer that you own or are allowed to change. On a "
             "work or school computer, ask your administrator first."),
            ("What can go wrong",
             "Changing system settings can make Windows, drivers or other programs behave differently or stop "
             "working, turn off features you rely on, or leave you needing to restore settings or reinstall Windows. "
             "Revert and snapshots try to put the original values back but cannot guarantee it in every case, for "
             "example after a Windows update or when another program has changed the same settings. A program whose "
             "memory is limited can slow down. A program's leftovers can include its settings and files you made with "
             "it, such as saved games or projects. Removing a Microsoft Store app deletes its data and settings for "
             "your account. Removed files and folders go to the Recycle Bin and removed registry keys are saved to a "
             "file first, but once you empty the Recycle Bin those files are gone. Components and updates are made by "
             "other companies, come from their addresses and have their own licence terms, which you accept by "
             "installing them; an update can change how a program works or need a new licence, and SimpleTool cannot "
             "bring the old version back. What SimpleTool says about vulnerable or unsupported versions and about "
             "files that can be deleted is help, not a guarantee. A program's own uninstaller is made by the "
             "program's maker, and SimpleTool does not control what it removes."),
            ("Liability",
             "To the fullest extent permitted by law, blagotech is not liable for any loss or damage that arises from "
             "using SimpleTool or being unable to use it, including loss of data, damage to Windows or other "
             "software, time your computer cannot be used, lost income and the cost of repair, data recovery or "
             "reinstalling Windows."),
            ("Your statutory rights",
             "Nothing in these terms excludes or limits liability for death or personal injury caused by negligence, "
             "for fraud, or any other liability that the law does not allow to be excluded or limited. If you use "
             "SimpleTool as a consumer, these terms do not affect your statutory rights."),
            ("Your data",
             "SimpleTool does not collect personal data. It connects to the internet for three things only. The first "
             "is updates: once a day (you can turn this off in the Help menu) and when you press “Check for updates”, "
             "it asks blagotech.uk for the number of the latest version, and when you press “Update”, it downloads the "
             "new version from SimpleTool's releases on GitHub and checks it against the published checksum before it "
             "replaces itself. The second is the connection test, which is part of every Troubleshooting check: it "
             "sends pings to your router and to the public addresses 1.1.1.1 (Cloudflare) and 8.8.8.8 (Google), tries "
             "to connect to those two if they do not answer, and looks up the address of www.microsoft.com. The third "
             "is the Packages page, only when you press its buttons: Microsoft's winget downloads its catalogue from "
             "Microsoft, compares it with your installed programs on your computer and downloads the installers you "
             "choose from their makers, and Windows Update searches for updates; Microsoft's own privacy terms apply "
             "to both. SimpleTool's own connections carry what every connection does, such as your IP address, and "
             "nothing about your computer; blagotech.uk is hosted by Cloudflare and counts update checks by date, "
             "country and "
             "network without storing IP addresses. If you write to us about a problem, the letter includes your "
             "computer's specifications, which SimpleTool shows you first, and your message and the files you attach "
             "are used only to answer you. SimpleTool's settings, backups, snapshots and the list of installed "
             "programs it last saw stay on your computer in %LOCALAPPDATA%\\SimpleTool; delete that folder to remove "
             "them."),
            ("Licence and trademarks",
             "The source code of SimpleTool is released under the MIT License, and nothing in these terms limits the "
             "rights that licence gives you. The blagotech name, the b!t mark and the logo are not covered by the "
             "MIT License."),
            ("Changes to these terms",
             "Later versions of SimpleTool may come with new terms. If the terms change, SimpleTool shows them again "
             "and asks you to accept them."),
            ("Law",
             "These terms are governed by the law of England and Wales. If you are a consumer living in Scotland or "
             "Northern Ireland, you may also bring proceedings in your local courts. If a translation of these terms "
             "differs from the English version, the English version applies."),
            ("Contact",
             "Questions about SimpleTool or these terms, and reports of problems: service@blagotech.uk."),
        ],
    },
    "ru": {
        "title": "Пользовательское соглашение",
        "updated": "Последнее обновление: 30 декабря 2026 г.",
        "intro": "Прочитайте это соглашение, прежде чем пользоваться SimpleTool. Нажимая «Принимаю», вы соглашаетесь "
                 "с его условиями. Если вы не согласны, нажмите «Выход» и не используйте SimpleTool.",
        "sections": [
            ("Что такое SimpleTool",
             "SimpleTool — бесплатная программа для Windows 10 и 11 от blagotech (blagotech.uk). Она меняет настройки "
             "Windows: параметры реестра, службы, задачи планировщика и контекстное меню, может ограничивать объём "
             "памяти, который используют другие программы, удалять установленные программы и приложения Microsoft "
             "Store вместе с тем, что они оставляют после себя, устанавливать компоненты и обновления других программ "
             "с помощью winget от Microsoft, а также включать и выключать программы, которые запускаются вместе с "
             "Windows. Это бета-версия: она ещё тестируется и может содержать ошибки."),
            ("Вы используете программу на свой страх и риск",
             "SimpleTool предоставляется «как есть» и «по мере доступности», без каких-либо гарантий, явных или "
             "подразумеваемых, в том числе гарантий того, что программа подходит для определённой цели, работает без "
             "ошибок или подходит для вашего компьютера. Вы сами выбираете, какие изменения вносить, и сами отвечаете "
             "за этот выбор и его последствия."),
            ("Прежде чем что-то менять",
             "Сделайте резервную копию важных файлов. Перед применением твиков, удалением программ и установкой "
             "компонентов и обновлений SimpleTool просит точку восстановления Windows и предлагает её создать; если "
             "защита системы для диска с Windows выключена, он для этого её включает. Вы можете продолжить без точки "
             "восстановления, и в этом случае вы принимаете, что после изменения пути назад может не быть. Приложения "
             "Microsoft Store удаляются без точки восстановления, потому что она не может их вернуть; установить их "
             "снова можно из Microsoft Store. Включение и выключение программ в автозагрузке тоже обходится без неё: "
             "тот же переключатель возвращает всё как было. Прочитайте описание каждого твика, прежде чем применять "
             "его, и список следов программы, прежде чем удалять их. Используйте SimpleTool только на компьютере, "
             "который принадлежит вам или который вам разрешено настраивать. На рабочем или учебном компьютере "
             "сначала спросите администратора."),
            ("Что может пойти не так",
             "Изменение системных настроек может привести к тому, что Windows, драйверы или другие программы начнут "
             "работать иначе или перестанут работать, отключатся нужные вам функции или придётся восстанавливать "
             "настройки либо переустанавливать Windows. «Откатить» и снимки системы стараются вернуть исходные "
             "значения, но не могут гарантировать этого в каждом случае — например, после обновления Windows или если "
             "те же настройки изменила другая программа. Программа с ограниченной памятью может работать медленнее. "
             "Среди следов программы могут быть её настройки и файлы, которые вы в ней создали, например сохранения "
             "игр или проекты. При удалении приложения Microsoft Store удаляются и его данные и настройки в вашей "
             "учётной записи. Удалённые файлы и папки попадают в Корзину, а удаляемые ключи реестра сначала "
             "сохраняются в файл, но после очистки Корзины эти файлы не вернуть. Компоненты и обновления сделаны "
             "другими компаниями, скачиваются с их адресов и имеют свои лицензионные условия, которые вы принимаете "
             "при установке; обновление может изменить работу программы или потребовать новую лицензию, и вернуть "
             "старую версию SimpleTool не может. Сведения об уязвимых и неподдерживаемых версиях и о файлах, которые "
             "можно удалить, — это помощь, а не гарантия. Деинсталлятор программы сделан её разработчиком, и "
             "SimpleTool не управляет тем, что он удаляет."),
            ("Ответственность",
             "В максимальной степени, допустимой законом, blagotech не несёт ответственности за любые убытки или "
             "ущерб, возникшие в связи с использованием SimpleTool или невозможностью его использовать, включая "
             "потерю данных, повреждение Windows или других программ, время, когда компьютером нельзя пользоваться, "
             "упущенный доход и расходы на ремонт, восстановление данных или переустановку Windows."),
            ("Ваши права по закону",
             "Ничто в этом соглашении не исключает и не ограничивает ответственность за смерть или вред здоровью, "
             "причинённые по неосторожности, за мошенничество, а также любую другую ответственность, которую закон не "
             "позволяет исключить или ограничить. Если вы используете SimpleTool как потребитель, это соглашение не "
             "затрагивает ваших прав, предусмотренных законом."),
            ("Ваши данные",
             "SimpleTool не собирает персональные данные. В интернет он обращается только в трёх случаях. Первый — "
             "обновления: раз в день (это можно выключить в меню «Справка») и когда вы нажимаете «Проверить "
             "обновления», он запрашивает у blagotech.uk номер последней версии, а когда вы нажимаете «Обновить», "
             "скачивает новую версию со страницы релизов SimpleTool на GitHub и сверяет её с опубликованной "
             "контрольной суммой, прежде чем заменить себя. Второй — тест связи, часть каждой проверки «Поиска "
             "проблем»: он отправляет пинги вашему роутеру и публичным адресам 1.1.1.1 (Cloudflare) и 8.8.8.8 "
             "(Google), пробует подключиться к этим двум, если они не отвечают, и узнаёт адрес www.microsoft.com. "
             "Третий — страница «Пакеты», и только по вашим кнопкам: winget от Microsoft скачивает у Microsoft свой "
             "каталог, сравнивает его с установленными программами на вашем компьютере и скачивает выбранные вами "
             "установщики у их разработчиков, а Центр обновления Windows ищет обновления; к ним применяются условия "
             "конфиденциальности Microsoft. Собственные соединения SimpleTool содержат то же, что и любое соединение, "
             "например ваш IP-адрес, и ничего о вашем компьютере; сайт blagotech.uk работает на Cloudflare и "
             "подсчитывает проверки обновлений по дате, стране и сети, не сохраняя IP-адреса. Если вы напишете нам о "
             "проблеме, в письме будут характеристики вашего компьютера, которые SimpleTool сначала вам показывает, а "
             "ваше письмо и приложенные файлы используются только для ответа вам. Настройки, резервные копии, снимки "
             "SimpleTool и последний увиденный им список установленных программ хранятся на вашем компьютере в папке "
             "%LOCALAPPDATA%\\SimpleTool; чтобы удалить их, удалите эту папку."),
            ("Лицензия и товарные знаки",
             "Исходный код SimpleTool распространяется по лицензии MIT, и это соглашение не ограничивает права, "
             "которые она вам даёт. Название blagotech, знак b!t и логотип лицензией MIT не охватываются."),
            ("Изменения соглашения",
             "Следующие версии SimpleTool могут выходить с новой редакцией соглашения. Если соглашение изменится, "
             "SimpleTool покажет его снова и попросит принять."),
            ("Применимое право",
             "Это соглашение регулируется правом Англии и Уэльса. Если вы потребитель и живёте в Шотландии или "
             "Северной Ирландии, вы также можете обратиться в суд по месту жительства. Если перевод соглашения "
             "расходится с английской версией, действует английская версия."),
            ("Контакты",
             "Вопросы о SimpleTool и этом соглашении, а также сообщения о проблемах: service@blagotech.uk."),
        ],
    },
    "uk": {
        "title": "Угода користувача",
        "updated": "Останнє оновлення: 30 грудня 2026 р.",
        "intro": "Прочитайте цю угоду, перш ніж користуватися SimpleTool. Натискаючи «Приймаю», ви погоджуєтеся з її "
                 "умовами. Якщо ви не згодні, натисніть «Вихід» і не використовуйте SimpleTool.",
        "sections": [
            ("Що таке SimpleTool",
             "SimpleTool — безкоштовна програма для Windows 10 і 11 від blagotech (blagotech.uk). Вона змінює "
             "налаштування Windows: параметри реєстру, служби, завдання планувальника та контекстне меню, може "
             "обмежувати обсяг пам'яті, який використовують інші програми, видаляти встановлені програми та "
             "застосунки Microsoft Store разом із тим, що вони залишають після себе, встановлювати компоненти й "
             "оновлення інших програм за допомогою winget від Microsoft, а також вмикати й вимикати програми, які "
             "запускаються разом із Windows. Це бета-версія: вона ще тестується і може містити помилки."),
            ("Ви використовуєте програму на власний ризик",
             "SimpleTool надається «як є» і «в міру доступності», без будь-яких гарантій, явних чи неявних, зокрема "
             "гарантій того, що програма придатна для певної мети, працює без помилок або підходить для вашого "
             "комп'ютера. Ви самі обираєте, які зміни вносити, і самі відповідаєте за цей вибір та його наслідки."),
            ("Перш ніж щось змінювати",
             "Зробіть резервну копію важливих файлів. Перед застосуванням твіків, видаленням програм і встановленням "
             "компонентів та оновлень SimpleTool просить точку відновлення Windows і пропонує її створити; якщо "
             "захист системи для диска з Windows вимкнено, він для цього його вмикає. Ви можете продовжити без точки "
             "відновлення, і в такому разі ви приймаєте, що після зміни шляху назад може не бути. Застосунки "
             "Microsoft Store видаляються без точки відновлення, бо вона не може їх повернути; встановити їх знову "
             "можна з Microsoft Store. Увімкнення й вимкнення програм в автозавантаженні теж обходиться без неї: той "
             "самий перемикач повертає все як було. Прочитайте опис кожного твіка, перш ніж застосовувати його, і "
             "список слідів програми, перш ніж видаляти їх. Використовуйте SimpleTool лише на комп'ютері, який "
             "належить вам або який вам дозволено налаштовувати. На робочому чи навчальному комп'ютері спершу "
             "запитайте адміністратора."),
            ("Що може піти не так",
             "Зміна системних налаштувань може призвести до того, що Windows, драйвери чи інші програми почнуть "
             "працювати інакше або перестануть працювати, вимкнуться потрібні вам функції або доведеться відновлювати "
             "налаштування чи перевстановлювати Windows. «Відкотити» та знімки системи намагаються повернути "
             "початкові значення, але не можуть гарантувати цього в кожному випадку — наприклад, після оновлення "
             "Windows або якщо ті самі налаштування змінила інша програма. Програма з обмеженою пам'яттю може "
             "працювати повільніше. Серед слідів програми можуть бути її налаштування й файли, які ви в ній створили, "
             "наприклад збереження ігор чи проєкти. Під час видалення застосунку Microsoft Store видаляються і його "
             "дані та налаштування у вашому обліковому записі. Видалені файли й теки потрапляють до Кошика, а ключі "
             "реєстру, що видаляються, спершу зберігаються у файл, але після очищення Кошика ці файли не повернути. "
             "Компоненти й оновлення зроблені іншими компаніями, завантажуються з їхніх адрес і мають свої ліцензійні "
             "умови, які ви приймаєте під час встановлення; оновлення може змінити роботу програми або потребувати "
             "нової ліцензії, і повернути стару версію SimpleTool не може. Відомості про вразливі й непідтримувані "
             "версії та про файли, які можна видалити, — це допомога, а не гарантія. Деінсталятор програми зроблений "
             "її розробником, і SimpleTool не керує тим, що він видаляє."),
            ("Відповідальність",
             "У максимальному обсязі, дозволеному законом, blagotech не несе відповідальності за будь-які збитки чи "
             "шкоду, що виникли у зв'язку з використанням SimpleTool або неможливістю його використовувати, зокрема "
             "втрату даних, пошкодження Windows чи інших програм, час, коли комп'ютером неможливо користуватися, "
             "втрачений дохід і витрати на ремонт, відновлення даних або перевстановлення Windows."),
            ("Ваші права за законом",
             "Ніщо в цій угоді не виключає і не обмежує відповідальність за смерть або шкоду здоров'ю, заподіяні "
             "через недбалість, за шахрайство, а також будь-яку іншу відповідальність, яку закон не дозволяє виключити "
             "чи обмежити. Якщо ви використовуєте SimpleTool як споживач, ця угода не зачіпає ваших прав, "
             "передбачених законом."),
            ("Ваші дані",
             "SimpleTool не збирає персональні дані. До інтернету він звертається лише у трьох випадках. Перший — "
             "оновлення: раз на день (це можна вимкнути в меню «Довідка») і коли ви натискаєте «Перевірити оновлення», "
             "він запитує в blagotech.uk номер останньої версії, а коли ви натискаєте «Оновити», завантажує нову "
             "версію зі сторінки релізів SimpleTool на GitHub і звіряє її з опублікованою контрольною сумою, перш ніж "
             "замінити себе. Другий — тест з'єднання, частина кожної перевірки «Пошуку проблем»: він надсилає пінги "
             "вашому роутеру та публічним адресам 1.1.1.1 (Cloudflare) і 8.8.8.8 (Google), пробує під'єднатися до цих "
             "двох, якщо вони не відповідають, і дізнається адресу www.microsoft.com. Третій — сторінка «Пакети», і "
             "лише за вашими кнопками: winget від Microsoft завантажує в Microsoft свій каталог, порівнює його з "
             "установленими програмами на вашому комп'ютері й завантажує вибрані вами інсталятори в їхніх розробників, "
             "а Центр оновлення Windows шукає оновлення; до них застосовуються умови конфіденційності Microsoft. "
             "Власні з'єднання SimpleTool містять те саме, що й будь-яке з'єднання, наприклад вашу IP-адресу, і нічого "
             "про ваш комп'ютер; сайт blagotech.uk працює на Cloudflare і підраховує перевірки оновлень за датою, "
             "країною та мережею, не зберігаючи IP-адреси. Якщо ви напишете нам про проблему, у листі будуть "
             "характеристики вашого комп'ютера, які SimpleTool спершу вам показує, а ваш лист і додані файли "
             "використовуються лише для відповіді вам. Налаштування, резервні копії, знімки SimpleTool і останній "
             "побачений ним список встановлених програм зберігаються на вашому комп'ютері в папці "
             "%LOCALAPPDATA%\\SimpleTool; щоб видалити їх, видаліть цю папку."),
            ("Ліцензія та торговельні марки",
             "Вихідний код SimpleTool поширюється за ліцензією MIT, і ця угода не обмежує права, які вона вам надає. "
             "Назва blagotech, знак b!t і логотип ліцензією MIT не охоплюються."),
            ("Зміни угоди",
             "Наступні версії SimpleTool можуть виходити з новою редакцією угоди. Якщо угода зміниться, SimpleTool "
             "покаже її знову й попросить прийняти."),
            ("Застосовне право",
             "Ця угода регулюється правом Англії та Уельсу. Якщо ви споживач і проживаєте в Шотландії чи Північній "
             "Ірландії, ви також можете звернутися до суду за місцем проживання. Якщо переклад угоди відрізняється "
             "від англійської версії, діє англійська версія."),
            ("Контакти",
             "Питання про SimpleTool і цю угоду, а також повідомлення про проблеми: service@blagotech.uk."),
        ],
    },
}
