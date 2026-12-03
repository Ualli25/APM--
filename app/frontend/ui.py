"""Responsive Streamlit desktop client for the Academic Council Secretary system."""
import os
from datetime import date, datetime, time

import requests
import streamlit as st

API = os.getenv("BACKEND_URL", "http://127.0.0.1:8000").rstrip("/")

st.set_page_config(page_title="АРМ · Учёный совет", page_icon="🎓", layout="wide")

st.markdown("""
<style>
:root { color-scheme: light; --arm-navy:#102b3f; --arm-teal:#167c72; --arm-gold:#c7a66a; }
html, body, [class*="css"] { font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; }
.stApp { background:#f4f7f8; color:#182a35; }
[data-testid="stHeader"] { background:rgba(244,247,248,.92); }
[data-testid="stSidebar"] { background:#102b3f; border-right:1px solid #27485a; }
[data-testid="stSidebar"] * { color:#eaf1f4; }
[data-testid="stSidebar"] [data-testid="stRadio"] label { padding:8px 10px; border-radius:10px; }
[data-testid="stSidebar"] [data-testid="stRadio"] label:hover { background:#193c52; }
[data-testid="stSidebar"] hr { border-color:#ffffff24; }
.block-container { max-width:1320px; padding-top:1.7rem; padding-bottom:3rem; }
h1, h2, h3 { color:#102b3f; letter-spacing:-.025em; }
h1 { font-weight:740; }
[data-testid="stMetric"] { min-height:118px; padding:17px 19px; border:1px solid #e2e9eb; border-top:3px solid #c7a66a; border-radius:16px; background:white; box-shadow:0 2px 8px #102b3f08; }
[data-testid="stMetricLabel"] { color:#72808a; }
[data-testid="stMetricValue"] { color:#102b3f; font-weight:760; }
[data-testid="stDataFrame"] { border:1px solid #e2e9eb; border-radius:14px; overflow:hidden; background:white; }
[data-testid="stForm"], [data-testid="stExpander"] { border-color:#e2e9eb; border-radius:14px; background:#fff; }
[data-testid="stBaseButton-primary"] { background:#167c72; border-color:#167c72; border-radius:11px; }
[data-testid="stBaseButton-primary"]:hover { background:#126b63; border-color:#126b63; }
[data-testid="stTextInput"] input, [data-testid="stSelectbox"] div[data-baseweb="select"] { border-radius:10px; }
[data-testid="stTabs"] button[aria-selected="true"] { color:#167c72; border-color:#167c72; }
.arm-brand { display:flex; align-items:center; gap:13px; margin:4px 0 25px; }
.arm-mark { display:grid; place-items:center; width:44px; height:44px; border:1px solid #c7a66a88; border-radius:15px; color:#d8c18f; background:#193c52; font:700 22px Georgia,serif; }
.arm-brand strong,.arm-brand small { display:block; }
.arm-brand strong { color:white; font:700 18px Georgia,serif; }
.arm-brand small { margin-top:3px; color:#bac9d0; font-size:11px; }
.arm-hero { padding:23px 26px; margin-bottom:20px; border:1px solid #d8e7e2; border-radius:19px; background:linear-gradient(125deg,#fff,#edf6f2); }
.arm-hero .eyebrow { color:#167c72; font-size:11px; font-weight:750; letter-spacing:.14em; text-transform:uppercase; }
.arm-hero p:last-child { max-width:740px; margin:0; color:#667983; line-height:1.55; }
.arm-section-note { color:#72808a; font-size:13px; margin-top:-7px; margin-bottom:18px; }
@media(max-width:760px) {
  .block-container { padding:1rem 1rem 2.5rem; }
  [data-testid="stMetric"] { min-height:100px; padding:13px; }
  .arm-hero { padding:19px; }
  [data-testid="stSidebar"] { min-width:0; }
}
</style>
""", unsafe_allow_html=True)


def api(method: str, path: str, **kwargs):
    try:
        response = requests.request(method, f"{API}{path}", timeout=8, **kwargs)
        response.raise_for_status()
        return response.json() if response.content else None
    except requests.RequestException as exc:
        detail = getattr(getattr(exc, "response", None), "text", str(exc))
        st.error(f"Не удалось обратиться к серверу: {detail}")
        return None


def show_table(path: str, empty: str = "Записей пока нет"):
    rows = api("GET", path)
    if rows is None:
        return []
    if rows:
        st.dataframe(rows, width="stretch", hide_index=True)
    else:
        st.info(empty)
    return rows


def specialty_label(value):
    return f"{value['code']} — {value['name']}"


st.sidebar.markdown("""
<div class="arm-brand"><span class="arm-mark">У</span><span><strong>Учёный совет</strong><small>АРМ секретаря</small></span></div>
""", unsafe_allow_html=True)
section = st.sidebar.radio(
    "Раздел",
    ["Обзор", "Советы", "Соискатели", "Диссертации", "Заседания"],
    label_visibility="collapsed",
)
st.sidebar.divider()
st.sidebar.caption("Система учёта работы учёного совета")

if section == "Обзор":
    st.markdown("""
    <div class="arm-hero"><p class="eyebrow">Рабочее пространство</p>
    <h1>АРМ секретаря Учёного совета</h1>
    <p>Состав советов, соискатели, диссертационные дела и заседания — в единой системе. Данные обновляются из общей базы.</p></div>
    """, unsafe_allow_html=True)
    councils = api("GET", "/api/councils") or []
    candidates = api("GET", "/api/candidates") or []
    dissertations = api("GET", "/api/dissertations") or []
    meetings = api("GET", "/api/meetings") or []
    upcoming = sorted((row for row in meetings if row.get("status") == "planned"), key=lambda row: row["meeting_date"])
    cols = st.columns(4)
    for col, label, value in zip(cols, ["Советы", "Соискатели", "Диссертационные дела", "Заседания"], [len(councils), len(candidates), len(dissertations), len(meetings)]):
        col.metric(label, value)
    st.subheader("Ближайшее заседание")
    if upcoming:
        meeting = upcoming[0]
        council = next((row for row in councils if row["council_id"] == meeting["council_id"]), None)
        left, right = st.columns([3, 1])
        left.markdown(f"**{meeting['meeting_date'].replace('T', ' · ')}**  \n{council['name'] if council else 'Совет'}")
        right.info("Запланировано")
    else:
        st.info("Запланированных заседаний пока нет.")
    st.caption("Для демонстрации доступны пять разделов. Мобильная и основная версии используют один API и одну базу данных.")

elif section == "Советы":
    st.title("Советы")
    st.markdown('<p class="arm-section-note">Состав, специализации и участники диссертационных советов.</p>', unsafe_allow_html=True)
    councils = api("GET", "/api/councils") or []
    members = api("GET", "/api/members") or []
    council_tab, member_tab = st.tabs([f"Советы · {len(councils)}", f"Члены совета · {len(members)}"])
    with council_tab:
        if councils:
            st.dataframe(councils, width="stretch", hide_index=True)
        else:
            st.info("Советов пока нет.")
        with st.expander("Добавить совет"):
            with st.form("create_council"):
                number = st.text_input("Номер совета", placeholder="Д 999.006.01")
                name = st.text_input("Название", placeholder="Совет по цифровой экономике")
                department = st.text_input("Подразделение", placeholder="Кафедра информационных систем")
                if st.form_submit_button("Создать совет", type="primary"):
                    result = api("POST", "/api/councils", json={"number": number, "name": name, "department": department})
                    if result:
                        st.success("Совет добавлен")
                        st.rerun()
    with member_tab:
        if members:
            st.dataframe(members, width="stretch", hide_index=True)
        else:
            st.info("Состав пока не заполнен.")
        specialties = api("GET", "/api/specialties") or []
        with st.expander("Добавить члена совета"):
            if specialties:
                with st.form("create_member"):
                    full_name = st.text_input("ФИО", placeholder="Фамилия Имя Отчество")
                    degree = st.selectbox("Учёная степень", ["doctor", "candidate"], format_func=lambda value: {"doctor": "Доктор наук", "candidate": "Кандидат наук"}[value])
                    title = st.text_input("Учёное звание", placeholder="Профессор")
                    specialty = st.selectbox("Специальность", specialties, format_func=specialty_label)
                    if st.form_submit_button("Добавить члена", type="primary"):
                        result = api("POST", "/api/members", json={"full_name": full_name, "degree": degree, "academic_title": title or None, "specialty_id": specialty["specialty_id"]})
                        if result:
                            st.success("Член совета добавлен")
                            st.rerun()

elif section == "Соискатели":
    st.title("Соискатели")
    st.markdown('<p class="arm-section-note">Карточки соискателей, контакты и искомая учёная степень.</p>', unsafe_allow_html=True)
    candidates = api("GET", "/api/candidates") or []
    specialties = api("GET", "/api/specialties") or []
    query = st.text_input("Поиск по имени или контакту", placeholder="Введите несколько букв")
    if query:
        query_lower = query.casefold()
        candidates = [row for row in candidates if query_lower in (row["full_name"] + " " + (row.get("contact_info") or "")).casefold()]
    st.caption(f"Найдено записей: {len(candidates)}")
    if candidates:
        st.dataframe(candidates, width="stretch", hide_index=True)
    else:
        st.info("По этому запросу записей нет.")
    if specialties:
        with st.expander("Добавить соискателя"):
            with st.form("create_candidate"):
                full_name = st.text_input("ФИО", placeholder="Фамилия Имя Отчество")
                degree = st.selectbox("Искомая степень", ["candidate", "doctor"], format_func=lambda value: {"doctor": "Доктор наук", "candidate": "Кандидат наук"}[value])
                contact = st.text_input("Контакт", placeholder="researcher@example.edu")
                specialty = st.selectbox("Специальность", specialties, format_func=specialty_label)
                if st.form_submit_button("Добавить соискателя", type="primary"):
                    result = api("POST", "/api/candidates", json={"full_name": full_name, "degree_sought": degree, "specialty_id": specialty["specialty_id"], "contact_info": contact or None})
                    if result:
                        st.success("Соискатель добавлен")
                        st.rerun()

elif section == "Диссертации":
    st.title("Диссертационные дела")
    st.markdown('<p class="arm-section-note">Рассмотрение научных работ и текущий статус каждого дела.</p>', unsafe_allow_html=True)
    dissertations = show_table("/api/dissertations", "Диссертационных дел пока нет.")
    candidates = api("GET", "/api/candidates") or []
    councils = api("GET", "/api/councils") or []
    specialties = api("GET", "/api/specialties") or []
    if candidates and councils and specialties:
        with st.expander("Зарегистрировать диссертационное дело"):
            with st.form("create_dissertation"):
                candidate = st.selectbox("Соискатель", candidates, format_func=lambda row: row["full_name"])
                council = st.selectbox("Совет", councils, format_func=lambda row: f"{row['number']} — {row['name']}")
                specialty = st.selectbox("Специальность", specialties, format_func=specialty_label)
                topic = st.text_input("Тема диссертации", placeholder="Полная формулировка темы")
                submitted = st.date_input("Дата подачи", value=date.today())
                if st.form_submit_button("Зарегистрировать дело", type="primary"):
                    result = api("POST", "/api/dissertations", json={"candidate_id": candidate["candidate_id"], "council_id": council["council_id"], "specialty_id": specialty["specialty_id"], "topic": topic, "submitted_at": submitted.isoformat()})
                    if result:
                        st.success("Диссертационное дело зарегистрировано")
                        st.rerun()

elif section == "Заседания":
    st.title("Заседания")
    st.markdown('<p class="arm-section-note">Расписание, регистрация явки, проверка кворума и результаты голосования.</p>', unsafe_allow_html=True)
    meetings = api("GET", "/api/meetings") or []
    if meetings:
        st.dataframe(meetings, width="stretch", hide_index=True)
    else:
        st.info("Заседаний пока нет.")
    councils = api("GET", "/api/councils") or []
    dissertations = api("GET", "/api/dissertations") or []
    with st.expander("Запланировать заседание"):
        if councils:
            with st.form("create_meeting"):
                council = st.selectbox("Совет", councils, format_func=lambda row: f"{row['number']} — {row['name']}")
                dissertation = st.selectbox("Диссертационное дело", [None] + dissertations, format_func=lambda row: "Без привязки" if row is None else f"#{row['dissertation_id']} — {row['topic']}")
                meeting_day = st.date_input("Дата", value=date.today())
                meeting_time = st.time_input("Время", value=time(10, 0))
                if st.form_submit_button("Создать заседание", type="primary"):
                    result = api("POST", "/api/meetings", json={"council_id": council["council_id"], "dissertation_id": dissertation["dissertation_id"] if dissertation else None, "meeting_date": datetime.combine(meeting_day, meeting_time).isoformat()})
                    if result:
                        st.success("Заседание запланировано")
                        st.rerun()

    if meetings:
        chosen = st.selectbox("Работа с заседанием", meetings, format_func=lambda row: f"#{row['meeting_id']} · {row['meeting_date'].replace('T', ' ')} · {row['status']}")
        council_members = api("GET", f"/api/councils/{chosen['council_id']}/members") or []
        with st.form(f"attendance_{chosen['meeting_id']}"):
            present = st.multiselect("Присутствующие члены совета", council_members, format_func=lambda row: f"{row['full_name']} ({'доктор' if row['degree'] == 'doctor' else 'кандидат'} наук)")
            if st.form_submit_button("Сохранить явку и проверить кворум", type="primary"):
                result = api("PUT", f"/api/meetings/{chosen['meeting_id']}/attendance", json={"present_member_ids": [person["member_id"] for person in present]})
                if result:
                    st.success("Кворум есть" if result["quorum_met"] else "Кворума нет")
                    st.json(result)
        if st.button("Проверить текущий кворум", key=f"quorum_{chosen['meeting_id']}"):
            result = api("GET", f"/api/meetings/{chosen['meeting_id']}/quorum")
            if result:
                st.success("Кворум есть" if result["quorum_met"] else "Кворума нет")
                st.json(result)
        with st.form(f"protocol_{chosen['meeting_id']}"):
            voters = st.multiselect("Голосующие члены совета", council_members, format_func=lambda row: row["full_name"], key=f"voters_{chosen['meeting_id']}")
            votes = {person["member_id"]: st.selectbox(f"Голос: {person['full_name']}", ["for", "against", "abstain"], format_func=lambda value: {"for": "За", "against": "Против", "abstain": "Воздержался"}[value], key=f"vote_{chosen['meeting_id']}_{person['member_id']}") for person in voters}
            if st.form_submit_button("Оформить протокол и решение", type="primary"):
                result = api("POST", f"/api/meetings/{chosen['meeting_id']}/protocol", json={"votes": votes, "created_by": 1})
                if result:
                    st.success("Протокол и решение сохранены")
                    st.json(result)
