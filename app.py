import html
from datetime import date, datetime
import altair as alt
import pandas as pd
import streamlit as st
import database as db

# Page configuration (must be the first Streamlit command)
st.set_page_config(
    page_title="TrackMyPlacement",
    page_icon="🎓",
    layout="wide",
)

# Initialize database and seed sample rows on first run
db.init_db()
db.seed_sample_data()

STATUS_OPTIONS = ["Applied", "Online Test", "Interview", "Offer", "Rejected"]
PAGES = ["Home Dashboard", "Add Application", "All Applications"]

STATUS_PILL_STYLES = {
    "Applied": ("#E0E7FF", "#3730A3"),
    "Online Test": ("#DBEAFE", "#1D4ED8"),
    "Interview": ("#FEF3C7", "#B45309"),
    "Offer": ("#DCFCE7", "#15803D"),
    "Rejected": ("#FEE2E2", "#B91C1C"),
}

# Initialize session state variables for smooth navigation and CRUD actions
if "pending_page" in st.session_state:
    st.session_state.current_page = st.session_state.pop("pending_page")
if "current_page" not in st.session_state:
    st.session_state.current_page = "Home Dashboard"
if "editing_id" not in st.session_state:
    st.session_state.editing_id = None
if "deleting_id" not in st.session_state:
    st.session_state.deleting_id = None
if "flash_message" not in st.session_state:
    st.session_state.flash_message = None

# Custom CSS matching the TrackMyPlacement Figma UI
st.markdown(
    """<style>
.block-container {
    padding-top: 2.8rem;
    padding-bottom: 1.5rem;
}
[data-testid="stSidebar"] {
    border-right: 1px solid #E2E8F0;
}
.sidebar-brand {
    font-size: 20px;
    font-weight: 700;
    color: #2563EB;
    margin-bottom: 1.2rem;
}
.page-title {
    font-size: 28px;
    font-weight: 700;
    color: #0F172A;
    margin-bottom: 0.9rem;
}
.kpi-card {
    background-color: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 10px;
    padding: 12px 10px;
    text-align: center;
    box-shadow: 0 2px 6px rgba(0, 0, 0, 0.04);
}
.kpi-label {
    font-size: 14px;
    font-weight: 500;
    color: #64748B;
    margin-bottom: 4px;
}
.kpi-value {
    font-size: 28px;
    font-weight: 700;
    margin: 0;
}
.section-card {
    background-color: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 10px;
    padding: 14px 18px;
    margin-top: 12px;
    margin-bottom: 12px;
    box-shadow: 0 2px 6px rgba(0, 0, 0, 0.04);
}
.section-heading {
    font-size: 16px;
    font-weight: 600;
    color: #0F172A;
    margin-bottom: 10px;
}
.deadline-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
    background-color: #F1F5F9;
    border-radius: 8px;
    padding: 9px 16px;
    margin-bottom: 8px;
}
.deadline-row:last-child {
    margin-bottom: 0;
}
.deadline-company {
    font-size: 15px;
    font-weight: 600;
    color: #0F172A;
    flex: 1;
}
.deadline-stage {
    flex: 1;
    text-align: center;
}
.stage-badge {
    display: inline-block;
    background-color: #FFFFFF;
    border: 1px solid #64748B;
    border-radius: 6px;
    padding: 2px 10px;
    font-size: 13px;
    font-weight: 500;
    color: #334155;
}
.deadline-date {
    font-size: 15px;
    font-weight: 600;
    color: #2563EB;
    flex: 1;
    text-align: right;
}
.table-header-cell {
    font-size: 14px;
    font-weight: 700;
    color: #0F172A;
    padding: 6px 2px;
}
.table-cell {
    font-size: 15px;
    color: #0F172A;
    padding-top: 6px;
}
.table-cell-bold {
    font-size: 15px;
    font-weight: 600;
    color: #0F172A;
    padding-top: 6px;
}
.table-cell-muted {
    font-size: 14px;
    color: #64748B;
    padding-top: 6px;
}
.status-pill {
    display: inline-block;
    padding: 4px 12px;
    border-radius: 999px;
    font-size: 13px;
    font-weight: 600;
    margin-top: 3px;
}
.row-divider {
    border: none;
    border-top: 1px solid #E2E8F0;
    margin: 8px 0;
}
.header-divider {
    border: none;
    border-top: 2px solid #E2E8F0;
    margin: 6px 0 10px 0;
}
[data-testid="stVerticalBlockBorderWrapper"] {
    background-color: #FFFFFF;
    border: 1px solid #E2E8F0 !important;
    border-radius: 10px !important;
    box-shadow: 0 2px 6px rgba(0, 0, 0, 0.04);
    padding: 12px 16px;
}
</style>""",
    unsafe_allow_html=True,
)


def go_to_page(page_name):
    """Switch active page safely and trigger a rerun."""
    st.session_state.pending_page = page_name
    st.session_state.editing_id = None
    st.session_state.deleting_id = None
    st.rerun()


def format_display_date(date_str):
    """Convert YYYY-MM-DD to a readable format like '25 Nov'."""
    if not date_str:
        return "—"
    try:
        return datetime.strptime(date_str, "%Y-%m-%d").strftime("%d %b")
    except ValueError:
        return date_str


def parse_date_safe(date_str):
    """Parse YYYY-MM-DD into a Python date object, or return None if empty."""
    if not date_str:
        return None
    try:
        return datetime.strptime(date_str, "%Y-%m-%d").date()
    except ValueError:
        return None


def format_package(package_val):
    """Format package numbers cleanly (e.g., 3.6 LPA, 4.0 LPA, 4.25 LPA)."""
    if package_val is None or package_val == "":
        return "—"
    try:
        num = float(package_val)
        if round(num * 10, 5) == int(round(num * 10, 5)):
            return f"{num:.1f} LPA"
        return f"{num:.2f} LPA"
    except (ValueError, TypeError):
        return str(package_val)


def render_status_pill(status_text):
    """Return compact HTML for a colored status pill badge."""
    bg_color, text_color = STATUS_PILL_STYLES.get(status_text, ("#F1F5F9", "#334155"))
    safe_text = html.escape(str(status_text))
    return (
        f'<span class="status-pill" '
        f'style="background-color: {bg_color}; color: {text_color};">'
        f'{safe_text}</span>'
    )


def render_home_dashboard():
    """Render Screen 1: Home Dashboard using live database records."""
    st.markdown('<div class="page-title">Home Dashboard</div>', unsafe_allow_html=True)

    applications = db.get_all_applications()

    total_applied = len(applications)
    in_progress = sum(
        1 for app in applications if app[4] in ("Applied", "Online Test", "Interview")
    )
    offers = sum(1 for app in applications if app[4] == "Offer")
    rejected = sum(1 for app in applications if app[4] == "Rejected")

    # 1. Four Summary Cards
    col1, col2, col3, col4 = st.columns(4, gap="medium")
    kpi_items = [
        (col1, "Total Applied", total_applied, "#0F172A"),
        (col2, "In Progress", in_progress, "#2563EB"),
        (col3, "Offers", offers, "#16A34A"),
        (col4, "Rejected", rejected, "#DC2626"),
    ]
    for col, label, value, color in kpi_items:
        with col:
            st.markdown(
                f'<div class="kpi-card">'
                f'<div class="kpi-label">{label}</div>'
                f'<div class="kpi-value" style="color: {color};">{value}</div>'
                f'</div>',
                unsafe_allow_html=True,
            )

    # 2. Upcoming Deadlines Section
    deadlines = [app for app in applications if app[6] and app[6].strip() != ""]
    deadlines.sort(key=lambda item: item[6])

    rows_html = ""
    if deadlines:
        for app in deadlines:
            company = html.escape(str(app[1]))
            status = html.escape(str(app[4]))
            date_label = html.escape(format_display_date(app[6]))
            rows_html += (
                f'<div class="deadline-row">'
                f'<div class="deadline-company">{company}</div>'
                f'<div class="deadline-stage"><span class="stage-badge">{status}</span></div>'
                f'<div class="deadline-date">{date_label}</div>'
                f'</div>'
            )
    else:
        rows_html = '<p style="color: #64748B;">No upcoming deadlines scheduled.</p>'

    st.markdown(
        f'<div class="section-card">'
        f'<div class="section-heading">Upcoming Deadlines</div>'
        f'{rows_html}'
        f'</div>',
        unsafe_allow_html=True,
    )

    # 3. Application Status Summary Bar Chart
    with st.container(border=True):
        st.markdown(
            '<div class="section-heading">Application Status Summary</div>',
            unsafe_allow_html=True,
        )

        colors = ["#2563EB", "#60A5FA", "#93C5FD", "#16A34A", "#DC2626"]
        counts = [sum(1 for app in applications if app[4] == s) for s in STATUS_OPTIONS]
        max_count = max(counts) if counts else 1

        chart_df = pd.DataFrame({"Status": STATUS_OPTIONS, "Count": counts})

        bars = (
            alt.Chart(chart_df)
            .mark_bar(cornerRadiusTopLeft=8, cornerRadiusTopRight=8, size=55)
            .encode(
                x=alt.X(
                    "Status:N",
                    sort=STATUS_OPTIONS,
                    axis=alt.Axis(labelAngle=0, title=None, labelFontSize=13),
                ),
                y=alt.Y(
                    "Count:Q",
                    axis=None,
                    scale=alt.Scale(domain=[0, max_count + 1]),
                ),
                color=alt.Color(
                    "Status:N",
                    scale=alt.Scale(domain=STATUS_OPTIONS, range=colors),
                    legend=None,
                ),
                tooltip=["Status", "Count"],
            )
        )

        labels = bars.mark_text(
            dy=-10,
            fontSize=14,
            fontWeight="bold",
            color="#0F172A",
        ).encode(text="Count:Q")

        chart = (
            (bars + labels)
            .properties(height=175, background="#FFFFFF")
            .configure_view(strokeWidth=0)
        )
        st.altair_chart(chart, use_container_width=True)


def render_add_application():
    """Render Screen 2: Add New Application Form."""
    st.markdown('<div class="page-title">Add New Application</div>', unsafe_allow_html=True)

    with st.container(border=True):
        with st.form("add_application_form", clear_on_submit=False, border=False):
            # Row 1: Company Name & Job Role
            r1_col1, r1_col2 = st.columns(2, gap="large")
            with r1_col1:
                company_name = st.text_input(
                    "Company Name *",
                    placeholder="e.g. TCS, Infosys",
                )
            with r1_col2:
                job_role = st.text_input(
                    "Job Role *",
                    placeholder="e.g. Software Engineer",
                )

            # Row 2: Package (LPA) & Current Status
            r2_col1, r2_col2 = st.columns(2, gap="large")
            with r2_col1:
                package_lpa = st.number_input(
                    "Package (LPA)",
                    min_value=0.0,
                    max_value=100.0,
                    value=4.5,
                    step=0.25,
                    format="%.2f",
                )
            with r2_col2:
                status = st.selectbox("Current Status", STATUS_OPTIONS, index=0)

            # Row 3: Applied Date & Next Round / Deadline
            r3_col1, r3_col2 = st.columns(2, gap="large")
            with r3_col1:
                applied_date = st.date_input("Applied Date", value=date.today())
            with r3_col2:
                next_deadline = st.date_input(
                    "Next Round / Deadline (Optional)",
                    value=None,
                )

            # Row 4: Notes / Important Links
            notes = st.text_area(
                "Notes / Important Links",
                placeholder="Add test syllabus, portal link, or interview topics...",
                height=110,
            )

            # Row 5: Action Buttons aligned to the right
            spacer, cancel_col, save_col = st.columns([4, 1, 1.4])
            with cancel_col:
                cancel_clicked = st.form_submit_button("Cancel", use_container_width=True)
            with save_col:
                save_clicked = st.form_submit_button(
                    "Save Application",
                    type="primary",
                    use_container_width=True,
                )

        if cancel_clicked:
            go_to_page("Home Dashboard")

        if save_clicked:
            clean_company = company_name.strip()
            clean_role = job_role.strip()

            if not clean_company or not clean_role:
                st.error("Please enter both Company Name and Job Role before saving.")
            else:
                applied_str = applied_date.strftime("%Y-%m-%d") if applied_date else ""
                deadline_str = next_deadline.strftime("%Y-%m-%d") if next_deadline else ""

                db.add_application(
                    company_name=clean_company,
                    job_role=clean_role,
                    package_lpa=round(float(package_lpa), 2),
                    status=status,
                    applied_date=applied_str,
                    next_deadline=deadline_str,
                    notes=notes.strip(),
                )
                st.session_state.flash_message = (
                    f"Saved application for {clean_company} ({clean_role})."
                )
                go_to_page("All Applications")


def render_all_applications():
    """Render Screen 3: All Applications Table with Search, Filter, Edit & Delete."""
    # Top Heading + Add New Button
    head_col, btn_col = st.columns([4.5, 1.2])
    with head_col:
        st.markdown('<div class="page-title">All Applications</div>', unsafe_allow_html=True)
    with btn_col:
        st.write("")
        if st.button("+ Add New", type="primary", use_container_width=True):
            go_to_page("Add Application")

    # Show success notification after saving, updating, or deleting
    if st.session_state.flash_message:
        st.success(st.session_state.flash_message)
        st.session_state.flash_message = None

    applications = db.get_all_applications()

    # Inline Edit Form Panel (appears when user clicks Edit on a row)
    if st.session_state.editing_id is not None:
        target_app = next(
            (app for app in applications if app[0] == st.session_state.editing_id),
            None,
        )
        if target_app:
            with st.container(border=True):
                st.markdown(
                    f'<div class="section-heading">Edit Application: {html.escape(str(target_app[1]))}</div>',
                    unsafe_allow_html=True,
                )
                with st.form("edit_application_form", border=False):
                    e1_c1, e1_c2 = st.columns(2, gap="large")
                    with e1_c1:
                        edit_company = st.text_input("Company Name *", value=target_app[1])
                    with e1_c2:
                        edit_role = st.text_input("Job Role *", value=target_app[2])

                    e2_c1, e2_c2 = st.columns(2, gap="large")
                    with e2_c1:
                        default_pkg = float(target_app[3]) if target_app[3] is not None else 0.0
                        edit_package = st.number_input(
                            "Package (LPA)",
                            min_value=0.0,
                            max_value=100.0,
                            value=default_pkg,
                            step=0.25,
                            format="%.2f",
                        )
                    with e2_c2:
                        current_status_idx = (
                            STATUS_OPTIONS.index(target_app[4])
                            if target_app[4] in STATUS_OPTIONS
                            else 0
                        )
                        edit_status = st.selectbox(
                            "Current Status",
                            STATUS_OPTIONS,
                            index=current_status_idx,
                        )

                    e3_c1, e3_c2 = st.columns(2, gap="large")
                    with e3_c1:
                        edit_applied = st.date_input(
                            "Applied Date",
                            value=parse_date_safe(target_app[5]) or date.today(),
                        )
                    with e3_c2:
                        edit_deadline = st.date_input(
                            "Next Round / Deadline (Optional)",
                            value=parse_date_safe(target_app[6]),
                        )

                    edit_notes = st.text_area(
                        "Notes / Important Links",
                        value=target_app[7] or "",
                        height=90,
                    )

                    sp, c_col, s_col = st.columns([4, 1, 1.4])
                    with c_col:
                        cancel_edit = st.form_submit_button("Cancel", use_container_width=True)
                    with s_col:
                        save_edit = st.form_submit_button(
                            "Save Changes",
                            type="primary",
                            use_container_width=True,
                        )

                if cancel_edit:
                    st.session_state.editing_id = None
                    st.rerun()

                if save_edit:
                    if not edit_company.strip() or not edit_role.strip():
                        st.error("Company Name and Job Role cannot be empty.")
                    else:
                        db.update_application(
                            app_id=target_app[0],
                            company_name=edit_company.strip(),
                            job_role=edit_role.strip(),
                            package_lpa=round(float(edit_package), 2),
                            status=edit_status,
                            applied_date=edit_applied.strftime("%Y-%m-%d") if edit_applied else "",
                            next_deadline=edit_deadline.strftime("%Y-%m-%d") if edit_deadline else "",
                            notes=edit_notes.strip(),
                        )
                        st.session_state.editing_id = None
                        st.session_state.flash_message = (
                            f"Updated application for {edit_company.strip()}."
                        )
                        st.rerun()

    # Inline Delete Confirmation Panel (prevents accidental deletion)
    if st.session_state.deleting_id is not None:
        del_app = next(
            (app for app in applications if app[0] == st.session_state.deleting_id),
            None,
        )
        if del_app:
            with st.container(border=True):
                st.warning(
                    f"Are you sure you want to permanently delete **{del_app[1]} — {del_app[2]}**?"
                )
                d_sp, d_cancel, d_confirm = st.columns([4, 1, 1.3])
                with d_cancel:
                    if st.button("Cancel", key="cancel_del", use_container_width=True):
                        st.session_state.deleting_id = None
                        st.rerun()
                with d_confirm:
                    if st.button(
                        "Yes, Delete",
                        key="confirm_del",
                        type="primary",
                        use_container_width=True,
                    ):
                        db.delete_application(del_app[0])
                        st.session_state.deleting_id = None
                        st.session_state.flash_message = f"Deleted application for {del_app[1]}."
                        st.rerun()

    # Search Bar & Status Filter Row
    search_col, filter_col = st.columns([3.8, 1.4], gap="medium")
    with search_col:
        search_query = st.text_input(
            "Search",
            placeholder="🔍 Search by company or role...",
            label_visibility="collapsed",
        )
    with filter_col:
        status_filter = st.selectbox(
            "Status Filter",
            ["Status: All"] + STATUS_OPTIONS,
            label_visibility="collapsed",
        )

    # Apply live search and status filters
    query_lower = search_query.strip().lower()
    selected_status = status_filter.replace("Status: ", "")

    filtered_apps = []
    for app in applications:
        matches_search = (
            query_lower in str(app[1]).lower()
            or query_lower in str(app[2]).lower()
            or query_lower in str(app[7] or "").lower()
        )
        matches_status = selected_status == "All" or app[4] == selected_status
        if matches_search and matches_status:
            filtered_apps.append(app)

    # Applications Table Card
    with st.container(border=True):
        col_widths = [1.4, 1.8, 1.0, 1.3, 1.1, 1.5]
        headers = ["Company", "Role", "Package", "Status", "Next Deadline", "Action"]

        header_cols = st.columns(col_widths)
        for h_col, title in zip(header_cols, headers):
            h_col.markdown(
                f'<div class="table-header-cell">{title}</div>',
                unsafe_allow_html=True,
            )
        st.markdown('<hr class="header-divider">', unsafe_allow_html=True)

        if not filtered_apps:
            st.info("No matching applications found. Try clearing your search or adding a new application.")
        else:
            for idx, app in enumerate(filtered_apps):
                app_id, company, role, pkg, status, _, deadline, _ = app
                c1, c2, c3, c4, c5, c6 = st.columns(col_widths)

                c1.markdown(
                    f'<div class="table-cell-bold">{html.escape(str(company))}</div>',
                    unsafe_allow_html=True,
                )
                c2.markdown(
                    f'<div class="table-cell">{html.escape(str(role))}</div>',
                    unsafe_allow_html=True,
                )
                c3.markdown(
                    f'<div class="table-cell">{html.escape(format_package(pkg))}</div>',
                    unsafe_allow_html=True,
                )
                c4.markdown(render_status_pill(status), unsafe_allow_html=True)

                deadline_display = format_display_date(deadline)
                deadline_class = "table-cell" if deadline_display != "—" else "table-cell-muted"
                c5.markdown(
                    f'<div class="{deadline_class}">{html.escape(deadline_display)}</div>',
                    unsafe_allow_html=True,
                )

                with c6:
                    b_edit, b_del = st.columns(2, gap="small")
                    with b_edit:
                        if st.button("Edit", key=f"edit_{app_id}", use_container_width=True):
                            st.session_state.editing_id = app_id
                            st.session_state.deleting_id = None
                            st.rerun()
                    with b_del:
                        if st.button("Delete", key=f"del_{app_id}", use_container_width=True):
                            st.session_state.deleting_id = app_id
                            st.session_state.editing_id = None
                            st.rerun()

                if idx < len(filtered_apps) - 1:
                    st.markdown('<hr class="row-divider">', unsafe_allow_html=True)


# Left Sidebar Navigation
with st.sidebar:
    st.markdown('<div class="sidebar-brand">🎓 TrackMyPlacement</div>', unsafe_allow_html=True)
    selected_page = st.radio(
        "Navigation",
        PAGES,
        key="current_page",
        label_visibility="collapsed",
    )

# Route to the active screen
if selected_page == "Home Dashboard":
    render_home_dashboard()
elif selected_page == "Add Application":
    render_add_application()
else:
    render_all_applications()