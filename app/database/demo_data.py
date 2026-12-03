"""Idempotent, fictional records for a complete local classroom demonstration."""
from datetime import date, datetime, time, timedelta

from sqlmodel import Session, select

from app.database.db import engine
from app.database.models import (
    Candidate,
    Council,
    CouncilComposition,
    CouncilMember,
    Decision,
    Dissertation,
    Meeting,
    MeetingAttendance,
    Protocol,
    Role,
    Specialty,
    User,
    Vote,
)


SPECIALTIES = [
    ("05.13.19", "Методы и системы защиты информации"),
    ("05.13.11", "Математическое и программное обеспечение вычислительных систем"),
    ("05.13.01", "Системный анализ, управление и обработка информации"),
    ("05.13.18", "Математическое моделирование и численные методы"),
    ("09.00.11", "Социальная философия"),
    ("08.00.05", "Экономика и управление народным хозяйством"),
    ("13.00.02", "Теория и методика обучения и воспитания"),
    ("12.00.14", "Административное право и процесс"),
]

COUNCILS = [
    ("Д 999.001.02", "Совет по информационной безопасности", "Кафедра информационных систем", ("05.13.19", "05.13.11")),
    ("Д 999.002.01", "Совет по математическому моделированию", "Кафедра прикладной математики", ("05.13.01", "05.13.18")),
    ("Д 999.003.03", "Совет по социальным наукам", "Кафедра общественных дисциплин", ("09.00.11", "08.00.05")),
    ("Д 999.004.02", "Совет по педагогике и цифровому обучению", "Кафедра педагогики", ("13.00.02", "05.13.11")),
    ("Д 999.005.01", "Совет по государственному управлению", "Кафедра права и управления", ("12.00.14", "08.00.05")),
]

MEMBER_NAMES = [
    "Абдрахманов Ерлан Серикович", "Алиева Динара Маратовна", "Ахметов Нурлан Канатович",
    "Байжанова Айгуль Ермековна", "Беков Тимур Аскарович", "Борисова Елена Викторовна",
    "Васильев Дмитрий Олегович", "Ганиева Мадина Рустемовна", "Досанов Арман Болатович",
    "Ермекова Сауле Нурлановна", "Жумабеков Даурен Алиханович", "Зайцева Мария Павловна",
    "Ибраев Руслан Маратович", "Иванова Наталья Сергеевна", "Кайратова Алия Бауыржановна",
    "Калиев Мейрам Сапаргалиевич", "Каримова Жанар Болатовна", "Ким Андрей Викторович",
    "Коваленко Ирина Андреевна", "Кожахметов Самат Ерланович", "Кузнецов Павел Игоревич",
    "Латыпова Гульнар Рашидовна", "Мамедов Рашад Эльдарович", "Мусина Камилла Армановна",
    "Нургалиев Бекзат Талгатович", "Омарова Жулдыз Сериковна", "Павлова Ольга Дмитриевна",
    "Рахимов Аскар Муратович", "Садыкова Асем Кайратовна", "Сергеев Михаил Петрович",
    "Сулейменов Айдос Нуржанович", "Тарасова Анна Ильинична", "Тлеубаев Олжас Канатович",
    "Утегенова Меруерт Даулетовна", "Федоров Алексей Николаевич", "Хасенова Лаура Ермековна",
    "Цой Виктория Сергеевна", "Шарипов Марат Нурланович", "Ыбыраева Гаухар Бековна",
    "Яковлев Сергей Анатольевич", "Абилова Назым Жандосовна", "Баймуханов Ринат Куандыкович",
    "Волкова Екатерина Олеговна", "Григорьев Алексей Павлович", "Давлетова Айнур Рашидовна",
    "Есенов Мади Куанышевич", "Жаксылыкова Аружан Сериковна", "Зорин Кирилл Максимович",
    "Иманбаев Талгат Жанатович", "Касымова Малика Ерболовна", "Лебедев Антон Сергеевич",
    "Мырзахметов Санжар Алмасович", "Николаева Татьяна Юрьевна", "Оразбаева Дана Нурлановна",
    "Петрова Светлана Игоревна", "Рысбеков Адиль Маратович", "Смагулова Жанна Болатовна",
    "Токтаров Ермек Даниярович", "Умарова Фарида Рустемовна", "Чен Алексей Дмитриевич",
]

CANDIDATE_NAMES = [
    "Аманжолов Диас Ермекович", "Баймуханова Аружан Сериковна", "Волков Илья Андреевич",
    "Галимова Зарина Рустемовна", "Досмагамбетов Алихан Нурланович", "Ержанова Аяулым Кайратовна",
    "Жанибеков Мирас Дауренович", "Ильина Полина Максимовна", "Касенов Нурислам Арманович",
    "Ким София Александровна", "Куатова Мадина Ерлановна", "Молдабеков Асхат Серикович",
    "Назарова Диана Олеговна", "Оспанов Бекзат Талгатович", "Пак Данияр Викторович",
    "Рахметова Айгерим Маратовна", "Серикбаев Адилет Нуржанович", "Турсынова Камилла Аскаровна",
    "Уалиев Алибек Саматович", "Фролова Анастасия Дмитриевна", "Халелов Мухтар Болатович",
    "Шаяхметова Динара Ермековна", "Абдиева Назерке Муратовна", "Бекенов Санжар Куанышевич",
]

TOPICS = [
    "Методы обнаружения сетевых атак на основе анализа потоковых данных",
    "Модели оценки защищённости распределённых информационных систем",
    "Методы управления доступом в облачной инфраструктуре организации",
    "Обнаружение аномального поведения пользователей корпоративной сети",
    "Анализ надёжности программного обеспечения критических систем",
    "Математическое моделирование процессов обработки больших данных",
    "Оптимизация алгоритмов маршрутизации в компьютерных сетях",
    "Методы тестирования микросервисных информационных систем",
    "Система поддержки решений для управления городскими ресурсами",
    "Прогнозирование нагрузки на вычислительную инфраструктуру вуза",
    "Численные методы решения обратных задач теплопроводности",
    "Моделирование динамики транспортных потоков мегаполиса",
    "Методы повышения точности численных вычислений в инженерных задачах",
    "Устойчивые алгоритмы обработки неполных экспериментальных данных",
    "Цифровая трансформация социальных институтов региона",
    "Факторы развития гражданского общества в цифровой среде",
    "Управление человеческим капиталом в организациях образования",
    "Оценка эффективности региональных программ развития предпринимательства",
    "Формирование цифровой компетентности будущих педагогов",
    "Интерактивные технологии обучения программированию студентов колледжа",
    "Методика развития исследовательских навыков обучающихся колледжа",
    "Персонализированное обучение на основе образовательной аналитики",
    "Административные процедуры оказания государственных электронных услуг",
    "Правовые механизмы защиты персональных данных граждан",
    "Совершенствование контроля в системе государственного управления",
    "Электронное правосудие и доступ граждан к публичной информации",
    "Информационная система анализа обращений граждан в госорганах",
    "Исследование качества сервисов электронного правительства региона",
    "Модели оценки рисков информационных проектов государственного сектора",
    "Методы интеллектуального анализа документов научного совета",
]


def _replace_if_garbled(value: str, replacement: str) -> str:
    return replacement if "\ufffd" in (value or "") else value


def expand_demo_dataset() -> None:
    """Bring the recognized sample account to a rich, repeatable demo dataset."""
    today = date.today()
    with Session(engine) as session:
        secretary_role = session.exec(select(Role).where(Role.name == "secretary")).first()
        demo_secretary = session.exec(select(User).where(User.login == "secretary")).first()
        if not secretary_role or not demo_secretary:
            return

        # Repair only replacement-character corruption in known demo labels.
        demo_secretary.full_name = _replace_if_garbled(demo_secretary.full_name, "Иванова Анна Петровна")
        for code, name in SPECIALTIES:
            specialty = session.exec(select(Specialty).where(Specialty.code == code)).first()
            if specialty:
                specialty.name = _replace_if_garbled(specialty.name, name)
            else:
                specialty = Specialty(code=code, name=name)
                session.add(specialty)
                session.flush()
        specialties = {row.code: row for row in session.exec(select(Specialty)).all()}

        councils_by_number = {row.number: row for row in session.exec(select(Council)).all()}
        for number, name, department, _codes in COUNCILS:
            council = councils_by_number.get(number)
            if council is None:
                # Old migrated demo rows can contain U+FFFD in the leading Cyrillic letter.
                number_suffix = number.replace("Д ", "")
                council = next((row for row in councils_by_number.values() if row.number.endswith(number_suffix) and "\ufffd" in row.number), None)
            if council is None:
                council = Council(number=number, name=name, department=department)
                session.add(council)
                session.flush()
            else:
                council.number = number
                council.name = _replace_if_garbled(council.name, name)
                council.department = _replace_if_garbled(council.department, department)
            councils_by_number[number] = council

        councils = [councils_by_number[number] for number, *_ in COUNCILS]
        members = session.exec(select(CouncilMember).order_by(CouncilMember.member_id)).all()
        # Replace only old generated placeholders; real entered members remain untouched.
        for member in members:
            if "\ufffd" in member.full_name and member.member_id <= 12:
                member.full_name = MEMBER_NAMES[(member.member_id - 1) % len(MEMBER_NAMES)]

        member_name_index = 0
        for council_index, council in enumerate(councils):
            left_code, right_code = COUNCILS[council_index][3]
            left_id = specialties[left_code].specialty_id
            right_id = specialties[right_code].specialty_id
            compositions = session.exec(select(CouncilComposition).where(
                CouncilComposition.council_id == council.council_id,
                CouncilComposition.date_to.is_(None),
            )).all()
            current_members = {row.member_id for row in compositions}
            while True:
                linked = [session.get(CouncilMember, member_id) for member_id in current_members]
                left_doctors = sum(1 for row in linked if row and row.degree == "doctor" and row.specialty_id == left_id)
                right_doctors = sum(1 for row in linked if row and row.degree == "doctor" and row.specialty_id == right_id)
                count_short = max(0, 12 - len(current_members))
                spec_short = max(0, 3 - left_doctors) + max(0, 3 - right_doctors)
                if count_short == 0 and spec_short == 0:
                    break
                if left_doctors < 3:
                    specialty_id = left_id
                    degree = "doctor"
                elif right_doctors < 3:
                    specialty_id = right_id
                    degree = "doctor"
                else:
                    specialty_id = left_id if len(current_members) % 2 == 0 else right_id
                    degree = "doctor" if len(current_members) % 3 else "candidate"
                base_name = MEMBER_NAMES[member_name_index % len(MEMBER_NAMES)]
                full_name = base_name
                suffix = 2
                while session.exec(select(CouncilMember).where(CouncilMember.full_name == full_name)).first():
                    full_name = f"{base_name} ({suffix})"
                    suffix += 1
                member_name_index += 1
                member = CouncilMember(
                    full_name=full_name,
                    degree=degree,
                    academic_title="профессор" if degree == "doctor" and member_name_index % 2 else "доцент",
                    specialty_id=specialty_id,
                )
                session.add(member)
                session.flush()
                session.add(CouncilComposition(
                    council_id=council.council_id,
                    member_id=member.member_id,
                    position_in_council="member",
                    date_from=today - timedelta(days=365),
                ))
                current_members.add(member.member_id)

        members = session.exec(select(CouncilMember).order_by(CouncilMember.member_id)).all()
        used_emails = {row.contact_info for row in session.exec(select(Candidate)).all() if row.contact_info}
        candidates = session.exec(select(Candidate).order_by(Candidate.candidate_id)).all()
        for candidate in candidates[:4]:
            if "\ufffd" in candidate.full_name:
                candidate.full_name = CANDIDATE_NAMES[(candidate.candidate_id - 1) % len(CANDIDATE_NAMES)]
        for candidate in candidates:
            if "\ufffd" in (candidate.contact_info or ""):
                candidate.contact_info = f"candidate{candidate.candidate_id}@example.edu"
        for index, candidate in enumerate(candidates):
            if index < 4 and "\ufffd" not in candidate.full_name and candidate.full_name.startswith("Соискатель "):
                candidate.full_name = CANDIDATE_NAMES[index]

        candidates = session.exec(select(Candidate).order_by(Candidate.candidate_id)).all()
        while len(candidates) < len(CANDIDATE_NAMES):
            full_name = CANDIDATE_NAMES[len(candidates)]
            specialty = specialties[SPECIALTIES[len(candidates) % len(SPECIALTIES)][0]]
            email = f"researcher{len(candidates) + 1:02d}@example.edu"
            if email in used_emails:
                email = None
            candidate = Candidate(
                full_name=full_name,
                degree_sought="doctor" if len(candidates) % 4 == 3 else "candidate",
                specialty_id=specialty.specialty_id,
                contact_info=email,
            )
            session.add(candidate)
            session.flush()
            candidates.append(candidate)
            if email:
                used_emails.add(email)

        dissertations = session.exec(select(Dissertation).order_by(Dissertation.dissertation_id)).all()
        for dissertation in dissertations[:4]:
            if "\ufffd" in dissertation.topic:
                dissertation.topic = TOPICS[(dissertation.dissertation_id - 1) % len(TOPICS)]
        while len(dissertations) < len(TOPICS):
            index = len(dissertations)
            candidate = candidates[index % len(candidates)]
            council = councils[index % len(councils)]
            specialty = specialties[SPECIALTIES[index % len(SPECIALTIES)][0]]
            dissertation = Dissertation(
                candidate_id=candidate.candidate_id,
                council_id=council.council_id,
                specialty_id=specialty.specialty_id,
                topic=TOPICS[index],
                status=("scheduled", "submitted", "defended", "submitted", "rejected")[index % 5],
                submitted_at=today - timedelta(days=(index * 13) % 330),
            )
            session.add(dissertation)
            session.flush()
            dissertations.append(dissertation)

        # Link every demo council to a rich but readable list of active members.
        active_by_council = {}
        for council in councils:
            active_by_council[council.council_id] = session.exec(select(CouncilComposition).where(
                CouncilComposition.council_id == council.council_id,
                CouncilComposition.date_to.is_(None),
            )).all()

        meetings = session.exec(select(Meeting).order_by(Meeting.meeting_id)).all()
        # The original one-off seed had a fixed future date. Keep its sample
        # meeting in the future when the project is reopened later.
        for meeting in meetings:
            if meeting.meeting_id <= 4 and meeting.status == "planned":
                try:
                    parsed_date = datetime.fromisoformat(meeting.meeting_date)
                except ValueError:
                    parsed_date = datetime.min
                if parsed_date < datetime.now():
                    meeting.meeting_date = datetime.combine(today + timedelta(days=7), time(10, 0)).isoformat(timespec="seconds")
        target_meetings = 24
        meeting_index = 0
        while len(meetings) < target_meetings:
            council_index = meeting_index % len(councils)
            council = councils[council_index]
            dissertation = dissertations[(meeting_index * 3) % len(dissertations)]
            is_planned = meeting_index >= 12
            days = 3 + (meeting_index % 25) if is_planned else 4 + (meeting_index * 7) % 280
            meeting_date = datetime.combine(
                today + timedelta(days=days if is_planned else -days),
                time(10 + meeting_index % 5, 0),
            )
            meeting = Meeting(
                council_id=council.council_id,
                dissertation_id=dissertation.dissertation_id,
                meeting_date=meeting_date.isoformat(timespec="seconds"),
                quorum_required=8,
                quorum_met=None if is_planned else True,
                status="planned" if is_planned else "held",
            )
            session.add(meeting)
            session.flush()
            meetings.append(meeting)
            if not is_planned:
                comp = active_by_council[council.council_id]
                council_member_ids = [row.member_id for row in comp]
                present_ids = council_member_ids[:min(10, len(council_member_ids))]
                for member_id in present_ids:
                    session.add(MeetingAttendance(
                        meeting_id=meeting.meeting_id,
                        member_id=member_id,
                        is_present=True,
                    ))
                protocol = Protocol(
                    meeting_id=meeting.meeting_id,
                    protocol_number=f"ДЕМО-{meeting_date:%Y-%m}-{meeting.meeting_id:03d}",
                    signed_date=meeting_date.date(),
                    created_by=demo_secretary.user_id,
                )
                session.add(protocol)
                session.flush()
                for vote_index, member_id in enumerate(present_ids):
                    session.add(Vote(
                        protocol_id=protocol.protocol_id,
                        member_id=member_id,
                        vote_value=("for", "for", "for", "for", "for", "for", "abstain", "against")[vote_index % 8],
                    ))
                session.add(Decision(
                    dissertation_id=dissertation.dissertation_id,
                    meeting_id=meeting.meeting_id,
                    decision_text="Решение принято по результатам голосования",
                    result="granted" if meeting_index % 3 else "rework",
                    decision_date=meeting_date.date(),
                ))
            meeting_index += 1

        session.commit()
