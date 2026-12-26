"""English application messages and their translations."""

import re

from .locales import de, es, fr, ja, pt_br

RUSSIAN = {
    "No automatic translation match for this meaning.": (
        "Не удалось автоматически подобрать перевод этого значения."
    ),
    "Find translation": "Подобрать перевод",
    "Ctrl+T: choose or enter a translation (optional).": (
        "Ctrl+T: подобрать или ввести перевод (необязательно)."
    ),
    "Refine translation": "Уточнить перевод",
    "Choose the English meaning of the word in Cambridge.": (
        "Выберите английское значение слова в Cambridge."
    ),
    "Choose which translation matches the selected English meaning.": (
        "Выберите перевод, подходящий к выбранному английскому значению."
    ),
    "Offline dictionary": "Офлайн-словарь",
    "Technical details": "Технические подробности",
    "Operation": "Операция",
    "The service took too long to respond. Please try again.": (
        "Сервис не ответил вовремя. Попробуйте ещё раз."
    ),
    "The service is receiving too many requests. Please try again later.": (
        "Сервис получил слишком много запросов. Попробуйте позже."
    ),
    "The dictionary temporarily refused access. Please try again later.": (
        "Словарь временно ограничил доступ. Попробуйте позже."
    ),
    "Could not connect to the service. Check your internet connection and try again.": (
        "Не удалось подключиться к сервису. Проверьте интернет и попробуйте ещё раз."
    ),
    "Not enough free space. Free some space and try again.": (
        "Недостаточно свободного места. Освободите место и повторите попытку."
    ),
    "Cannot access the file or folder. Check permissions or choose another folder.": (
        "Нет доступа к файлу или папке. Проверьте права доступа или выберите другую папку."
    ),
    "The audio file is unavailable. Save the recording again.": (
        "Аудиофайл недоступен. Сохраните запись ещё раз."
    ),
    "The requested item could not be found. Check your selection and try again.": (
        "Не удалось найти выбранную запись. Проверьте выбор и повторите попытку."
    ),
    "The service is temporarily unavailable. Please try again later.": (
        "Сервис временно недоступен. Попробуйте позже."
    ),
    "The file is damaged or incomplete. Download it again.": (
        "Файл повреждён или загружен не полностью. Скачайте его заново."
    ),
    "The destination is already in use. Choose another file or folder.": (
        "Этот файл или папка уже используется. Выберите другое место сохранения."
    ),
    "Choose a translation sense before exporting.": "Перед экспортом выберите значение перевода.",
    "The offline dictionary is not installed. Install WikDict or try again online.": (
        "Офлайн-словарь не установлен. Установите WikDict или повторите попытку с интернетом."
    ),
    "Could not load the translation. Please try again.": (
        "Не удалось загрузить перевод. Попробуйте ещё раз."
    ),
    "Audio is saved, but its details could not be saved. Please try again.": (
        "Аудио сохранено, но сохранить сведения о записи не удалось. Попробуйте ещё раз."
    ),
    "Could not export the collection. Check the selected recordings and destination.": (
        "Не удалось экспортировать коллекцию. Проверьте выбранные записи и место сохранения."
    ),
    "Could not read the collection. Check the folder and try again.": (
        "Не удалось прочитать коллекцию. Проверьте папку и повторите попытку."
    ),
    "Could not play the recording. Check your audio settings and try again.": (
        "Не удалось воспроизвести запись. Проверьте настройки звука и повторите попытку."
    ),
    "Could not save settings. Check the settings folder permissions.": (
        "Не удалось сохранить настройки. Проверьте доступ к папке настроек."
    ),
    "Could not complete the operation. Please try again.": (
        "Не удалось выполнить действие. Попробуйте ещё раз."
    ),
    "Reassociate this saved entry with the explicitly selected meaning/audio.": (
        "Связать сохранённую запись с явно выбранным значением и аудио."
    ),
    "Choose a meaning and its audio:": "Выберите значение и его аудио:",
    "Meaning number (empty cancels): ": "Номер значения (пусто для отмены): ",
    "Choose a number from the list.": "Выберите номер из списка.",
    "The selected meaning/audio is no longer available. Choose again.": (
        "Выбранное значение или аудио больше недоступно. Выберите снова."
    ),
    "Find": "Найти",
    "Choose meaning": "Выбрать значение",
    "Meaning": "Значение",
    "Save meaning": "Сохранить значение",
    "Already saved": "Уже сохранено",
    "Other pronunciation": "Другое произношение",
    "Choose a meaning, listen, then save.": "Выберите значение, прослушайте и сохраните.",
    "Meaning/audio ID (empty cancels): ": "ID значения и аудио (пусто для отмены): ",
    "Select the meaning ID from --list-variants.": "Выбрать ID значения из --list-variants.",
    "Select the audio ID from --list-variants.": "Выбрать ID аудио из --list-variants.",
    "Listen without saving to the collection.": "Прослушать без сохранения в коллекцию.",
    "Anki export format (default: apkg).": "Формат экспорта Anki (по умолчанию apkg).",
    "List meaning/audio IDs without downloading.": "Показать ID значений и аудио без скачивания.",
    "Save the listed meaning/audio ID (legacy option).": (
        "Сохранить значение и аудио по ID из списка (прежний параметр)."
    ),
    "Export the collection to an Anki .apkg file (default) or TSV folder.": (
        "Экспортировать коллекцию в файл Anki .apkg (по умолчанию) или папку TSV."
    ),
    "Select a collection JSON or an unambiguous MP3; repeatable.": (
        "Выбрать JSON записи или MP3 с единственным значением; можно повторять."
    ),
    "Adopt TSV GUIDs from an Anki export made with older-version support.": (
        "Сопоставить GUID записей TSV по экспорту Anki с поддержкой старых версий."
    ),
    "Mapped {count} existing Anki notes.": "Сопоставлено существующих записей Anki: {count}.",
    "Use .apkg for a ready deck, or .tsv for a text export folder.": (
        "Укажите .apkg для готовой колоды или .tsv для папки текстового экспорта."
    ),
    "No recordings selected for export.": "Не выбраны записи для экспорта.",
    "Loading translation...": "Загрузка перевода...",
    "No translation found. Toggle off and on to retry.": (
        "Перевод не найден. Выключите и включите чекбокс, чтобы повторить запрос."
    ),
    "Show version and exit.": "Показать версию и выйти.",
    "Use plain output and the line-based interactive prompt.": (
        "Простой текстовый вывод и построчный диалог."
    ),
    "Open the terminal workspace (requires an interactive terminal).": (
        "Открыть терминальный интерфейс (нужен интерактивный терминал)."
    ),
    "--tui requires a terminal and no word argument.": (
        "Для --tui нужен интерактивный терминал без аргумента слова."
    ),
    "Search": "Поиск",
    "Help": "Справка",
    "Quit": "Выход",
    "Recording": "Запись",
    "Accent": "Вариант",
    "Autoplay": "Автовоспроизведение",
    "Apply": "Применить",
    "Cancel": "Отмена",
    "Show translation": "Показывать перевод",
    "Show Russian translation": "Показывать перевод на русский",
    "Offline dictionary: not installed.": "Офлайн-словарь: не установлен.",
    "Offline dictionary: damaged.": "Офлайн-словарь: повреждён.",
    "Offline dictionary: unavailable.": "Офлайн-словарь: недоступен.",
    "Offline dictionary: ready.": "Офлайн-словарь: установлен и готов к работе.",
    "Only Russian translation is supported. Use russian or ru.": (
        "Поддерживается только перевод на русский. Укажите russian или ru."
    ),
    "Show Russian translations (russian, ru or русский); disabled by default.": (
        "Показывать русский перевод (russian, ru или русский); по умолчанию выключен."
    ),
    "Translation language (Russian if empty)": "Язык перевода (русский, если поле пустое)",
    "Settings are saved for future launches. CLI flags override saved values.": (
        "Настройки сохраняются для следующих запусков. Параметры CLI имеют приоритет."
    ),
    "Could not save terminal settings: {error}": "Не удалось сохранить настройки TUI: {error}",
    "Replace saved audio for '{word}'?": "Заменить сохранённое аудио для «{word}»?",
    "Ready · {count} saved recordings": "Готово · сохранённых записей: {count}",
    "No matching recordings": "Подходящих записей нет",
    "Downloading '{word}' · Ctrl+C to cancel": "Скачивание «{word}» · Ctrl+C для отмены",
    "Playing '{word}'": "Воспроизведение «{word}»",
    "Cancelling after the current request...": "Отмена после завершения текущего запроса...",
    "Finishing the current operation before closing...": (
        "Завершение текущей операции перед закрытием..."
    ),
    "Keyboard shortcuts": "Горячие клавиши",
    "Unexpected error: {error}": "Непредвиденная ошибка: {error}",
    "Enter in search: download or open saved audio\n"
    "Enter in library: play selected recording\n"
    "Tab / Shift+Tab: move between controls\n"
    "Up / Down: navigate saved recordings\n"
    "Ctrl+L: focus search\nCtrl+P: play / stop selected recording\n"
    "Ctrl+R: refresh library\nCtrl+S: settings\n"
    "Ctrl+O: choose meaning\nCtrl+T: edit / choose / reset translation\n"
    "Ctrl+D: install WikDict\nCtrl+E: export to Anki\n"
    "Ctrl+C: cancel download / stop playback, or quit when idle\nCtrl+Q: quit\n"
    "F1: this help\nEsc: close a dialog": (
        "Enter в поиске: скачать или открыть сохранённое аудио\n"
        "Enter в библиотеке: прослушать выбранную запись\n"
        "Tab / Shift+Tab: переход между элементами\n"
        "Вверх / Вниз: выбор сохранённых записей\n"
        "Ctrl+L: перейти к поиску\nCtrl+P: прослушать / остановить запись\n"
        "Ctrl+R: обновить библиотеку\nCtrl+S: настройки\n"
        "Ctrl+O: выбрать значение\nCtrl+T: изменить / выбрать / сбросить перевод\n"
        "Ctrl+D: установить WikDict\nCtrl+E: экспорт в Anki\n"
        "Ctrl+C: отменить загрузку / остановить звук или выйти, если операций нет\nCtrl+Q: выйти\n"
        "F1: эта справка\nEsc: закрыть диалог"
    ),
    "Existing audio opens offline. Download again asks before replacing it.\n"
    "Phrase synthesis needs FFmpeg; Linux playback needs ffplay.": (
        "Сохранённое аудио открывается без сети. Повторная загрузка требует подтверждения.\n"
        "Для склейки нужен FFmpeg, для воспроизведения на Linux нужен ffplay."
    ),
    "Settings": "Настройки",
    "Background colour": "Цвет фона",
    "Accent colour": "Цвет акцента",
    "Restore default colours": "Вернуть стандартные цвета",
    "Close": "Закрыть",
    "Colours: {theme}": "Цвета: {theme}",
    "Changes apply immediately. System uses the palette matching your OS appearance.": (
        "Изменения применяются сразу. Системная тема использует палитру в соответствии с темой ОС."
    ),
    "Saved recordings": "Сохранённые записи",
    "No saved recordings": "Нет сохранённых записей",
    "Refresh": "Обновить",
    "Open saved": "Открыть запись",
    "Download again": "Скачать заново",
    "Opened saved recording.": "Открыта сохранённая запись.",
    "Details are unavailable for this saved recording.": (
        "Для этой сохранённой записи нет дополнительных сведений."
    ),
    "Could not read saved recordings: {error}": "Не удалось прочитать записи: {error}",
    "Audio saved. Details could not be saved: {error}": (
        "Аудио сохранено. Не удалось сохранить дополнительные сведения: {error}"
    ),
    "Replace": "Заменить",
    "Keep existing": "Оставить текущие",
    "The recording already exists:\n{files}\n\nReplace it?": (
        "Эта запись уже существует:\n{files}\n\nЗаменить её?"
    ),
    "Audio output is unavailable. Check your system sound settings.": (
        "Устройство вывода звука не найдено. Проверьте настройки звука."
    ),
    "Clear word": "Очистить слово",
    "Enter an English word or phrase without URLs or path separators.": (
        "Введите английское слово или фразу без URL и разделителей пути."
    ),
    "Unsupported dictionary.": "Неподдерживаемый словарь.",
    "The server returned an empty response or data that does not look like MP3.": (
        "Сервер вернул пустой ответ или данные, не похожие на MP3."
    ),
    "Timeout must be a positive finite number.": (
        "Тайм-аут должен быть положительным конечным числом."
    ),
    "Dictionary entry not found: {url}": "Словарная статья не найдена: {url}",
    "Request failed for {url}: {error}": "Ошибка запроса {url}: {error}",
    "No dictionary entry found for '{word}'.": "Словарная статья для «{word}» не найдена.",
    "Accent must be uk or us.": "Произношение должно быть uk или us.",
    "No {accent} pronunciation found.": "Произношение {accent} не найдено.",
    "File already exists: {path}. Use --overwrite to replace it.": (
        "Файл уже существует: {path}. Используйте --overwrite для замены."
    ),
    "Combining requires a phrase with at least two words.": (
        "Для склейки нужна фраза минимум из двух слов."
    ),
    "Install FFmpeg and add it to PATH to combine a phrase.": (
        "Для склейки фразы установите FFmpeg и добавьте его в PATH."
    ),
    "Audio player not found: afplay (macOS) or ffplay (Linux) is required.": (
        "Аудиоплеер не найден: нужен afplay (macOS) или ffplay (Linux)."
    ),
    "Could not play {path}.": "Не удалось воспроизвести {path}.",
    "{accent}: combined from individual word recordings": (
        "{accent}: склеено из произношений отдельных слов"
    ),
    "Saved: {path}": "Сохранено: {path}",
    "Playback: {error}": "Воспроизведение: {error}",
    "Translation: {error}": "Перевод: {error}",
    "Enter a word or phrase. /m: playback, /r: delete this session's files, /q: quit.": (
        "Введите слово или фразу. /m: звук, /r: удалить файлы этой сессии, /q: выход."
    ),
    "Playback enabled.": "Воспроизведение включено.",
    "Playback disabled.": "Воспроизведение выключено.",
    "Files downloaded in this session have been deleted.": "Файлы этой сессии удалены.",
    "Error: {error}": "Ошибка: {error}",
    "Download US or UK pronunciation audio from Cambridge Dictionary.": (
        "Скачивание аудио с US- или UK-произношением из Cambridge Dictionary."
    ),
    "Word or phrase; omit to start interactive mode.": (
        "Слово или фраза; без аргументов запускается диалог."
    ),
    "Pronunciation accent (default: us).": "Произношение (по умолчанию: us).",
    "Destination directory (default: downloads/ in the current directory).": (
        "Каталог сохранения (по умолчанию: downloads/ в текущем каталоге)."
    ),
    "HTTP timeout in seconds (default: 15).": "Тайм-аут HTTP в секундах (по умолчанию: 15).",
    "Play downloaded audio (enabled by default in interactive mode).": (
        "Воспроизвести аудио (в диалоге включено по умолчанию)."
    ),
    "Replace existing MP3 files.": "Заменять существующие MP3.",
    "Combine missing phrases (enabled by default in interactive mode).": (
        "Склеить отсутствующую фразу (в диалоге включено по умолчанию)."
    ),
    "Cambridge translation language, e.g. russian; disabled by default.": (
        "Язык перевода Cambridge, например russian; по умолчанию перевод выключен."
    ),
    "Interface language (default: en); does not change dictionary translations.": (
        "Язык интерфейса (по умолчанию: en); не меняет язык словарного перевода."
    ),
    "Show this help message and exit.": "Показать справку и выйти.",
    "Arguments": "Аргументы",
    "Options": "Параметры",
    "usage: ": "использование: ",
    "{prog}: error: {error}\n": "{prog}: ошибка: {error}\n",
    "Download cancelled.": "Скачивание отменено.",
    "Download and listen to English pronunciation.": (
        "Скачивайте и слушайте английское произношение."
    ),
    "Language": "Язык",
    "Appearance": "Тема",
    "System": "Системная",
    "Light": "Светлая",
    "Dark": "Тёмная",
    "Word or phrase": "Слово или фраза",
    "For example: hello or good morning": "Например: hello или good morning",
    "Pronunciation": "Произношение",
    "American (US)": "Американское (US)",
    "British (UK)": "Британское (UK)",
    "Both": "Оба варианта",
    "Save to": "Сохранить в",
    "Choose...": "Выбрать...",
    "Open folder": "Открыть папку",
    "Russian translation": "Русский перевод",
    "Combine words if the phrase has no recording": "Склеить слова, если у фразы нет записи",
    "Combining requires FFmpeg. The result is not a recording of the whole phrase.": (
        "Для склейки нужен FFmpeg. Результат не является записью цельной фразы."
    ),
    "Recording to play": "Запись для прослушивания",
    "Ready to download.": "Готово к скачиванию.",
    "Download": "Скачать",
    "Downloading...": "Скачивание...",
    "Replace recordings?": "Заменить записи?",
    "These files already exist:\n{files}\n\nReplace them?": (
        "Эти файлы уже существуют:\n{files}\n\nЗаменить их?"
    ),
    "Audio saved. Translation unavailable: {error}": "Аудио сохранено. Перевод недоступен: {error}",
    "Recording saved.": "Запись сохранена.",
    "Both recordings saved.": "Обе записи сохранены.",
    "No recording yet": "Записей пока нет",
    "Combined from individual words": "Склеено из отдельных слов",
    "Download a word or phrase to listen to it here.": (
        "Скачайте слово или фразу, чтобы прослушать произношение."
    ),
    "The recording was moved or deleted. Download it again.": (
        "Запись перемещена или удалена. Скачайте её ещё раз."
    ),
    "Stop": "Стоп",
    "Play": "Слушать",
    "Choose a download folder": "Выберите папку сохранения",
    "Could not open the folder.": "Не удалось открыть папку.",
    "Cambridge took too long to respond. Please try again.": (
        "Cambridge не ответил вовремя. Попробуйте ещё раз."
    ),
    "Cambridge could not provide the recording (HTTP {status}). Try again later.": (
        "Cambridge не смог предоставить запись (HTTP {status}). Попробуйте позже."
    ),
    "Cambridge rate limit reached. Try again in {seconds} seconds.": (
        "Cambridge ограничил частоту запросов. Повторите через {seconds} сек."
    ),
    "Cambridge rate limit reached (HTTP 429). Try again later.": (
        "Cambridge ограничил частоту запросов (HTTP 429). Повторите позже."
    ),
    "Could not connect to Cambridge. Check your internet connection and try again.": (
        "Не удалось связаться с Cambridge. Проверьте интернет-соединение и попробуйте ещё раз."
    ),
    "No recording was found for '{word}' with this pronunciation.": (
        "Для «{word}» не найдена запись с этим произношением."
    ),
    "A recording appeared in this folder. Download again to choose whether to replace it.": (
        "В этой папке появилась запись. Нажмите «Скачать» ещё раз, чтобы выбрать, заменять ли её."
    ),
    "Cannot save in this folder. Choose another folder or close apps using the file.": (
        "Не удалось сохранить запись. Выберите другую папку или закройте приложения, "
        "использующие файл."
    ),
    "Not enough free space in the selected folder.": (
        "В выбранной папке недостаточно свободного места."
    ),
}


RUSSIAN.update(
    {
        "F2: About": "F2: О приложении",
        "Ctrl+T: choose a meaning or edit the translation.": (
            "Ctrl+T: выберите значение или измените перевод."
        ),
        "Sense match with Cambridge is unverified.": (
            "Соответствие значению Cambridge не подтверждено."
        ),
        "noun": "существительное",
        "verb": "глагол",
        "adjective": "прилагательное",
        "adverb": "наречие",
        "pronoun": "местоимение",
        "preposition": "предлог",
        "conjunction": "союз",
        "determiner": "определитель",
        "interjection": "междометие",
        "exclamation": "междометие",
        "number": "числительное",
        "phrasal verb": "фразовый глагол",
        "About": "О приложении",
        "Version {version}": "Версия {version}",
        "Source code on GitHub": "Исходный код на GitHub",
        "Application code: Apache-2.0; inherited code: MIT.": (
            "Код приложения: Apache-2.0; унаследованный код: MIT."
        ),
        "Dictionary content and recordings retain their own licenses.": (
            "Словарные данные и аудиозаписи сохраняют собственные лицензии."
        ),
        "Install WikDict": ("Установить WikDict"),
        "Reinstall WikDict": "Переустановить WikDict",
        "Install the English–Russian WikDict package?": "Установить англо-русский словарь WikDict?",
        "WikDict is already installed and verified. Download it again?": (
            "WikDict уже установлен и прошёл проверку. Скачать его заново?"
        ),
        "The installed WikDict package is damaged. Download it again?": (
            "Установленный WikDict повреждён. Скачать его заново?"
        ),
        "WikDict is a free English–Russian dictionary.\n"
        "Install it for offline translations and as a fallback\n"
        "when Cambridge has no translation or is unavailable.": (
            "WikDict: бесплатный англо-русский словарь.\n"
            "Установите его для переводов без интернета\n"
            "и на случай, если в Cambridge нет перевода или он недоступен."
        ),
        "Translation": ("Перевод"),
        "Translation language": ("Язык перевода"),
        "Edit translation": ("Изменить перевод"),
        "Reset translation": ("Сбросить перевод"),
        "Choose translation sense": ("Выбрать значение перевода"),
        "Source senses": ("Значения источника"),
        "Choose another pronunciation": ("Выбрать другое произношение"),
        "Choose pronunciation": ("Выбор произношения"),
        "Export to Anki": ("Экспорт в Anki"),
        "Export": ("Экспорт"),
        "Selected recording": ("Текущая запись"),
        "Whole collection": ("Вся коллекция"),
        "Choose recordings...": "Выбрать записи...",
        "Filter by word or phrase": "Фильтр по слову или фразе",
        "Selected for export: {count}": "Выбрано для экспорта: {count}",
        "Clear selection": "Снять все отметки",
        "Card type (.apkg)": "Тип карточек (.apkg)",
        "Standard (word first)": "Обычные (сначала слово)",
        "Listening (audio only)": "Аудирование (только звук)",
        "Anki tag (optional)": "Тег Anki (необязательно)",
        "Use at most 64 characters for the Anki tag.": "Тег Anki может содержать до 64 символов.",
        "Enter one Anki tag using only English letters, digits, hyphens or underscores.": (
            "Введите один тег Anki. Допустимы английские буквы, цифры, дефисы "
            "и знаки подчёркивания."
        ),
        "Anki reserves this tag name. Choose a different tag.": (
            "Это служебное имя Anki. Выберите другой тег."
        ),
        "A selected recording or its audio is unavailable. "
        "Use {refresh} in the collection and try again.": (
            "Выбранная запись или её аудио недоступны. "
            "Нажмите «{refresh}» в коллекции и повторите экспорт."
        ),
        "Choose export parent folder": ("Выберите родительскую папку экспорта"),
        "Dictionary entry": ("Словарная запись"),
        "User": ("Пользовательский перевод"),
        "Source senses; Cambridge match unverified.": (
            "Значения источника; соответствие значению Cambridge не подтверждено."
        ),
        "No translation found.": ("Перевод не найден."),
        "Local WikDict en → ru is not installed. Use Install WikDict.": (
            "Локальный WikDict en → ru не установлен. Используйте «Установить WikDict»."
        ),
        "Local WikDict failed size / SHA-256 verification. Reinstall it.": (
            "Размер или SHA-256 WikDict не совпадает. Переустановите словарь."
        ),
        "WikDict installed.": ("WikDict установлен."),
        "WikDict installed: {path}": ("WikDict установлен: {path}"),
        "WikDict: {done} / {total} bytes": ("WikDict: {done} / {total} байт"),
        "Anki export saved: {path}": ("Экспорт Anki сохранён: {path}"),
        "Pronunciation ID (empty cancels): ": ("ID произношения (пустая строка отменяет):"),
        "List pronunciation IDs without downloading.": ("Показать ID произношений без скачивания."),
        "Download the listed pronunciation ID.": ("Скачать произношение с указанным ID."),
        "Show the verified WikDict package, size and license.": (
            "Показать проверенный пакет WikDict, размер и лицензию."
        ),
        "Install the displayed WikDict en → ru package.": (
            "Установить показанный пакет WikDict en → ru."
        ),
        "Local WikDict package directory.": ("Папка локального пакета WikDict."),
        "Export the collection to an Anki TSV folder.": (
            "Экспортировать коллекцию в папку Anki TSV."
        ),
        "Select a saved MP3 for translation or export; repeatable.": (
            "Выбрать сохранённый MP3 для перевода или экспорта; можно повторять."
        ),
        "Translate selected saved recordings without downloading audio.": (
            "Перевести выбранные записи без скачивания аудио."
        ),
        "Use only cached translations and installed WikDict.": (
            "Использовать только кэш переводов и установленный WikDict."
        ),
        "Set a personal translation for the selected sense and language.": (
            "Сохранить свой перевод выбранного значения на указанном языке."
        ),
        "Remove the personal translation for the selected sense and language.": (
            "Удалить свой перевод выбранного значения на указанном языке."
        ),
        "Select a source sense by its displayed translation ID.": (
            "Выбрать значение источника по показанному ID перевода."
        ),
    }
)


RUSSIAN[
    "Any keyboard layout: F3 search; F4 play / stop; F5 refresh; "
    "F6 settings; F7 export; F8 translation; F9 WikDict; "
    "F10 meaning; F11 cancel; F12 quit. "
    "Ctrl shortcuts also accept Russian and Ukrainian key positions."
] = (
    "При любой раскладке: F3 поиск; F4 прослушать / остановить; F5 обновить; "
    "F6 настройки; F7 экспорт; F8 перевод; F9 WikDict; "
    "F10 значение; F11 отмена; F12 выход. "
    "Ctrl-сочетания также работают с русскими и украинскими буквами на тех же клавишах."
)


RUSSIAN.update(
    {
        "Back up / transfer collection": "Резервная копия / перенос коллекции",
        "Collection transfer": "Перенос коллекции",
        "Export collection bundle": "Экспорт коллекции в файл",
        "Import collection bundle": "Импорт коллекции из файла",
        "Collection bundle saved: {path}": "Коллекция сохранена: {path}",
        "Collection imported. Backup: {path}": "Коллекция импортирована. Резервная копия: {path}",
        "Collection transfer: {error}": "Перенос коллекции: {error}",
        "Wait for the current operation or cancel it first.": (
            "Дождитесь текущей операции или отмените её."
        ),
        "Current personal data:": "Текущие личные данные:",
        "Incoming personal data:": "Входящие личные данные:",
        "Keep current": "Оставить текущие",
        "Use incoming": "Принять входящие",
        "Import conflict": "Конфликт импорта",
        "Import preview": "Предварительный импорт",
        (
            "New: {added}; unchanged: {unchanged}; conflicts: {conflicts}. "
            "Previous data will be backed up before replacement."
        ): (
            "Новых: {added}; без изменений: {unchanged}; конфликтов: {conflicts}. "
            "Перед заменой будет сохранена резервная копия прежних данных."
        ),
        "Export a checksummed collection bundle.": "Экспорт коллекции с контрольными суммами.",
        (
            "Allow --export-collection to replace an existing file (kept until the new "
            "bundle is complete)."
        ): (
            "Разрешить --export-collection заменить существующий файл "
            "(прежний сохраняется до готовности нового архива)."
        ),
        "File already exists: {path}. Use --replace-bundle to replace it.": (
            "Файл уже существует: {path}. Используйте --replace-bundle для замены."
        ),
        "File already exists: {path}. It was not replaced.": (
            "Файл уже существует: {path}. Он не был заменён."
        ),
        "Replace backup?": "Заменить резервную копию?",
        (
            "The backup file already exists:\n{path}\n\nReplace it? "
            "The current file is kept until the new backup is complete."
        ): (
            "Файл резервной копии уже существует:\n{path}\n\nЗаменить его? "
            "Текущий файл сохраняется до готовности новой копии."
        ),
        "Preview a collection bundle import.": "Предварительный просмотр импорта коллекции.",
        "Apply the displayed collection import.": "Применить показанный импорт коллекции.",
        "Resolve an import conflict: existing or incoming.": (
            "Решить конфликт импорта: existing или incoming."
        ),
    }
)


RUSSIAN.update({"Export: {error}": "Экспорт: {error}", "OK": "ОК", "Action": "Действие"})
# Desktop batch word lists.
RUSSIAN.update(
    {
        "Collection": "Коллекция",
        "Add a word list": ("Добавить список слов"),
        "Word list...": ("Список слов..."),
        "Search several words, choose meanings, then save them together.": (
            "Найти несколько слов, выбрать значения и сохранить их вместе."
        ),
        "Words and phrases, one per line": ("Слова и словосочетания, по одному на строку"),
        "For example:\nhello\nlead\ngood morning": ("Например:\nhello\nlead\ngood morning"),
        "Paste words or phrases, one per line, then search.": (
            "Вставьте слова или словосочетания по одному на строку и запустите поиск."
        ),
        "Queries: {count}": ("Запросов: {count}"),
        "Repeated lines merged: {items}": ("Повторы объединены: {items}"),
        "Invalid lines (fix or remove them): {items}": (
            "Недопустимые строки (исправьте или удалите): {items}"
        ),
        (
            "The list has {count} different queries; the limit is {limit}. "
            "Split it into smaller lists."
        ): "В списке {count} разных запросов, предел: {limit}. Разделите его на несколько списков.",
        "Search results": ("Результаты поиска"),
        "Choose meanings to save": ("Выберите значения для сохранения"),
        "Selected for saving": ("Выбрано для сохранения"),
        "Selected for saving: {count}": ("Выбрано для сохранения: {count}"),
        "Waiting": ("Ожидает"),
        "Searching...": ("Поиск..."),
        "No result": ("Нет результата"),
        "Search failed: {error}": ("Поиск не удался: {error}"),
        "No recording for the selected pronunciation": ("Нет записи для выбранного произношения"),
        "Choose a pronunciation": ("Выберите произношение"),
        "Choose a pronunciation for each selected meaning.": (
            "Выберите произношение для каждого выбранного значения."
        ),
        "Found · selected: {count}": ("Найдено · выбрано: {count}"),
        "Choose meanings: {count}": ("Выберите значения: {count}"),
        "saved: {count}": ("сохранено: {count}"),
        "already in collection: {count}": ("уже в коллекции: {count}"),
        "failed: {count}": ("ошибок: {count}"),
        "Already saved: {accents}": ("Уже сохранено: {accents}"),
        "{accent}: not available": ("{accent}: нет записи"),
        "{accent}: saved": ("{accent}: сохранено"),
        "{accent}: failed": ("{accent}: не сохранено"),
        "Saving failed: {error}": ("Не удалось сохранить: {error}"),
        "Retry search ({count})": ("Повторить поиск ({count})"),
        "Retry saving ({count})": ("Повторить сохранение ({count})"),
        "Save {count} recordings": ("Сохранить записи: {count}"),
        "Retry search: {items}": ("Повторный поиск: {items}"),
        "Retry saving: {items}": ("Повторное сохранение: {items}"),
        "Completed searches and saved recordings are not repeated.": (
            "Завершённые поиски и сохранённые записи не повторяются."
        ),
        (
            "Saved: {saved} · already in collection: {existing} · skipped queries: {skipped} · "
            "failed: {failed}"
        ): (
            "Сохранено: {saved} · уже в коллекции: {existing} · пропущено запросов: {skipped} · "
            "ошибок: {failed}"
        ),
        "Audio saved; translation unavailable for {count} recordings.": (
            "Аудио сохранено; перевод недоступен для записей: {count}."
        ),
        "Searching {done} of {total}...": ("Поиск {done} из {total}..."),
        "Saving {done} of {total}...": ("Сохранение {done} из {total}..."),
        "Stopping after the current request...": ("Остановка после текущего запроса..."),
        "Stopping after the current request. The window closes then.": (
            "Остановка после текущего запроса. Затем окно закроется."
        ),
        "Cancelled. Finished results are kept.": ("Отменено. Готовые результаты сохранены."),
        "Search finished with errors: {count}. Retry is available.": (
            "Поиск завершён, ошибок: {count}. Можно повторить."
        ),
        "Search finished. Choose meanings, listen, then save.": (
            "Поиск завершён. Выберите значения, прослушайте и сохраните."
        ),
        "Saving finished with errors: {count}. Retry is available.": (
            "Сохранение завершено, ошибок: {count}. Можно повторить."
        ),
        "Saving finished.": ("Сохранение завершено."),
    }
)

RUSSIAN.update(
    {
        "Choose two different note fields.": "Выберите два разных поля заметки.",
        "Audio field already filled": "Аудиополе уже заполнено",
        "Invalid Anki export header.": "Неверный заголовок экспорта Anki.",
        "Invalid UTF-8 or TSV near line {line}.": "Ошибка UTF-8 или TSV около строки {line}.",
        "The Anki export has no notes.": "В экспорте Anki нет заметок.",
        "Cannot determine the note fields from this Anki export.": (
            "Не удалось определить поля заметок по экспорту Anki."
        ),
        "Export notes of a single type from Anki.": "Экспортируйте из Anki заметки одного типа.",
        "Expected {count} columns": "Ожидается столбцов: {count}",
        "Invalid GUID": "Неверный GUID",
        "Duplicate GUID": "Повторяющийся GUID",
        "Export Notes in Plain Text with unique identifiers (GUIDs).": (
            "Выберите «Заметки в текстовом файле» и включите уникальные идентификаторы (GUID)."
        ),
        "Export from Anki with HTML and media references included.": (
            "Включите HTML и ссылки на медиа при экспорте из Anki."
        ),
        "Add audio to Anki notes": "Добавление аудио в заметки Anki",
        "Field {number}": "Поле {number}",
        "Audio field": "Аудиополе",
        "Line": "Строка",
        "Status": "Статус",
        "Note fields": "Поля заметки",
        "Skipped: {reason}": "Пропуск: {reason}",
        "Will update": "Будет обновлена",
        "Skip this note": "Пропустить заметку",
        "Will update: {ready} · excluded from export: {skipped}": (
            "Будут обновлены: {ready} · пропущено: {skipped}"
        ),
        "See IMPORT.txt to copy the MP3s and update your notes in Anki.": (
            "Как скопировать MP3 и обновить заметки в Anki, описано в IMPORT.txt."
        ),
        "Update Anki notes...": "Обновить заметки Anki...",
        "Open an Anki text export": "Открыть текстовый экспорт Anki",
    }
)

# Language codes are BCP 47 tags; each catalogue maps the English message to its translation.
LANGUAGES = {
    "en": "English",
    "ru": "Русский",
    "es": "Español",
    "de": "Deutsch",
    "fr": "Français",
    "ja": "日本語",
    "pt-BR": "Português (Brasil)",
}
CATALOGS = {
    "ru": RUSSIAN,
    "es": es.MESSAGES,
    "de": de.MESSAGES,
    "fr": fr.MESSAGES,
    "ja": ja.MESSAGES,
    "pt-BR": pt_br.MESSAGES,
}
_BY_FOLDED_CODE = {code.casefold(): code for code in LANGUAGES}


def language_code(value: str) -> str:
    """Return the canonical code for a case-insensitive user-supplied language."""
    try:
        return _BY_FOLDED_CODE[value.strip().casefold()]
    except KeyError:
        raise ValueError(f"Unsupported language: {value}") from None


def translate(message: str, language: str = "en", **values) -> str:
    message = CATALOGS.get(language, {}).get(message, message)
    return message.format(**values)


_PATTERNS = None
_PLACEHOLDER = re.compile(r"\{\w+\}")
_MAX_TEXT = 4000  # longer diagnostics are classified by their beginning


def english_text(text: str) -> str:
    """English sources whose translations occur in ``text``.

    Stored errors may have been produced in any interface language; classification
    works on the English wording. A message must match as a whole (values may differ).
    Short messages are ignored because they would match unrelated text; CJK text packs
    more meaning into each character, so it needs more.
    """
    global _PATTERNS
    if _PATTERNS is None:
        _PATTERNS = []
        for catalog in CATALOGS.values():
            for english, translated in catalog.items():
                literal = _PLACEHOLDER.sub("", translated).strip()
                needed = 11 if any(ord(c) > 0x2E80 for c in literal) else 8
                if len(literal) >= needed:
                    # Values at either end need no pattern: ``search`` skips them anyway,
                    # and a leading ``.+?`` would make every search quadratic.
                    parts = _PLACEHOLDER.split(translated.strip())
                    inner = ".+?".join(map(re.escape, parts))
                    pattern = re.compile(inner.removeprefix(".+?").removesuffix(".+?"), re.DOTALL)
                    _PATTERNS.append((pattern, english))
    text = text[:_MAX_TEXT]
    return " ".join(english for pattern, english in _PATTERNS if pattern.search(text))
