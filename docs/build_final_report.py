"""Build the final Russian-language project report with linked figures."""
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "Итоговый_отчет.docx"
ASSETS = ROOT / "docs" / "screenshots"


def set_cell_fill(cell, color):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), color)
    tc_pr.append(shd)


def set_cell_margins(cell, top=100, start=120, bottom=100, end=120):
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    margins = tc_pr.first_child_found_in("w:tcMar")
    if margins is None:
        margins = OxmlElement("w:tcMar")
        tc_pr.append(margins)
    for side, value in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        node = margins.find(qn(f"w:{side}"))
        if node is None:
            node = OxmlElement(f"w:{side}")
            margins.append(node)
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")


def set_cell_borders(cell, color="D9E1E4", size="5"):
    tc_pr = cell._tc.get_or_add_tcPr()
    borders = tc_pr.first_child_found_in("w:tcBorders")
    if borders is None:
        borders = OxmlElement("w:tcBorders")
        tc_pr.append(borders)
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        tag = qn(f"w:{edge}")
        element = borders.find(tag)
        if element is None:
            element = OxmlElement(f"w:{edge}")
            borders.append(element)
        element.set(qn("w:val"), "single")
        element.set(qn("w:sz"), size)
        element.set(qn("w:color"), color)


def set_run_font(run, name="Times New Roman", size=12, bold=None, color="182A35", italic=None):
    run.font.name = name
    run._element.rPr.rFonts.set(qn("w:eastAsia"), name)
    run._element.rPr.rFonts.set(qn("w:cs"), name)
    run.font.size = Pt(size)
    run.font.color.rgb = RGBColor.from_string(color)
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic


def add_bookmark(paragraph, name, bookmark_id):
    start = OxmlElement("w:bookmarkStart")
    start.set(qn("w:id"), str(bookmark_id))
    start.set(qn("w:name"), name)
    end = OxmlElement("w:bookmarkEnd")
    end.set(qn("w:id"), str(bookmark_id))
    paragraph._p.insert(0, start)
    paragraph._p.append(end)


def add_internal_link(paragraph, text, anchor):
    hyperlink = OxmlElement("w:hyperlink")
    hyperlink.set(qn("w:anchor"), anchor)
    run = OxmlElement("w:r")
    props = OxmlElement("w:rPr")
    color = OxmlElement("w:color")
    color.set(qn("w:val"), "167C72")
    props.append(color)
    underline = OxmlElement("w:u")
    underline.set(qn("w:val"), "single")
    props.append(underline)
    run.append(props)
    text_node = OxmlElement("w:t")
    text_node.text = text
    run.append(text_node)
    hyperlink.append(run)
    paragraph._p.append(hyperlink)


def add_external_link(paragraph, text, url):
    relation = paragraph.part.relate_to(
        url,
        "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink",
        is_external=True,
    )
    hyperlink = OxmlElement("w:hyperlink")
    hyperlink.set(qn("r:id"), relation)
    run = OxmlElement("w:r")
    props = OxmlElement("w:rPr")
    color = OxmlElement("w:color")
    color.set(qn("w:val"), "167C72")
    props.append(color)
    underline = OxmlElement("w:u")
    underline.set(qn("w:val"), "single")
    props.append(underline)
    run.append(props)
    value = OxmlElement("w:t")
    value.text = text
    run.append(value)
    hyperlink.append(run)
    paragraph._p.append(hyperlink)


def add_heading(doc, text, level, bookmark):
    paragraph = doc.add_heading(text, level=level)
    add_bookmark(paragraph, bookmark, 100 + len(bookmark))
    return paragraph


def add_caption(doc, number, text, bookmark):
    paragraph = doc.add_paragraph(style="Caption")
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.paragraph_format.keep_together = True
    paragraph.paragraph_format.keep_with_next = False
    run = paragraph.add_run(f"Рисунок {number}. {text}")
    set_run_font(run, size=10.5, color="465760")
    add_bookmark(paragraph, bookmark, 200 + number)
    return paragraph


def add_figure(doc, path, number, description, bookmark, width=6.25):
    paragraph = doc.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.paragraph_format.keep_with_next = True
    paragraph.paragraph_format.space_before = Pt(4)
    paragraph.paragraph_format.space_after = Pt(2)
    shape = paragraph.add_run().add_picture(str(path), width=Inches(width))
    shape._inline.docPr.set("descr", description)
    shape._inline.docPr.set("title", description)
    add_caption(doc, number, description, bookmark)


def add_body(doc, text):
    paragraph = doc.add_paragraph(text)
    paragraph.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    paragraph.paragraph_format.keep_together = True
    return paragraph


def add_linked_body(doc, parts):
    paragraph = doc.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    paragraph.paragraph_format.keep_together = True
    for part in parts:
        if isinstance(part, tuple):
            add_internal_link(paragraph, part[0], part[1])
        else:
            run = paragraph.add_run(part)
            set_run_font(run)
    return paragraph


def add_bullet(doc, text):
    paragraph = doc.add_paragraph(style="List Bullet")
    paragraph.paragraph_format.space_after = Pt(3)
    run = paragraph.add_run(text)
    set_run_font(run)
    return paragraph


def format_table(table, header=True, font_size=10.5):
    table.autofit = False
    table.style = "Table Grid"
    for row_index, row in enumerate(table.rows):
        row._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
        for cell in row.cells:
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            set_cell_margins(cell)
            set_cell_borders(cell)
            if header and row_index == 0:
                set_cell_fill(cell, "102B3F")
            elif row_index % 2 == 0:
                set_cell_fill(cell, "F3F7F7")
            for paragraph in cell.paragraphs:
                paragraph.paragraph_format.space_after = Pt(0)
                for run in paragraph.runs:
                    set_run_font(
                        run,
                        size=font_size,
                        bold=(header and row_index == 0) or run.bold,
                        color="FFFFFF" if header and row_index == 0 else "182A35",
                    )


def add_page_field(paragraph):
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = paragraph.add_run("АРМ секретаря Учёного совета    Страница ")
    set_run_font(run, size=9, color="72808A")
    field = OxmlElement("w:fldSimple")
    field.set(qn("w:instr"), "PAGE")
    run = OxmlElement("w:r")
    text = OxmlElement("w:t")
    text.text = "1"
    run.append(text)
    field.append(run)
    paragraph._p.append(field)


def build():
    doc = Document()
    section = doc.sections[0]
    section.page_width = Inches(8.5)
    section.page_height = Inches(11)
    section.top_margin = Inches(0.85)
    section.bottom_margin = Inches(0.85)
    section.left_margin = Inches(1)
    section.right_margin = Inches(1)
    section.different_first_page_header_footer = True

    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    normal._element.rPr.rFonts.set(qn("w:cs"), "Times New Roman")
    normal.font.size = Pt(12)
    normal.font.color.rgb = RGBColor.from_string("182A35")
    normal.paragraph_format.line_spacing = 1.1
    normal.paragraph_format.space_before = Pt(0)
    normal.paragraph_format.space_after = Pt(6)
    for style_name, size, before, after in (("Heading 1", 15, 14, 6), ("Heading 2", 13, 10, 5)):
        style = doc.styles[style_name]
        style.font.name = "Times New Roman"
        style._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
        style.font.size = Pt(size)
        style.font.bold = True
        style.font.color.rgb = RGBColor.from_string("102B3F")
        style.paragraph_format.space_before = Pt(before)
        style.paragraph_format.space_after = Pt(after)
        style.paragraph_format.keep_with_next = True
    title_style = doc.styles["Title"]
    title_style.font.name = "Times New Roman"
    title_style._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    title_style.font.size = Pt(20)
    title_style.font.bold = True
    title_style.font.color.rgb = RGBColor.from_string("102B3F")
    title_style.paragraph_format.space_after = Pt(10)
    title_style.paragraph_format.keep_with_next = True
    caption_style = doc.styles["Caption"]
    caption_style.font.name = "Times New Roman"
    caption_style._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    caption_style.font.size = Pt(10.5)
    caption_style.font.color.rgb = RGBColor.from_string("465760")

    # Cover page
    for _ in range(4):
        doc.add_paragraph()
    p = doc.add_paragraph(style="Title")
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run("АРМ секретаря Учёного совета")
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(20)
    run = p.add_run("Итоговый отчёт по разработке и проверке системы")
    set_run_font(run, size=15, color="465760")
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(28)
    run = p.add_run("Учебный проект по прикладному программному обеспечению информационных систем")
    set_run_font(run, size=12)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(38)
    run = p.add_run("Автор: Қаһарман Нұрмұхаммед")
    set_run_font(run, size=12)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run("3 декабря 2026 года")
    set_run_font(run, size=12, color="72808A")
    doc.add_page_break()

    # Linked, deterministic contents. The introduction is deliberately unnumbered.
    add_heading(doc, "Содержание", 1, "toc")
    entries = [
        (0, "Введение", "intro"),
        (0, "1. Анализ предметной области", "analysis"),
        (0, "2. Проектирование системы", "design"),
        (1, "2.1. Архитектура и данные", "architecture"),
        (1, "2.2. API и ключевые процессы", "api"),
        (0, "3. Описание интерфейса", "interface"),
        (1, "3.1. Основная версия", "desktop"),
        (1, "3.2. Мобильная версия", "mobile"),
        (1, "3.3. Сценарии пользователя", "flows"),
        (0, "4. Проверка и результаты", "testing"),
        (0, "Заключение", "conclusion"),
        (0, "Список источников", "sources"),
        (0, "Приложение А. Иллюстрации проекта", "appendix"),
    ]
    for indent, label, anchor in entries:
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Inches(0.28 * indent)
        p.paragraph_format.space_after = Pt(3)
        add_internal_link(p, label, anchor)
    doc.add_page_break()

    # Introduction is unnumbered by request.
    add_heading(doc, "Введение", 1, "intro")
    add_body(doc, "Отчёт описывает итоговую версию информационной системы «АРМ секретаря Учёного совета». Проект развивает работу лабораторной №8: серверная часть на FastAPI и SQLModel хранит данные в SQLite, а пользователь работает через основную веб-версию или мобильный PWA-клиент. Обе версии используют общий API и одну базу.")
    add_body(doc, "Система помогает вести состав диссертационных советов, карточки соискателей и диссертационные дела, планировать заседания, отмечать явку, проверять кворум и оформлять результаты голосования. Для демонстрации база содержит 5 советов, 57 членов, 24 соискателя, 30 диссертационных дел, 24 заседания и 8 специальностей.")
    add_body(doc, "В отчёте рассмотрены предметная область и структура хранения, взаимодействие интерфейсов с API, пользовательские сценарии и результаты автоматических проверок. Мобильная часть реализована как адаптивное PWA-приложение: оно запускается в браузере телефона и может быть добавлено на главный экран, но не является нативным Flutter APK.")

    add_heading(doc, "1. Анализ предметной области", 1, "analysis")
    add_body(doc, "Основной пользователь системы — секретарь учёного совета. Его работа включает поддержание справочников, управление составом советов, регистрацию соискателей и их научных работ, подготовку заседаний и документов по итогам голосования. Член совета участвует в заседаниях, отмечается в списке явки и голосует по делу.")
    add_body(doc, "До автоматизации сведения о людях, делах и заседаниях могут храниться раздельно. Это усложняет поиск актуального состава, повторное заполнение данных и проверку кворума. Проект объединяет связанные сведения в общей реляционной базе и показывает их через одинаковые API-операции в настольном и мобильном интерфейсах.")
    add_body(doc, "К функциональным требованиям относятся просмотр и поиск записей, создание и изменение карточек, регистрация дела, планирование заседания, сохранение явки, расчёт кворума и оформление протокола. Проверка обязательных полей и существования связанных сущностей выполняется сервером; интерфейсы дополнительно помогают пользователю вводить данные в правильном формате.")
    add_body(doc, "Проект предназначен для локальной учебной демонстрации. В текущем прототипе нет аутентификации и разграничения прав, поэтому API не следует публиковать в общедоступной сети без отдельной доработки.")

    add_heading(doc, "2. Проектирование системы", 1, "design")
    add_heading(doc, "2.1. Архитектура и данные", 2, "architecture")
    add_body(doc, "Система разделена на пользовательские интерфейсы, серверные REST-маршруты и слой данных. Основная версия построена на Streamlit, мобильная версия — на HTML, CSS и JavaScript как PWA. FastAPI обслуживает страницы PWA по адресу /mobile/ и предоставляет JSON API по маршрутам /api/*. SQLModel связывает модели Python с таблицами SQLite и управляет сессиями запросов.")
    add_body(doc, "В модели описаны 14 сущностей: роли и пользователи, специальности, члены и советы, состав советов, соискатели, диссертации, заседания, явка, протоколы, голоса, решения и журнал аудита. Внешние ключи связывают эти сущности; например, диссертация относится к соискателю, совету и специальности, а протокол заседания хранит голоса членов совета.")
    add_linked_body(doc, ["Связи таблиц и основные зависимости показаны на ", ("рисунке 1", "fig1"), ". График на ", ("рисунке 2", "fig2"), " показывает фактическое количество записей в локальной демонстрационной базе."])
    add_body(doc, "При пустой базе приложение создаёт демонстрационный набор. Для ранее созданной базы расширение запускается повторно и добавляет только недостающие демонстрационные записи; пользовательские данные не удаляются. SQLite включает проверку внешних ключей, а неудачные операции откатываются.")

    add_heading(doc, "2.2. API и ключевые процессы", 2, "api")
    add_body(doc, "Основные справочные маршруты позволяют получать советы, членов, специальности, соискателей и диссертации. Для карточек соискателей доступны операции GET, POST, PUT и DELETE. Для заседаний предусмотрены создание встречи, запись явки, проверка кворума и оформление протокола с голосами.")
    table = doc.add_table(rows=1, cols=3)
    headers = ["Операция", "Что делает", "Проверка результата"]
    for cell, text in zip(table.rows[0].cells, headers):
        cell.text = text
    rows = [
        ("GET /api/candidates", "Возвращает карточки соискателей", "Список доступен обеим версиям интерфейса"),
        ("POST /api/dissertations", "Регистрирует дело", "Проверяются тема и связанные записи"),
        ("PUT /api/meetings/{id}/attendance", "Сохраняет явку", "Проверяется принадлежность членов совету"),
        ("GET /api/meetings/{id}/quorum", "Рассчитывает кворум", "Возвращаются количества и причины результата"),
        ("POST /api/meetings/{id}/protocol", "Сохраняет голоса и решение", "Без кворума сервер отклоняет протокол"),
    ]
    for row in rows:
        cells = table.add_row().cells
        for cell, text in zip(cells, row):
            cell.text = text
    for row in table.rows:
        row.cells[0].width = Inches(1.8)
        row.cells[1].width = Inches(2.25)
        row.cells[2].width = Inches(2.0)
    format_table(table)
    add_body(doc, "Серверная проверка предотвращает удаление соискателя, если к нему привязаны диссертационные дела: API возвращает HTTP 409. Для короткого ФИО или темы, несуществующей специальности и некорректного списка явки используются ответы валидации и предметных ошибок. PWA-клиент кэширует статическую оболочку, но не кэширует ответы с пользовательскими данными.")

    add_heading(doc, "3. Описание интерфейса", 1, "interface")
    add_body(doc, "Две версии используют общий набор разделов и визуальные принципы: тёмно-синяя навигация, бирюзовые основные действия, светлый фон, спокойные карточки, заметные статусы и короткие подписи. На широком экране навигация находится слева; на телефоне мобильного клиента — в нижней панели.")
    add_heading(doc, "3.1. Основная версия", 2, "desktop")
    add_body(doc, "Основная версия открывается на порту 8501 и адаптируется к ширине окна. Боковая панель содержит пять одинаковых разделов: обзор, советы, соискатели, диссертации и заседания. На обзоре выведены счётчики, ближайшее заседание и короткое описание системы. На странице советов вкладки разделяют список советов и состав; на страницах соискателей и дел доступны поиск и формы создания.")
    add_linked_body(doc, ["Главный экран основной версии приведён на ", ("рисунке 3", "fig3"), "."])

    add_heading(doc, "3.2. Мобильная версия", 2, "mobile")
    add_body(doc, "Мобильный кабинет открывается по адресу /mobile/ и помещается в узкий экран. Нижняя панель позволяет перейти к обзору, советам, соискателям, делам и заседаниям. Списки оформлены карточками: основные сведения видны сразу, а действия расположены рядом с записью. Поиск соискателей выполняется по ФИО и контакту.")
    add_linked_body(doc, ["Обзор мобильной версии показан на ", ("рисунке 4", "fig4"), ", а список соискателей с поиском и действиями — на ", ("рисунке 5", "fig5"), "."])

    add_heading(doc, "3.3. Сценарии пользователя", 2, "flows")
    add_bullet(doc, "Найти соискателя по имени или контакту, открыть карточку и изменить её данные.")
    add_bullet(doc, "Зарегистрировать новое диссертационное дело, связав его с соискателем, советом и специальностью.")
    add_bullet(doc, "Открыть заседание, отметить присутствующих и проверить число участников и профильных докторов наук.")
    add_bullet(doc, "После заседания выбрать голосующих членов, указать их голоса и оформить протокол с решением.")
    add_body(doc, "Основные маршруты пользователя не зависят от устройства. Если пользователь добавляет или меняет запись в одном интерфейсе, вторая версия получает её через тот же API и базу данных.")

    add_heading(doc, "4. Проверка и результаты", 1, "testing")
    add_body(doc, "Набор tests/test_api.py проверяет ответы API и правила работы с данными на изолированной временной SQLite-базе. В него входят просмотр и поиск членов совета, создание и изменение записей, валидация, неизвестные идентификаторы, CRUD соискателя, конфликт удаления связанной карточки, раздача PWA, проверка внешних ключей, явка, кворум и протокол.")
    add_body(doc, "Набор содержит 16 интеграционных проверок; локальный запуск pytest завершился успешно: все 16 тестов прошли. GitHub Actions настроен запускать pytest и Bandit при push и pull request.")
    for scenario in [
        "Открытие мобильной страницы возвращает HTTP 200, а клиент получает данные справочников.",
        "Переход по пяти разделам основной и мобильной версий показывает одинаковые категории данных.",
        "Поиск соискателя по части ФИО сужает список без повторного ввода в API.",
        "Создание и изменение карточки соискателя сохраняет значения через POST и PUT.",
        "Удаление несвязанной карточки завершается успешно; связанная запись получает отказ 409.",
        "Короткое ФИО, пустая тема или тема меньше минимальной длины отклоняются проверкой.",
        "Несуществующий ID специальности или члена совета не создаёт повреждённые связи.",
        "Сохранение явки выводит число присутствующих и результат проверки кворума.",
        "Протокол без кворума отклоняется; при корректной явке сохраняются голоса и решение.",
        "При потере API мобильный экран показывает сообщение об ошибке и кнопку повтора.",
    ]:
        add_bullet(doc, scenario)
    add_body(doc, "Веб-интерфейсы были открыты в актуальном браузере при ширине 1440 пикселей для основного экрана и 390 пикселей для мобильного. Основная страница и мобильные экраны отображают демонстрационные данные; обе версии используют одну базу. Снимки добавлены в приложение отчёта.")
    add_body(doc, "Ограничения финальной версии: PWA работает в браузере и не собирается в APK; API пока не требует входа; SQLite предназначена для локальной демонстрации и небольшого учебного набора. Демонстрационные имена, контакты example.edu и темы вымышлены.")

    add_heading(doc, "Заключение", 1, "conclusion")
    add_body(doc, "В проекте подготовлена связанная система для основных операций секретаря учёного совета. FastAPI и SQLite обслуживают основную и мобильную версии; интерфейсы показывают одинаковые пять разделов и согласованные демонстрационные данные. В базе находятся 57 членов советов, 24 соискателя, 30 диссертационных дел, 24 заседания, 5 советов и 8 специальностей.")
    add_body(doc, "Проверки покрывают валидацию, связи записей, явку, кворум и протоколирование. Для локального показа достаточно запустить сервер FastAPI и Streamlit и открыть обе страницы. Мобильный клиент пригоден для демонстрации и установки на главный экран; если преподаватель потребует именно нативное Flutter-приложение, его предстоит собрать отдельным этапом.")

    add_heading(doc, "Список источников", 1, "sources")
    references = [
        ("Репозиторий проекта APM-- на GitHub", "https://github.com/Ualli25/APM--"),
        ("FastAPI. Официальная документация", "https://fastapi.tiangolo.com/"),
        ("SQLModel. Официальная документация", "https://sqlmodel.tiangolo.com/"),
        ("Streamlit. Официальная документация", "https://docs.streamlit.io/"),
        ("MDN Web Docs. Progressive Web Apps", "https://developer.mozilla.org/en-US/docs/Web/Progressive_web_apps"),
        ("pytest. Официальная документация", "https://docs.pytest.org/en/stable/"),
    ]
    for index, (label, url) in enumerate(references, 1):
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Inches(0.3)
        p.paragraph_format.first_line_indent = Inches(-0.3)
        p.add_run(f"{index}. ")
        add_external_link(p, label, url)

    # Appendix with exhibits; every caption sits immediately below its image.
    add_heading(doc, "Приложение А. Иллюстрации проекта", 1, "appendix")
    add_body(doc, "Иллюстрации ниже соответствуют ссылкам в тексте отчёта. Каждая подпись размещена непосредственно под соответствующим изображением.")
    add_figure(doc, ROOT / "docs" / "er_diagram.png", 1, "ER-диаграмма модели данных системы", "fig1", width=6.15)
    add_figure(doc, ASSETS / "data-summary.png", 2, "Количество записей в демонстрационной базе данных", "fig2", width=6.15)
    doc.add_page_break()
    add_figure(doc, ASSETS / "desktop-overview.png", 3, "Главный экран основной версии на Streamlit", "fig3", width=6.3)
    doc.add_page_break()
    phone_table = doc.add_table(rows=1, cols=2)
    phone_table.autofit = False
    for cell, width in zip(phone_table.rows[0].cells, (3.15, 3.15)):
        cell.width = Inches(width)
        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.TOP
        set_cell_margins(cell, top=80, start=80, bottom=80, end=80)
        set_cell_borders(cell, color="E2E9EB", size="4")
    for cell, image_path, number, description, bookmark in [
        (phone_table.cell(0, 0), ASSETS / "mobile-home.png", 4, "Мобильная версия, экран обзора", "fig4"),
        (phone_table.cell(0, 1), ASSETS / "mobile-candidates.png", 5, "Мобильная версия, список соискателей", "fig5"),
    ]:
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.keep_with_next = True
        shape = p.add_run().add_picture(str(image_path), width=Inches(2.85))
        shape._inline.docPr.set("descr", description)
        shape._inline.docPr.set("title", description)
        caption = cell.add_paragraph(style="Caption")
        caption.alignment = WD_ALIGN_PARAGRAPH.CENTER
        caption.paragraph_format.keep_together = True
        caption.paragraph_format.space_before = Pt(5)
        run = caption.add_run(f"Рисунок {number}. {description}")
        set_run_font(run, size=9.5, color="465760")
        add_bookmark(caption, bookmark, 200 + number)

    add_page_field(section.footer.paragraphs[0])
    doc.core_properties.title = "АРМ секретаря Учёного совета. Итоговый отчёт"
    doc.core_properties.subject = "Разработка и проверка информационной системы"
    doc.core_properties.author = "Қаһарман Нұрмұхаммед"
    doc.core_properties.keywords = "АРМ, Учёный совет, FastAPI, Streamlit, SQLite, PWA"
    OUT.parent.mkdir(parents=True, exist_ok=True)
    doc.save(OUT)
    print("Final report created")


if __name__ == "__main__":
    build()
