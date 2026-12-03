import asyncio
from datetime import datetime
import os
from urllib.parse import quote
import flet as ft

NAVY = "#0F172A"
NAVY_DARK = "#0B1220"
EMERALD = "#059669"
EMERALD_DARK = "#065F46"
MINT_BG = "#DCFCE7"
MINT_TEXT = "#166534"
BLUE_BG = "#DBEAFE"
BLUE_TEXT = "#1E40AF"
AMBER_BG = "#FEF3C7"
AMBER_TEXT = "#92400E"
RED_BG = "#FEE2E2"
RED_TEXT = "#B91C1C"
GRAY_BG = "#F1F5F9"
CANVAS = "#F8FAFC"
WHITE = "#FFFFFF"
BORDER = "#E2E8F0"
TEXT_MUTED = "#64748B"


def box_border(color: str, width: float = 1):
    """Return a uniform border across all four sides."""
    side = ft.BorderSide(width, color)
    return ft.Border(top=side, bottom=side, left=side, right=side)


def status_pill(status: str):
    """Return a compact aligned status badge."""
    if status in ["Paid", "Approved", "Active", "Open", "Pre-Approved", "Inside Campus"]:
        bg, fg = MINT_BG, MINT_TEXT
    elif status in ["Partial", "Pending", "Closed", "Checked Out"]:
        bg, fg = BLUE_BG if status in ["Partial", "Checked Out"] else AMBER_BG, BLUE_TEXT if status in ["Partial", "Checked Out"] else AMBER_TEXT
    elif status in ["Unpaid", "Rejected", "Inactive", "Disabled"]:
        bg, fg = RED_BG, RED_TEXT
    else:
        bg, fg = GRAY_BG, TEXT_MUTED

    return ft.Container(
        bgcolor=bg,
        padding=ft.Padding(8, 3, 8, 3),
        border_radius=12,
        alignment=ft.Alignment(0, 0),
        content=ft.Text(status, size=10, weight=ft.FontWeight.BOLD, color=fg),
    )


def get_downloads_dir() -> str:
    """Resolve the device or desktop Downloads folder path."""
    android_dl = "/storage/emulated/0/Download"
    if os.path.isdir(android_dl):
        return android_dl
    pc_dl = os.path.join(os.path.expanduser("~"), "Downloads")
    os.makedirs(pc_dl, exist_ok=True)
    return pc_dl


def save_to_downloads(filename: str, content: str, on_toast):
    """Write a report or CSV directly to the system Downloads folder."""
    safe_name = os.path.basename(filename or "PARISAR_Report.txt")
    target = os.path.join(get_downloads_dir(), safe_name)
    try:
        with open(target, "w", encoding="utf-8") as f:
            f.write(content)
        on_toast(f"Downloaded to Downloads: {safe_name}")
    except Exception as exc:
        on_toast(f"Download failed: {exc}", True)


async def send_whatsapp_direct(page: ft.Page, phone: str, message: str, on_toast):
    """Launch WhatsApp chat directly for a target recipient phone number."""
    digits = "".join([c for c in (phone or "") if c.isdigit()])
    if len(digits) == 10:
        digits = f"91{digits}"
    elif digits.startswith("0") and len(digits) == 11:
        digits = f"91{digits[1:]}"
    encoded = quote(message or "Hello from PARISAR")
    url = f"https://wa.me/{digits}?text={encoded}" if digits else f"https://wa.me/?text={encoded}"
    try:
        res = await page.launch_url(url)
        if res is False:
            on_toast("Unable to launch WhatsApp. Verify phone number and app.", True)
        else:
            on_toast("Opening WhatsApp directly...")
    except Exception:
        on_toast("Error while launching WhatsApp.", True)


def render_admin_app(page: ft.Page, admin_name: str, flat_no: str, society: str, on_logout):
    """Render the Managing Committee Admin workspace."""
    page.clean()
    page.bgcolor = CANVAS
    page.scroll = None

    state = {
        "section": "Overview",
        "nav_stack": ["Overview"],
        "drawer_open": False,
        "show_generate_modal": False,
        "rules_locked": False,
        "admin_name": admin_name or "Rajeshwari Deshmukh",
        "flat_no": flat_no or "A-101",
        "society": society or "Florencia Residency CHS Ltd.",
        "password": "admin123",
        "billing_filter": "All",
        "member_search": "",
        "visitor_search": "",
        "visitor_status_filter": "All Statuses",
        "categories": [
            "Security Services",
            "Housekeeping & Sanitation",
            "Electricity (Common Area & Lifts)",
            "Water Supply & Tankers",
            "Lift & Elevator AMC",
            "Garden & Landscaping",
            "General Repairs & Plumbing",
            "CA Audit & Legal Fees",
            "DG Set & Diesel Backup",
            "STP & Waste Management",
            "Fire Safety & Equipment AMC",
            "Clubhouse & Pool Upkeep",
            "Society Staff Salaries",
            "Insurance & Statutory Taxes",
            "Festivals, AGM & Miscellaneous",
        ],
        "bank_rules": {
            "bank_name": "HDFC Bank Ltd.",
            "ifsc": "HDFC0001824",
            "account_name": "Florencia Residency Co-op Housing Society Ltd.",
            "account_no": "50200048291044",
            "upi_id": "florencia.chs@hdfcbank",
            "payee_name": "Florencia Residency CHS",
            "qr_custom_ref": "UPI://PAY?PA=florencia.chs@hdfcbank&PN=FlorenciaResidencyCHS",
            "monthly_fee": "4500",
            "monthly_due": "10",
            "quarterly_fee": "13200",
            "quarterly_due": "10",
            "half_fee": "26000",
            "half_due": "15",
            "yearly_fee": "50000",
            "yearly_due": "20",
            "penalty_mode": "Per Day Overdue (₹ / day)",
            "penalty_rate": "25",
            "grace_days": "5",
        },
        "guards": [
            {
                "name": "Mahesh Bhosale",
                "gate": "Main Entrance Gate 1",
                "mobile": "9823099001",
                "pin": "1234",
                "shift": "Morning",
                "status": "Active",
            },
            {
                "name": "Raju Yadav",
                "gate": "Service & Delivery Gate 2",
                "mobile": "9823099002",
                "pin": "5678",
                "shift": "Evening",
                "status": "Active",
            },
        ],
        "visitor_logs": [
            {
                "flat": "A-502",
                "visitor": "Rohan Mehta",
                "vehicle": "MH12 TR 4821",
                "category": "GUEST",
                "entry_valid": "Valid 25 Nov 2026",
                "exit": "—",
                "status": "Pre-Approved",
            },
            {
                "flat": "A-502",
                "visitor": "Santosh Kumar",
                "vehicle": "Amazon Logistics",
                "category": "DELIVERY",
                "entry_valid": "01 Dec 2026, 04:42 PM",
                "exit": "01 Dec 2026, 04:42 PM",
                "status": "Checked Out",
            },
            {
                "flat": "B-204",
                "visitor": "Imran Shaikh",
                "vehicle": "Urban Company AC Technician",
                "category": "SERVICE",
                "entry_valid": "20 Nov 2026, 02:05 PM",
                "exit": "—",
                "status": "Inside Campus",
            },
        ],
        "pending_upi": [
            {
                "id": "UPI-1",
                "flat": "B-803",
                "amount": 4500,
                "date": "19 Nov 2026",
                "mode": "UPI",
                "utr": "UTR632310948271",
            }
        ],
        "invoices": [
            {"flat": "A-502", "title": "Nov 2026 Maintenance", "due": "10 Nov 2026", "total": 4625, "paid": 0, "status": "Unpaid", "phone": "9823011002"},
            {"flat": "A-502", "title": "Oct 2026 Maintenance", "due": "10 Oct 2026", "total": 4500, "paid": 2500, "status": "Partial", "phone": "9823011002"},
            {"flat": "A-502", "title": "Sep 2026 Maintenance", "due": "10 Sep 2026", "total": 4500, "paid": 4500, "status": "Paid", "phone": "9823011002"},
            {"flat": "B-204", "title": "Nov 2026 Maintenance", "due": "10 Nov 2026", "total": 4500, "paid": 4500, "status": "Paid", "phone": "9823011004"},
            {"flat": "B-803", "title": "Nov 2026 Maintenance", "due": "10 Nov 2026", "total": 4500, "paid": 4500, "status": "Paid", "phone": "9823011005"},
            {"flat": "C-301", "title": "Q3 FY26-27 Maintenance", "due": "10 Nov 2026", "total": 13200, "paid": 13200, "status": "Paid", "phone": "9823011006"},
        ],
        "members": [
            {"flat": "A-101", "wing": "A", "name": "Rajeshwari Deshmukh", "email": "admin@florencia.in", "mobile": "9823011001", "role": "Committee Admin", "occupancy": "Owner", "password": "admin123", "status": "Active"},
            {"flat": "A-502", "wing": "A", "name": "Aarav Kulkarni", "email": "aarav@florencia.in", "mobile": "9823011002", "role": "Resident", "occupancy": "Owner", "password": "password123", "status": "Active"},
            {"flat": "A-502", "wing": "A", "name": "Meera Kulkarni", "email": "meera@florencia.in", "mobile": "9823011009", "role": "Resident", "occupancy": "Owner", "password": "password123", "status": "Active"},
            {"flat": "B-204", "wing": "B", "name": "Vikramaditya Joshi", "email": "vikram@florencia.in", "mobile": "9823011004", "role": "Resident", "occupancy": "Owner", "password": "password123", "status": "Active"},
            {"flat": "B-803", "wing": "B", "name": "Neha Patwardhan", "email": "neha@florencia.in", "mobile": "9823011005", "role": "Resident", "occupancy": "Tenant", "password": "password123", "status": "Active"},
            {"flat": "C-301", "wing": "C", "name": "Suresh Menon", "email": "suresh@florencia.in", "mobile": "9823011006", "role": "Resident", "occupancy": "Owner", "password": "password123", "status": "Active"},
        ],
        "expenses": [
            {"date": "05 Nov 2026", "category": "Security Services", "title": "November Guard Agency Retainer (6 Guards)", "vendor": "Raksha Shield Security Pvt. Ltd.", "ref": "INV-RS-2026-1104", "amount": 96000},
            {"date": "12 Nov 2026", "category": "Electricity (Common Area & Lifts)", "title": "MSEDCL Common Area & Lift Electricity Bill", "vendor": "MSEDCL Pune", "ref": "MSEDCL-4918273", "amount": 42850},
            {"date": "14 Nov 2026", "category": "Lift & Elevator AMC", "title": "KONE Passenger Lift Quarterly AMC", "vendor": "KONE Elevator India Pvt. Ltd.", "ref": "CHQ-004819", "amount": 28500},
            {"date": "16 Nov 2026", "category": "Housekeeping & Sanitation", "title": "Housekeeping & Garbage Segregation Staff", "vendor": "Swachh Facility Services", "ref": "SFS-26-889", "amount": 34000},
            {"date": "22 Oct 2026", "category": "CA Audit & Legal Fees", "title": "Statutory Cooperative Audit & ITR Filing", "vendor": "M/s Deshpande & Associates CA", "ref": "CA-FY2526-09", "amount": 18000},
        ],
        "bookings": [
            {"title": "Multipurpose Community Hall • Flat A-502 (Aarav Kulkarni)", "slot": "02 Dec 2026 • 05:00 PM – 10:00 PM • 40 guests • Fee ₹2,000", "purpose": "Family Function", "remark": "", "status": "Pending"},
            {"title": "Clubhouse Banquet Hall • Flat A-502 (Aarav Kulkarni)", "slot": "02 Dec 2026 • 09:00 AM – 01:00 PM • 40 guests • Fee ₹3,500", "purpose": "Get-Together", "remark": "", "status": "Pending"},
            {"title": "Clubhouse Banquet Hall • Flat A-502 (Aarav Kulkarni)", "slot": "06 Dec 2026 • 05:00 PM – 10:00 PM • 45 guests • Fee ₹3,500", "purpose": "Parents 35th Anniversary Dinner", "remark": "Approved", "status": "Approved"},
            {"title": "Terrace Party Lawn • Flat B-204 (Vikramaditya Joshi)", "slot": "12 Dec 2026 • 06:00 PM – 10:30 PM • 60 guests • Fee ₹4,500", "purpose": "Daughter 5th Birthday Celebration", "remark": "", "status": "Pending"},
        ],
        "polls": [
            {"title": "AGM Resolution 04: Rooftop 40 kW Solar Net-Metering Plant", "meta": "3 flat votes • Closes 30 Nov 2026", "status": "Open"},
            {"title": "EV Charging Policy in Stilt Parking Bays", "meta": "0 flat votes • Closes 05 Dec 2026", "status": "Open"},
        ],
        "notices": [
            {"tag": "AGM • 18 NOV 2026", "title": "Annual General Meeting (AGM) — Sunday, 29 Nov 2026 at 10:30 AM", "body": "All flat owners are requested to attend the FY 2026–27 AGM in the Clubhouse Banquet Hall."},
            {"tag": "MAINTENANCE • 19 NOV 2026", "title": "Overhead Water Tank Cleaning — Wing B", "body": "Scheduled chlorination and cleaning of Wing B overhead tank on Saturday, 21 Nov 2026."},
        ],
        "notifications": [],
        "csv_editor": "Flat Number,Invoice Title,Due Date,Base Amount,Penalty Amount,Amount Paid,Payment Date,Payment Mode,Ref / Notes",
    }

    def toast(msg: str, is_error: bool = False):
        """Display a floating status banner."""
        sb = ft.SnackBar(
            content=ft.Text(msg, size=11, color=WHITE, weight=ft.FontWeight.BOLD),
            bgcolor=RED_TEXT if is_error else EMERALD_DARK,
            behavior=ft.SnackBarBehavior.FLOATING,
            margin=10,
        )
        page.overlay.append(sb)
        sb.open = True
        page.update()

    def total_collections() -> int:
        """Compute total collected amount across paid invoices."""
        return sum(inv["paid"] for inv in state["invoices"] if inv["paid"] > 0 and inv["status"] == "Paid")

    def total_expenses() -> int:
        """Compute total logged society expenses."""
        return sum(x["amount"] for x in state["expenses"])

    def total_outstanding() -> int:
        """Compute total pending maintenance balance."""
        return sum(max(0, inv["total"] - inv["paid"]) for inv in state["invoices"])

    def pending_bookings_count() -> int:
        """Return count of pending facility booking requests."""
        return sum(1 for b in state["bookings"] if b["status"] == "Pending")

    def build_ca_audit_text() -> str:
        """Generate structured CA audit summary text."""
        lines = [
            "==========================================================",
            f"PARISAR® AUTO-GENERATED CA AUDIT SUMMARY ({state['society']})",
            f"Generated On: {datetime.now().strftime('%d %b %Y, %I:%M %p')}",
            "==========================================================",
            f"Total Invoiced Amount : ₹{sum(i['total'] for i in state['invoices']):,}",
            f"Total Collected (Paid): ₹{sum(i['paid'] for i in state['invoices']):,}",
            f"Total Outstanding Dues: ₹{total_outstanding():,}",
            f"Total Society Expenses: ₹{total_expenses():,}",
            f"Active Members / Flats: {len(state['members'])}",
            "",
            "--- EXPENSE VOUCHERS ---",
        ]
        for x in state["expenses"]:
            lines.append(f"{x['date']} | {x['category']} | {x['title']} | {x['vendor']} | {x['ref']} | ₹{x['amount']:,}")
        lines.append("")
        lines.append("--- MAINTENANCE INVOICES ---")
        for i in state["invoices"]:
            lines.append(f"Flat {i['flat']} | {i['title']} | Due {i['due']} | Total ₹{i['total']:,} | Paid ₹{i['paid']:,} | {i['status']}")
        return "\n".join(lines)

    def auto_generate_ca_audit(save_file: bool = False):
        """Refresh CA audit summary and optionally save directly to Downloads."""
        report_txt = build_ca_audit_text()
        if save_file:
            save_to_downloads("PARISAR_CA_Audit_Summary.txt", report_txt, toast)
        else:
            toast("CA Audit Summary auto-updated.")

    def go_section(sec: str):
        """Switch active committee section with safe navigation history."""
        state["section"] = sec
        state["drawer_open"] = False
        state["show_generate_modal"] = False
        if not state["nav_stack"] or state["nav_stack"][-1] != sec:
            state["nav_stack"].append(sec)
        refresh()

    def handle_back():
        """Handle back actions without exiting the application unexpectedly."""
        if state["show_generate_modal"]:
            state["show_generate_modal"] = False
            refresh()
            return
        if state["drawer_open"]:
            state["drawer_open"] = False
            refresh()
            return
        if len(state["nav_stack"]) > 1:
            state["nav_stack"].pop()
            state["section"] = state["nav_stack"][-1]
            refresh()
            return
        if state["section"] != "Overview":
            state["section"] = "Overview"
            state["nav_stack"] = ["Overview"]
            refresh()
        else:
            toast("Already on Committee Overview.")

    page.on_view_pop = lambda e: handle_back()
    page.on_keyboard_event = lambda e: handle_back() if e.key in ["Escape", "BrowserBack", "GoBack"] else None

    # ==========================================
    # GENERATE BILL MODAL
    # ==========================================
    def build_generate_bill_modal():
        """Build modal for generating bulk or flat-specific invoices."""
        tf_title = ft.TextField(value="Dec 2026 Maintenance", label="Invoice Title", text_size=12, border_radius=9, bgcolor=WHITE, border_color=BORDER)
        dd_cycle = ft.Dropdown(
            value="Monthly",
            label="Billing Cycle",
            text_size=11,
            border_radius=9,
            bgcolor=WHITE,
            border_color=BORDER,
            options=[
                ft.dropdown.Option("Monthly"),
                ft.dropdown.Option("Quarterly"),
                ft.dropdown.Option("Half-Yearly"),
                ft.dropdown.Option("Full Year"),
            ],
        )
        tf_due = ft.TextField(value="10-12-2026", label="Due Date", text_size=12, border_radius=9, bgcolor=WHITE, border_color=BORDER)
        tf_base = ft.TextField(value=state["bank_rules"]["monthly_fee"], label="Base Amount (₹)", keyboard_type=ft.KeyboardType.NUMBER, text_size=12, border_radius=9, bgcolor=WHITE, border_color=BORDER)
        tf_pen = ft.TextField(value="0", label="Arrears / Penalty (₹)", keyboard_type=ft.KeyboardType.NUMBER, text_size=12, border_radius=9, bgcolor=WHITE, border_color=BORDER)
        tf_target = ft.TextField(hint_text="E.G. A-502 OR LEAVE EMPTY FOR BULK BILLING", label="Target Flat (Leave blank for ALL flats)", text_size=11, border_radius=9, bgcolor=WHITE, border_color=BORDER)

        def create_bills_action(e):
            title_val = (tf_title.value or "Monthly Maintenance").strip()
            due_val = (tf_due.value or "10-12-2026").strip()
            try:
                base_val = int(float((tf_base.value or "0").strip()))
                pen_val = int(float((tf_pen.value or "0").strip()))
            except Exception:
                toast("Enter valid numeric amounts.", True)
                return

            tot_val = max(0, base_val + pen_val)
            target_flat = (tf_target.value or "").strip().upper()
            flats_list = [target_flat] if target_flat else sorted({m["flat"] for m in state["members"] if m["flat"] != state["flat_no"]}) or ["A-502"]

            for fl in flats_list:
                m_obj = next((m for m in state["members"] if m["flat"] == fl), None)
                state["invoices"].insert(
                    0,
                    {
                        "flat": fl,
                        "title": title_val,
                        "due": due_val,
                        "total": tot_val,
                        "paid": 0,
                        "status": "Unpaid",
                        "phone": m_obj["mobile"] if m_obj else "",
                    },
                )

            notif_msg = f"New Bill '{title_val}' (₹{tot_val:,}) generated for {len(flats_list)} flat(s)."
            state["notifications"].insert(0, notif_msg)
            auto_generate_ca_audit(save_file=False)
            state["show_generate_modal"] = False
            toast(f"{notif_msg} Residents notified & CA Audit updated.")
            refresh()

        card = ft.Container(
            bgcolor=WHITE,
            border_radius=14,
            padding=14,
            border=box_border(BORDER, 1),
            content=ft.Column(
                spacing=8,
                scroll=ft.ScrollMode.AUTO,
                controls=[
                    ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        controls=[
                            ft.Row(
                                spacing=6,
                                controls=[
                                    ft.Icon(name="receipt_long", size=16, color=NAVY),
                                    ft.Text("Generate Maintenance Invoices", size=14, weight=ft.FontWeight.BOLD, color=NAVY),
                                ],
                            ),
                            ft.IconButton(icon="close", icon_size=16, on_click=lambda e: (state.update({"show_generate_modal": False}), refresh())),
                        ],
                    ),
                    ft.Text(f"Create cycle bills for {state['society']} ({len(state['members'])} accounts)", size=10, weight=ft.FontWeight.W_600, color=TEXT_MUTED),
                    tf_title,
                    dd_cycle,
                    tf_due,
                    ft.Row(spacing=8, controls=[ft.Container(expand=True, content=tf_base), ft.Container(expand=True, content=tf_pen)]),
                    tf_target,
                    ft.Row(
                        spacing=8,
                        controls=[
                            ft.OutlinedButton(
                                content=ft.Text("Close", size=11, weight=ft.FontWeight.BOLD, color=NAVY),
                                expand=True,
                                height=38,
                                on_click=lambda e: (state.update({"show_generate_modal": False}), refresh()),
                            ),
                            ft.ElevatedButton(
                                content=ft.Text("Generate Bills", size=11, weight=ft.FontWeight.BOLD, color=WHITE),
                                bgcolor=NAVY,
                                expand=True,
                                height=38,
                                style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=9)),
                                on_click=create_bills_action,
                            ),
                        ],
                    ),
                ],
            ),
        )

        return ft.Container(
            expand=True,
            bgcolor="#88000000",
            padding=12,
            alignment=ft.Alignment(0, 0),
            content=card,
        )

    # ==========================================
    # 1. OVERVIEW
    # ==========================================
    def build_overview():
        """Build Managing Committee Control Desk overview."""
        coll = total_collections()
        exp_t = total_expenses()
        out_t = total_outstanding()
        pend_upi = len(state["pending_upi"])

        def kpi_box(icon_name: str, label: str, val: str, sub: str, val_color: str, link_label: str = "", link_sec: str = ""):
            header = ft.Row(
                spacing=6,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                controls=[
                    ft.Icon(name=icon_name, size=15, color=NAVY),
                    ft.Text(label, size=11, weight=ft.FontWeight.BOLD, color=TEXT_MUTED),
                ],
            )
            cols = [
                header,
                ft.Text(val, size=18, weight=ft.FontWeight.W_900, color=val_color),
                ft.Text(sub, size=10, weight=ft.FontWeight.W_600, color=TEXT_MUTED),
            ]
            if link_label and link_sec:
                cols.append(
                    ft.TextButton(
                        content=ft.Text(link_label, size=11, weight=ft.FontWeight.BOLD, color=NAVY),
                        on_click=lambda e, s=link_sec: go_section(s),
                    )
                )
            return ft.Container(bgcolor=WHITE, border_radius=12, padding=11, border=box_border(BORDER, 1), content=ft.Column(spacing=3, controls=cols))

        upi_cards = []
        for u in state["pending_upi"]:
            def approve_upi(e, item=u):
                state["pending_upi"].remove(item)
                for inv in state["invoices"]:
                    if inv["flat"] == item["flat"] and inv["paid"] < inv["total"]:
                        inv["paid"] = min(inv["total"], inv["paid"] + item["amount"])
                        inv["status"] = "Paid" if inv["paid"] >= inv["total"] else "Partial"
                        break
                auto_generate_ca_audit(save_file=False)
                toast(f"Approved {item['flat']} payment ({item['utr']}) & updated CA Audit.")
                refresh()

            def reject_upi(e, item=u):
                state["pending_upi"].remove(item)
                toast(f"Rejected {item['flat']} payment ({item['utr']}).", True)
                refresh()

            upi_cards.append(
                ft.Container(
                    padding=ft.Padding(0, 7, 0, 7),
                    border=ft.Border(bottom=ft.BorderSide(1, BORDER)),
                    content=ft.Column(
                        spacing=5,
                        controls=[
                            ft.Text(f"Flat {u['flat']} • ₹{u['amount']:,}", size=12, weight=ft.FontWeight.BOLD, color=NAVY),
                            ft.Text(f"{u['date']} • {u['mode']} • Ref: {u['utr']}", size=10, weight=ft.FontWeight.W_600, color=TEXT_MUTED),
                            ft.Row(
                                spacing=6,
                                controls=[
                                    ft.ElevatedButton(
                                        content=ft.Row(spacing=4, controls=[ft.Icon(name="check", size=13, color=WHITE), ft.Text("Approve", size=10, weight=ft.FontWeight.BOLD, color=WHITE)]),
                                        bgcolor=EMERALD,
                                        height=30,
                                        on_click=approve_upi,
                                    ),
                                    ft.OutlinedButton(
                                        content=ft.Row(spacing=4, controls=[ft.Icon(name="close", size=13, color=RED_TEXT), ft.Text("Reject", size=10, weight=ft.FontWeight.BOLD, color=RED_TEXT)]),
                                        height=30,
                                        on_click=reject_upi,
                                    ),
                                ],
                            ),
                        ],
                    ),
                )
            )

        upi_box = ft.Container(
            bgcolor=WHITE,
            border_radius=12,
            padding=12,
            border=box_border(BORDER, 1),
            content=ft.Column(
                spacing=4,
                controls=[
                    ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        controls=[
                            ft.Row(spacing=6, expand=True, controls=[ft.Icon(name="verified", size=15, color=EMERALD), ft.Text(f"UPI / Bank Awaiting Approval ({pend_upi})", size=12, weight=ft.FontWeight.BOLD, color=NAVY, expand=True)]),
                            ft.TextButton(content=ft.Text("Ledger", size=10, weight=ft.FontWeight.BOLD, color=TEXT_MUTED), on_click=lambda e: go_section("Billing & Approvals")),
                        ],
                    ),
                    *(upi_cards if upi_cards else [ft.Text("No pending UPI verifications right now.", size=11, color=TEXT_MUTED)]),
                ],
            ),
        )

        recent_exp_rows = []
        for x in state["expenses"][:4]:
            recent_exp_rows.append(
                ft.Container(
                    padding=ft.Padding(0, 6, 0, 6),
                    border=ft.Border(bottom=ft.BorderSide(1, BORDER)),
                    content=ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        controls=[
                            ft.Column(
                                spacing=1,
                                expand=True,
                                controls=[
                                    ft.Text(x["title"], size=11, weight=ft.FontWeight.BOLD, color=NAVY),
                                    ft.Text(f"{x['category']} • {x['date']}", size=10, color=TEXT_MUTED),
                                ],
                            ),
                            ft.Text(f"₹{x['amount']:,}", size=11, weight=ft.FontWeight.BOLD, color=NAVY),
                        ],
                    ),
                )
            )

        exp_card = ft.Container(
            bgcolor=WHITE,
            border_radius=12,
            padding=12,
            border=box_border(BORDER, 1),
            content=ft.Column(
                spacing=4,
                controls=[
                    ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        controls=[
                            ft.Row(spacing=6, controls=[ft.Icon(name="account_balance_wallet", size=15, color=NAVY), ft.Text(f"Recent Society Expenses ({len(state['expenses'])})", size=12, weight=ft.FontWeight.BOLD, color=NAVY)]),
                            ft.TextButton(content=ft.Text("Manage →", size=10, weight=ft.FontWeight.BOLD, color=NAVY), on_click=lambda e: go_section("Society Expenses")),
                        ],
                    ),
                    *recent_exp_rows,
                ],
            ),
        )

        bk_rows = []
        for b in state["bookings"][:3]:
            bk_rows.append(
                ft.Container(
                    padding=ft.Padding(0, 6, 0, 6),
                    border=ft.Border(bottom=ft.BorderSide(1, BORDER)),
                    content=ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        controls=[
                            ft.Column(
                                spacing=1,
                                expand=True,
                                controls=[
                                    ft.Text(b["title"], size=11, weight=ft.FontWeight.BOLD, color=NAVY),
                                    ft.Text(b["slot"], size=9, color=TEXT_MUTED),
                                ],
                            ),
                            status_pill(b["status"]),
                        ],
                    ),
                )
            )

        shortcuts_card = ft.Container(
            bgcolor=WHITE,
            border_radius=12,
            padding=12,
            border=box_border(BORDER, 1),
            content=ft.Column(
                spacing=6,
                controls=[
                    ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        controls=[
                            ft.Row(spacing=6, controls=[ft.Icon(name="event_available", size=15, color=NAVY), ft.Text("Facility Bookings & Governance", size=12, weight=ft.FontWeight.BOLD, color=NAVY)]),
                            ft.TextButton(content=ft.Text("All →", size=10, weight=ft.FontWeight.BOLD, color=NAVY), on_click=lambda e: go_section("Facility Bookings")),
                        ],
                    ),
                    *bk_rows,
                    ft.Row(
                        scroll=ft.ScrollMode.AUTO,
                        spacing=6,
                        controls=[
                            ft.OutlinedButton(content=ft.Row(spacing=4, controls=[ft.Icon(name="description", size=13, color=NAVY), ft.Text("CSV / CA Audit", size=10, weight=ft.FontWeight.BOLD, color=NAVY)]), on_click=lambda e: go_section("CSV Import & Audit")),
                            ft.OutlinedButton(content=ft.Row(spacing=4, controls=[ft.Icon(name="tune", size=13, color=NAVY), ft.Text("Bank Rules", size=10, weight=ft.FontWeight.BOLD, color=NAVY)]), on_click=lambda e: go_section("Bank & Billing Rules")),
                            ft.OutlinedButton(content=ft.Row(spacing=4, controls=[ft.Icon(name="how_to_vote", size=13, color=NAVY), ft.Text("AGM Polls", size=10, weight=ft.FontWeight.BOLD, color=NAVY)]), on_click=lambda e: go_section("AGM Polls & Notices")),
                        ],
                    ),
                ],
            ),
        )

        notif_banner = []
        if state["notifications"]:
            notif_banner.append(
                ft.Container(
                    bgcolor=MINT_BG,
                    border_radius=10,
                    padding=10,
                    content=ft.Row(
                        spacing=6,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        controls=[
                            ft.Icon(name="notifications_active", size=15, color=MINT_TEXT),
                            ft.Text(f"Alert: {state['notifications'][0]}", size=11, weight=ft.FontWeight.BOLD, color=MINT_TEXT, expand=True),
                        ],
                    ),
                )
            )

        return ft.Column(
            spacing=10,
            controls=[
                ft.Text(f"FY 2026–27 • {state['society']}", size=10, weight=ft.FontWeight.W_600, color=TEXT_MUTED),
                ft.Row(
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[
                        ft.Text("Managing Committee Control Desk", size=15, weight=ft.FontWeight.W_900, color=NAVY, expand=True),
                        status_pill("Smart Gate Active"),
                    ],
                ),
                *notif_banner,
                kpi_box("account_balance", "Collections (Dec 2026)", f"₹{coll:,}", "0% Commission direct bank deposits", EMERALD),
                kpi_box("payments", "Expenses (Dec 2026)", f"₹{exp_t:,}", f"{len(state['expenses'])} vouchers logged", NAVY),
                kpi_box("receipt_long", "Total Outstanding Dues", f"₹{out_t:,}", f"Across {len(state['invoices'])} bills", NAVY),
                kpi_box("pending_actions", "Pending UPI Verifications", str(pend_upi), "Verify receipts", AMBER_TEXT, "Review Queue →", "Billing & Approvals"),
                upi_box,
                exp_card,
                shortcuts_card,
            ],
        )

    # ==========================================
    # 2. BILLING & APPROVALS
    # ==========================================
    def build_billing_approvals():
        """Build billing reconciliation, offline payment entry, and invoice generation."""
        tf_off_flat = ft.TextField(hint_text="e.g. A-502", label="Flat Number", text_size=12, border_radius=9, bgcolor=WHITE, border_color=BORDER)
        tf_off_amt = ft.TextField(hint_text="e.g. 4500", label="Amount (₹)", keyboard_type=ft.KeyboardType.NUMBER, text_size=12, border_radius=9, bgcolor=WHITE, border_color=BORDER)
        dd_off_mode = ft.Dropdown(
            value="Cash",
            label="Offline Mode",
            text_size=11,
            border_radius=9,
            bgcolor=WHITE,
            border_color=BORDER,
            options=[ft.dropdown.Option("Cash"), ft.dropdown.Option("Cheque"), ft.dropdown.Option("NEFT"), ft.dropdown.Option("RTGS")],
        )
        tf_off_ref = ft.TextField(hint_text="Cheque / Receipt / Ref No.", label="Reference / Note", text_size=12, border_radius=9, bgcolor=WHITE, border_color=BORDER)

        def record_offline(e):
            fl = (tf_off_flat.value or "").strip().upper()
            if not fl:
                toast("Enter flat number.", True)
                return
            try:
                amt = int(float((tf_off_amt.value or "0").strip()))
            except Exception:
                amt = 0
            if amt <= 0:
                toast("Enter a valid amount.", True)
                return

            matched = False
            for inv in state["invoices"]:
                if inv["flat"] == fl and inv["paid"] < inv["total"]:
                    inv["paid"] = min(inv["total"], inv["paid"] + amt)
                    inv["status"] = "Paid" if inv["paid"] >= inv["total"] else "Partial"
                    matched = True
                    break
            if not matched:
                state["invoices"].insert(
                    0,
                    {
                        "flat": fl,
                        "title": f"{dd_off_mode.value} Payment Receipt",
                        "due": datetime.now().strftime("%d %b %Y"),
                        "total": amt,
                        "paid": amt,
                        "status": "Paid",
                        "phone": "",
                    },
                )
            auto_generate_ca_audit(save_file=False)
            toast(f"Offline {dd_off_mode.value} payment of ₹{amt:,} recorded for Flat {fl}.")
            refresh()

        filter_chips = []
        for f_name in ["All", "Unpaid", "Partial", "Paid"]:
            active = state["billing_filter"] == f_name
            filter_chips.append(
                ft.Container(
                    padding=ft.Padding(9, 4, 9, 4),
                    border_radius=12,
                    bgcolor=NAVY if active else WHITE,
                    border=box_border(NAVY if active else BORDER, 1),
                    on_click=lambda e, fn=f_name: (state.update({"billing_filter": fn}), refresh()),
                    content=ft.Text(f_name, size=10, weight=ft.FontWeight.BOLD, color=WHITE if active else NAVY),
                )
            )

        shown_invs = (
            state["invoices"]
            if state["billing_filter"] == "All"
            else [i for i in state["invoices"] if i["status"] == state["billing_filter"]]
        )

        inv_rows = []
        for inv in shown_invs:
            def mark_paid_action(e, item=inv):
                item["paid"] = item["total"]
                item["status"] = "Paid"
                auto_generate_ca_audit(save_file=False)
                toast(f"Flat {item['flat']} invoice marked Paid.")
                refresh()

            def remind_whatsapp(e, item=inv):
                phone_target = item.get("phone") or "9823011002"
                bal = max(0, item["total"] - item["paid"])
                msg = (
                    f"*PARISAR® Maintenance Reminder*\n"
                    f"Society: {state['society']}\n"
                    f"Flat: *{item['flat']}*\n"
                    f"Invoice: {item['title']}\n"
                    f"Balance Due: *₹{bal:,}* (Due {item['due']})"
                )
                page.run_task(send_whatsapp_direct, page, phone_target, msg, toast)

            btns = []
            if inv["status"] != "Paid":
                btns.append(
                    ft.OutlinedButton(
                        content=ft.Row(spacing=4, controls=[ft.Icon(name="payments", size=12, color=NAVY), ft.Text("Record Payment", size=10, weight=ft.FontWeight.BOLD, color=NAVY)]),
                        height=28,
                        on_click=mark_paid_action,
                    )
                )
                btns.append(
                    ft.ElevatedButton(
                        content=ft.Row(spacing=4, controls=[ft.Icon(name="send", size=12, color=WHITE), ft.Text("WhatsApp", size=10, weight=ft.FontWeight.BOLD, color=WHITE)]),
                        bgcolor=EMERALD,
                        height=28,
                        on_click=remind_whatsapp,
                    )
                )

            inv_rows.append(
                ft.Container(
                    padding=ft.Padding(0, 7, 0, 7),
                    border=ft.Border(bottom=ft.BorderSide(1, BORDER)),
                    content=ft.Column(
                        spacing=4,
                        controls=[
                            ft.Row(
                                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                                controls=[
                                    ft.Text(f"Flat {inv['flat']} • {inv['title']}", size=12, weight=ft.FontWeight.BOLD, color=NAVY, expand=True),
                                    status_pill(inv["status"]),
                                ],
                            ),
                            ft.Text(f"Due {inv['due']} • Total ₹{inv['total']:,} • Paid ₹{inv['paid']:,}", size=10, weight=ft.FontWeight.W_600, color=TEXT_MUTED),
                            ft.Row(spacing=6, controls=btns) if btns else ft.Container(),
                        ],
                    ),
                )
            )

        return ft.Column(
            spacing=10,
            controls=[
                ft.Row(spacing=6, vertical_alignment=ft.CrossAxisAlignment.CENTER, controls=[ft.Icon(name="receipt_long", size=17, color=NAVY), ft.Text("Maintenance Billing & Reconciliation", size=15, weight=ft.FontWeight.W_900, color=NAVY, expand=True)]),
                ft.ElevatedButton(
                    content=ft.Row(alignment=ft.MainAxisAlignment.CENTER, spacing=5, controls=[ft.Icon(name="add", size=15, color=WHITE), ft.Text("Generate Invoices", size=11, weight=ft.FontWeight.BOLD, color=WHITE)]),
                    bgcolor=NAVY,
                    height=36,
                    on_click=lambda e: (state.update({"show_generate_modal": True}), refresh()),
                ),
                ft.Container(
                    bgcolor=WHITE,
                    border_radius=12,
                    padding=12,
                    border=box_border(BORDER, 1),
                    content=ft.Column(
                        spacing=8,
                        controls=[
                            ft.Row(spacing=6, vertical_alignment=ft.CrossAxisAlignment.CENTER, controls=[ft.Icon(name="account_balance", size=15, color=EMERALD), ft.Text("Record Offline Payment", size=13, weight=ft.FontWeight.BOLD, color=NAVY)]),
                            ft.Row(spacing=8, controls=[ft.Container(expand=True, content=tf_off_flat), ft.Container(expand=True, content=tf_off_amt)]),
                            ft.Row(spacing=8, controls=[ft.Container(expand=True, content=dd_off_mode), ft.Container(expand=True, content=tf_off_ref)]),
                            ft.ElevatedButton(
                                content=ft.Text("Save Offline Payment", size=11, weight=ft.FontWeight.BOLD, color=WHITE),
                                bgcolor=EMERALD,
                                height=36,
                                on_click=record_offline,
                            ),
                        ],
                    ),
                ),
                ft.Container(
                    bgcolor=WHITE,
                    border_radius=12,
                    padding=12,
                    border=box_border(BORDER, 1),
                    content=ft.Column(
                        spacing=6,
                        controls=[
                            ft.Row(
                                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                                controls=[
                                    ft.Text(f"All Maintenance Invoices ({len(shown_invs)})", size=12, weight=ft.FontWeight.BOLD, color=NAVY),
                                    ft.Row(spacing=4, controls=filter_chips),
                                ],
                            ),
                            *inv_rows,
                        ],
                    ),
                ),
            ],
        )

    # ==========================================
    # 3. MEMBERS & FLATS
    # ==========================================
    def build_members_flats():
        """Build member onboarding form and flat directory."""
        tf_m_flat = ft.TextField(hint_text="C-404", label="Flat Number", text_size=12, border_radius=9, bgcolor=WHITE, border_color=BORDER)
        tf_m_wing = ft.TextField(value="A", label="Wing / Tower", text_size=12, border_radius=9, bgcolor=WHITE, border_color=BORDER)
        tf_m_name = ft.TextField(hint_text="Resident full name", label="Full Name", text_size=12, border_radius=9, bgcolor=WHITE, border_color=BORDER)
        tf_m_email = ft.TextField(hint_text="member@society.in", label="Email / ID", text_size=12, border_radius=9, bgcolor=WHITE, border_color=BORDER)
        tf_m_mob = ft.TextField(hint_text="98XXXXXXXX", label="Mobile", keyboard_type=ft.KeyboardType.PHONE, text_size=12, border_radius=9, bgcolor=WHITE, border_color=BORDER)
        dd_m_role = ft.Dropdown(
            value="Resident",
            label="Role",
            text_size=11,
            border_radius=9,
            bgcolor=WHITE,
            border_color=BORDER,
            options=[ft.dropdown.Option("Resident"), ft.dropdown.Option("Committee Admin")],
        )
        dd_m_occ = ft.Dropdown(
            value="Owner",
            label="Occupancy",
            text_size=11,
            border_radius=9,
            bgcolor=WHITE,
            border_color=BORDER,
            options=[ft.dropdown.Option("Owner"), ft.dropdown.Option("Tenant")],
        )
        tf_m_pass = ft.TextField(value="password123", label="Initial Password", text_size=12, border_radius=9, bgcolor=WHITE, border_color=BORDER)

        def add_member_action(e):
            nm = (tf_m_name.value or "").strip()
            fl = (tf_m_flat.value or "").strip().upper()
            em = (tf_m_email.value or "").strip()
            pw = (tf_m_pass.value or "").strip()
            if not nm or not fl:
                toast("Enter member name and flat number.", True)
                return
            login_id = em or f"{nm.lower().replace(' ', '.')}@society.in"
            login_pw = pw or "password123"
            state["members"].insert(
                0,
                {
                    "flat": fl,
                    "wing": (tf_m_wing.value or "A").strip().upper(),
                    "name": nm,
                    "email": login_id,
                    "mobile": (tf_m_mob.value or "").strip(),
                    "role": dd_m_role.value or "Resident",
                    "occupancy": dd_m_occ.value or "Owner",
                    "password": login_pw,
                    "status": "Active",
                },
            )
            toast(f"Member added! Login: {login_id} | Password: {login_pw}")
            refresh()

        tf_search = ft.TextField(
            value=state["member_search"],
            hint_text="Filter by flat, name, email",
            text_size=11,
            border_radius=9,
            bgcolor=WHITE,
            border_color=BORDER,
            on_change=lambda e: (state.update({"member_search": e.control.value or ""}), refresh()),
        )

        q = (state["member_search"] or "").strip().lower()
        filtered_members = [
            m for m in state["members"]
            if not q or q in m["flat"].lower() or q in m["name"].lower() or q in m["email"].lower()
        ]

        member_rows = []
        for m in filtered_members:
            def toggle_member_status(e, mem=m):
                mem["status"] = "Inactive" if mem["status"] == "Active" else "Active"
                toast(f"{mem['name']} ({mem['flat']}) -> {mem['status']}")
                refresh()

            member_rows.append(
                ft.Container(
                    padding=ft.Padding(0, 7, 0, 7),
                    border=ft.Border(bottom=ft.BorderSide(1, BORDER)),
                    content=ft.Column(
                        spacing=3,
                        controls=[
                            ft.Row(
                                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                                controls=[
                                    ft.Text(f"{m['flat']} • {m['name']}", size=12, weight=ft.FontWeight.BOLD, color=NAVY, expand=True),
                                    status_pill(m["status"]),
                                ],
                            ),
                            ft.Text(f"{m['email']} • {m['mobile'] or 'No mobile'} • Pass: {m['password']}", size=10, color=TEXT_MUTED),
                            ft.Row(
                                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                                controls=[
                                    ft.Text(f"{m['role']} • {m['occupancy']}", size=10, weight=ft.FontWeight.BOLD, color=EMERALD),
                                    ft.OutlinedButton(
                                        content=ft.Text("Deactivate" if m["status"] == "Active" else "Activate", size=10, weight=ft.FontWeight.BOLD, color=NAVY),
                                        height=26,
                                        on_click=toggle_member_status,
                                    ),
                                ],
                            ),
                        ],
                    ),
                )
            )

        return ft.Column(
            spacing=10,
            controls=[
                ft.Row(spacing=6, vertical_alignment=ft.CrossAxisAlignment.CENTER, controls=[ft.Icon(name="group", size=17, color=NAVY), ft.Text("Members & Flats", size=15, weight=ft.FontWeight.W_900, color=NAVY)]),
                ft.Container(
                    bgcolor=WHITE,
                    border_radius=12,
                    padding=12,
                    border=box_border(BORDER, 1),
                    content=ft.Column(
                        spacing=8,
                        controls=[
                            ft.Row(spacing=6, vertical_alignment=ft.CrossAxisAlignment.CENTER, controls=[ft.Icon(name="person_add", size=15, color=EMERALD), ft.Text("Add Member / Flat", size=13, weight=ft.FontWeight.BOLD, color=NAVY)]),
                            ft.Row(spacing=8, controls=[ft.Container(expand=True, content=tf_m_flat), ft.Container(expand=True, content=tf_m_wing)]),
                            tf_m_name,
                            tf_m_email,
                            ft.Row(spacing=8, controls=[ft.Container(expand=True, content=tf_m_mob), ft.Container(expand=True, content=dd_m_role)]),
                            ft.Row(spacing=8, controls=[ft.Container(expand=True, content=dd_m_occ), ft.Container(expand=True, content=tf_m_pass)]),
                            ft.ElevatedButton(
                                content=ft.Row(alignment=ft.MainAxisAlignment.CENTER, spacing=5, controls=[ft.Icon(name="add", size=15, color=WHITE), ft.Text("Add Member", size=11, weight=ft.FontWeight.BOLD, color=WHITE)]),
                                bgcolor=NAVY,
                                height=38,
                                on_click=add_member_action,
                            ),
                        ],
                    ),
                ),
                ft.Container(
                    bgcolor=WHITE,
                    border_radius=12,
                    padding=12,
                    border=box_border(BORDER, 1),
                    content=ft.Column(
                        spacing=6,
                        controls=[
                            ft.Text(f"Directory • {len(filtered_members)} Accounts", size=12, weight=ft.FontWeight.BOLD, color=NAVY),
                            tf_search,
                            *member_rows,
                        ],
                    ),
                ),
            ],
        )

    # ==========================================
    # 4. SOCIETY EXPENSES + ADD CATEGORIES
    # ==========================================
    def build_society_expenses():
        """Build expense voucher logging, category creation, and expense register."""
        dd_cat = ft.Dropdown(
            value=state["categories"][0],
            label="Expense Category",
            text_size=11,
            border_radius=9,
            bgcolor=WHITE,
            border_color=BORDER,
            options=[ft.dropdown.Option(c) for c in state["categories"]],
        )
        tf_vtitle = ft.TextField(hint_text="e.g. Pump Motor Winding Repair", label="Voucher Title", text_size=12, border_radius=9, bgcolor=WHITE, border_color=BORDER)
        tf_vendor = ft.TextField(hint_text="Vendor name", label="Vendor / Payee", text_size=12, border_radius=9, bgcolor=WHITE, border_color=BORDER)
        tf_amt = ft.TextField(hint_text="0", label="Amount (₹)", keyboard_type=ft.KeyboardType.NUMBER, text_size=12, border_radius=9, bgcolor=WHITE, border_color=BORDER)
        tf_date = ft.TextField(value=datetime.now().strftime("%d-%m-%Y"), label="Expense Date", text_size=12, border_radius=9, bgcolor=WHITE, border_color=BORDER)
        dd_mode = ft.Dropdown(
            value="NEFT",
            label="Mode",
            text_size=11,
            border_radius=9,
            bgcolor=WHITE,
            border_color=BORDER,
            options=[ft.dropdown.Option("NEFT"), ft.dropdown.Option("UPI"), ft.dropdown.Option("Cheque"), ft.dropdown.Option("Cash")],
        )
        tf_ref = ft.TextField(hint_text="INV-2026-102", label="Bill / Cheque Ref", text_size=12, border_radius=9, bgcolor=WHITE, border_color=BORDER)

        def log_expense_action(e):
            vt = (tf_vtitle.value or "").strip()
            if not vt:
                toast("Enter voucher title.", True)
                return
            try:
                amt = int(float((tf_amt.value or "0").strip()))
            except Exception:
                amt = 0
            if amt <= 0:
                toast("Enter a valid expense amount.", True)
                return

            state["expenses"].insert(
                0,
                {
                    "date": (tf_date.value or "").strip() or datetime.now().strftime("%d %b %Y"),
                    "category": dd_cat.value or state["categories"][0],
                    "title": vt,
                    "vendor": (tf_vendor.value or "Society Vendor").strip(),
                    "ref": (tf_ref.value or "VCH-NEW").strip(),
                    "amount": amt,
                },
            )
            auto_generate_ca_audit(save_file=False)
            toast(f"Voucher '{vt}' logged & CA Audit updated.")
            refresh()

        tf_new_cat = ft.TextField(hint_text="e.g. Solar Inverter AMC", label="New Expense Category", text_size=11, border_radius=9, bgcolor=CANVAS, border_color=BORDER)

        def add_category_action(e):
            nc = (tf_new_cat.value or "").strip()
            if not nc:
                toast("Enter a category name.", True)
                return
            if nc not in state["categories"]:
                state["categories"].append(nc)
            toast(f"Category '{nc}' added.")
            refresh()

        exp_rows = []
        for x in state["expenses"]:
            def delete_exp(e, item=x):
                state["expenses"].remove(item)
                auto_generate_ca_audit(save_file=False)
                toast("Expense voucher removed & CA Audit updated.")
                refresh()

            exp_rows.append(
                ft.Container(
                    padding=ft.Padding(0, 7, 0, 7),
                    border=ft.Border(bottom=ft.BorderSide(1, BORDER)),
                    content=ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        controls=[
                            ft.Column(
                                spacing=2,
                                expand=True,
                                controls=[
                                    ft.Text(f"{x['date']} • {x['category']}", size=10, weight=ft.FontWeight.BOLD, color=EMERALD),
                                    ft.Text(x["title"], size=12, weight=ft.FontWeight.BOLD, color=NAVY),
                                    ft.Text(f"{x['vendor']} • {x['ref']}", size=10, color=TEXT_MUTED),
                                ],
                            ),
                            ft.Row(
                                spacing=4,
                                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                                controls=[
                                    ft.Text(f"₹{x['amount']:,}", size=11, weight=ft.FontWeight.BOLD, color=NAVY),
                                    ft.IconButton(icon="delete_outline", icon_size=16, icon_color=RED_TEXT, on_click=delete_exp),
                                ],
                            ),
                        ],
                    ),
                )
            )

        return ft.Column(
            spacing=10,
            controls=[
                ft.Row(spacing=6, vertical_alignment=ft.CrossAxisAlignment.CENTER, controls=[ft.Icon(name="currency_rupee", size=17, color=NAVY), ft.Text("Society Expenses", size=15, weight=ft.FontWeight.W_900, color=NAVY)]),
                ft.Container(
                    bgcolor=WHITE,
                    border_radius=12,
                    padding=12,
                    border=box_border(BORDER, 1),
                    content=ft.Column(
                        spacing=8,
                        controls=[
                            ft.Row(spacing=6, vertical_alignment=ft.CrossAxisAlignment.CENTER, controls=[ft.Icon(name="post_add", size=15, color=EMERALD), ft.Text("Log Society Expense", size=13, weight=ft.FontWeight.BOLD, color=NAVY)]),
                            dd_cat,
                            tf_vtitle,
                            tf_vendor,
                            ft.Row(spacing=8, controls=[ft.Container(expand=True, content=tf_amt), ft.Container(expand=True, content=tf_date)]),
                            ft.Row(spacing=8, controls=[ft.Container(expand=True, content=dd_mode), ft.Container(expand=True, content=tf_ref)]),
                            ft.ElevatedButton(
                                content=ft.Text("Record Expense Voucher", size=11, weight=ft.FontWeight.BOLD, color=WHITE),
                                bgcolor=NAVY,
                                height=38,
                                on_click=log_expense_action,
                            ),
                            ft.Divider(height=6, color=BORDER),
                            ft.Row(spacing=6, vertical_alignment=ft.CrossAxisAlignment.CENTER, controls=[ft.Icon(name="category", size=14, color=EMERALD), ft.Text("Add Categories", size=12, weight=ft.FontWeight.BOLD, color=EMERALD)]),
                            tf_new_cat,
                            ft.OutlinedButton(
                                content=ft.Row(alignment=ft.MainAxisAlignment.CENTER, spacing=4, controls=[ft.Icon(name="add", size=14, color=EMERALD), ft.Text("Add Category", size=11, weight=ft.FontWeight.BOLD, color=EMERALD)]),
                                height=34,
                                on_click=add_category_action,
                            ),
                        ],
                    ),
                ),
                ft.Container(
                    bgcolor=WHITE,
                    border_radius=12,
                    padding=12,
                    border=box_border(BORDER, 1),
                    content=ft.Column(
                        spacing=4,
                        controls=[
                            ft.Row(
                                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                                controls=[
                                    ft.Text(f"Society Expense Register ({len(state['expenses'])})", size=12, weight=ft.FontWeight.BOLD, color=NAVY),
                                    ft.Text(f"Total: ₹{total_expenses():,}", size=11, weight=ft.FontWeight.BOLD, color=NAVY),
                                ],
                            ),
                            *exp_rows,
                        ],
                    ),
                ),
            ],
        )

    # ==========================================
    # 5. FACILITY BOOKINGS
    # ==========================================
    def build_facility_bookings():
        """Build facility booking approval queue."""
        cards = []
        for b in state["bookings"]:
            tf_rem = ft.TextField(value=b.get("remark", ""), hint_text="Optional committee remarks (e.g. Deposit received)", text_size=11, border_radius=8, bgcolor=CANVAS, border_color=BORDER)

            def approve_bk(e, item=b, rem_field=tf_rem):
                item["status"] = "Approved"
                item["remark"] = (rem_field.value or "").strip()
                toast(f"Approved: {item['title']}")
                refresh()

            def reject_bk(e, item=b, rem_field=tf_rem):
                item["status"] = "Rejected"
                item["remark"] = (rem_field.value or "").strip()
                toast(f"Rejected: {item['title']}", True)
                refresh()

            cards.append(
                ft.Container(
                    padding=ft.Padding(0, 8, 0, 8),
                    border=ft.Border(bottom=ft.BorderSide(1, BORDER)),
                    content=ft.Column(
                        spacing=5,
                        controls=[
                            ft.Row(
                                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                                controls=[
                                    ft.Text(b["title"], size=12, weight=ft.FontWeight.BOLD, color=NAVY, expand=True),
                                    status_pill(b["status"]),
                                ],
                            ),
                            ft.Text(b["slot"], size=10, weight=ft.FontWeight.W_600, color=TEXT_MUTED),
                            ft.Text(b["purpose"], size=10, color=NAVY),
                            tf_rem,
                            ft.Row(
                                spacing=6,
                                controls=[
                                    ft.ElevatedButton(
                                        content=ft.Row(spacing=4, controls=[ft.Icon(name="check", size=12, color=WHITE), ft.Text("Approve", size=10, weight=ft.FontWeight.BOLD, color=WHITE)]),
                                        bgcolor=EMERALD,
                                        height=30,
                                        on_click=approve_bk,
                                    ),
                                    ft.OutlinedButton(
                                        content=ft.Row(spacing=4, controls=[ft.Icon(name="close", size=12, color=RED_TEXT), ft.Text("Reject", size=10, weight=ft.FontWeight.BOLD, color=RED_TEXT)]),
                                        height=30,
                                        on_click=reject_bk,
                                    ),
                                ],
                            ),
                        ],
                    ),
                )
            )

        return ft.Column(
            spacing=10,
            controls=[
                ft.Row(spacing=6, vertical_alignment=ft.CrossAxisAlignment.CENTER, controls=[ft.Icon(name="calendar_month", size=17, color=NAVY), ft.Text("Facility Bookings", size=15, weight=ft.FontWeight.W_900, color=NAVY)]),
                ft.Container(
                    bgcolor=WHITE,
                    border_radius=12,
                    padding=12,
                    border=box_border(BORDER, 1),
                    content=ft.Column(
                        spacing=4,
                        controls=[
                            ft.Text(f"Facility Booking Requests ({len(state['bookings'])})", size=13, weight=ft.FontWeight.BOLD, color=NAVY),
                            ft.Text("Approve or decline Clubhouse, Terrace & Multipurpose Hall bookings.", size=10, color=TEXT_MUTED),
                            *cards,
                        ],
                    ),
                ),
            ],
        )

    # ==========================================
    # 6. AGM POLLS & NOTICES
    # ==========================================
    def build_agm_polls_notices():
        """Build AGM poll creation and society notice publisher."""
        tf_ptitle = ft.TextField(hint_text="e.g. AGM Resolution 05: Basement CCTV Upgrade", label="Resolution Title", text_size=12, border_radius=9, bgcolor=WHITE, border_color=BORDER)
        tf_psum = ft.TextField(hint_text="Brief details and budget estimate", label="Summary", text_size=11, border_radius=9, bgcolor=WHITE, border_color=BORDER)
        tf_popt = ft.TextField(value="Approve Resolution\nReject Resolution", label="Voting Options (1 per line)", multiline=True, min_lines=2, text_size=11, border_radius=9, bgcolor=WHITE, border_color=BORDER)
        tf_pdate = ft.TextField(value="15-12-2026", label="Closing Date", text_size=12, border_radius=9, bgcolor=WHITE, border_color=BORDER)

        def publish_poll(e):
            rt = (tf_ptitle.value or "").strip()
            if not rt:
                toast("Enter resolution title.", True)
                return
            state["polls"].insert(0, {"title": rt, "meta": f"0 flat votes • Closes {(tf_pdate.value or '15-12-2026').strip()}", "status": "Open"})
            toast(f"AGM Poll '{rt}' published.")
            refresh()

        tf_nhead = ft.TextField(hint_text="e.g. Lift Maintenance Schedule", label="Notice Headline", text_size=12, border_radius=9, bgcolor=WHITE, border_color=BORDER)
        dd_ncat = ft.Dropdown(value="General", label="Category", text_size=11, border_radius=9, bgcolor=WHITE, border_color=BORDER, options=[ft.dropdown.Option("General"), ft.dropdown.Option("AGM"), ft.dropdown.Option("Maintenance")])
        tf_nbody = ft.TextField(hint_text="Details visible immediately on all resident dashboards", label="Notice Content", multiline=True, min_lines=2, text_size=11, border_radius=9, bgcolor=WHITE, border_color=BORDER)

        def post_notice(e):
            nh = (tf_nhead.value or "").strip()
            if not nh:
                toast("Enter notice headline.", True)
                return
            state["notices"].insert(
                0,
                {
                    "tag": f"{(dd_ncat.value or 'GENERAL').upper()} • {datetime.now().strftime('%d %b %Y').upper()}",
                    "title": nh,
                    "body": (tf_nbody.value or "Society announcement posted by Managing Committee.").strip(),
                },
            )
            toast(f"Notice '{nh}' published.")
            refresh()

        poll_list = []
        for p in state["polls"]:
            def toggle_poll_state(e, pl=p):
                pl["status"] = "Closed" if pl["status"] == "Open" else "Open"
                refresh()

            poll_list.append(
                ft.Container(
                    padding=ft.Padding(0, 6, 0, 6),
                    border=ft.Border(bottom=ft.BorderSide(1, BORDER)),
                    content=ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        controls=[
                            ft.Column(spacing=1, expand=True, controls=[ft.Text(p["title"], size=11, weight=ft.FontWeight.BOLD, color=NAVY), ft.Text(p["meta"], size=10, color=TEXT_MUTED)]),
                            ft.Row(spacing=4, vertical_alignment=ft.CrossAxisAlignment.CENTER, controls=[status_pill(p["status"]), ft.OutlinedButton(content=ft.Text("Close" if p["status"] == "Open" else "Reopen", size=10, weight=ft.FontWeight.BOLD), height=26, on_click=toggle_poll_state)]),
                        ],
                    ),
                )
            )

        notice_list = []
        for n in state["notices"]:
            def del_notice(e, nt=n):
                state["notices"].remove(nt)
                refresh()

            notice_list.append(
                ft.Container(
                    padding=ft.Padding(0, 6, 0, 6),
                    border=ft.Border(bottom=ft.BorderSide(1, BORDER)),
                    content=ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        controls=[
                            ft.Column(spacing=2, expand=True, controls=[ft.Text(n["tag"], size=9, weight=ft.FontWeight.BOLD, color=EMERALD), ft.Text(n["title"], size=11, weight=ft.FontWeight.BOLD, color=NAVY), ft.Text(n["body"], size=10, color=TEXT_MUTED)]),
                            ft.IconButton(icon="delete_outline", icon_size=16, icon_color=RED_TEXT, on_click=del_notice),
                        ],
                    ),
                )
            )

        return ft.Column(
            spacing=10,
            controls=[
                ft.Row(spacing=6, vertical_alignment=ft.CrossAxisAlignment.CENTER, controls=[ft.Icon(name="how_to_vote", size=17, color=NAVY), ft.Text("AGM Polls & Notices", size=15, weight=ft.FontWeight.W_900, color=NAVY)]),
                ft.Container(
                    bgcolor=WHITE, border_radius=12, padding=12, border=box_border(BORDER, 1),
                    content=ft.Column(spacing=8, controls=[ft.Row(spacing=6, vertical_alignment=ft.CrossAxisAlignment.CENTER, controls=[ft.Icon(name="poll", size=15, color=EMERALD), ft.Text("Create AGM Poll (1-Vote/Flat)", size=13, weight=ft.FontWeight.BOLD, color=NAVY)]), tf_ptitle, tf_psum, tf_popt, tf_pdate, ft.ElevatedButton(content=ft.Text("Publish AGM Poll", size=11, weight=ft.FontWeight.BOLD, color=WHITE), bgcolor=NAVY, height=36, on_click=publish_poll)]),
                ),
                ft.Container(
                    bgcolor=WHITE, border_radius=12, padding=12, border=box_border(BORDER, 1),
                    content=ft.Column(spacing=6, controls=[ft.Text(f"Active & Closed Polls ({len(state['polls'])})", size=12, weight=ft.FontWeight.BOLD, color=NAVY), *poll_list]),
                ),
                ft.Container(
                    bgcolor=WHITE, border_radius=12, padding=12, border=box_border(BORDER, 1),
                    content=ft.Column(spacing=8, controls=[ft.Row(spacing=6, vertical_alignment=ft.CrossAxisAlignment.CENTER, controls=[ft.Icon(name="campaign", size=15, color=NAVY), ft.Text("Publish Society Notice", size=13, weight=ft.FontWeight.BOLD, color=NAVY)]), tf_nhead, dd_ncat, tf_nbody, ft.ElevatedButton(content=ft.Text("Post Announcement", size=11, weight=ft.FontWeight.BOLD, color=WHITE), bgcolor=NAVY, height=36, on_click=post_notice)]),
                ),
                ft.Container(
                    bgcolor=WHITE, border_radius=12, padding=12, border=box_border(BORDER, 1),
                    content=ft.Column(spacing=6, controls=[ft.Text(f"Published Notices ({len(state['notices'])})", size=12, weight=ft.FontWeight.BOLD, color=NAVY), *notice_list]),
                ),
            ],
        )

    # ==========================================
    # 7. CSV IMPORT & AUDIT
    # ==========================================
    def build_csv_import_audit():
        """Build CSV import editor, CA audit summary export, and ledger downloads."""
        sample_csv = (
            "Flat Number,Invoice Title,Due Date,Base Amount,Penalty Amount,Amount Paid,Payment Date,Payment Mode,Ref / Notes\n"
            "A-502,Dec 2026 Maintenance,10-12-2026,4500,0,4500,02-12-2026,UPI,UTR9081726354\n"
            "B-204,Dec 2026 Maintenance,10-12-2026,4500,0,0,,Pending,Scheduled"
        )
        tf_csv = ft.TextField(value=state["csv_editor"], multiline=True, min_lines=4, text_size=11, border_radius=9, bgcolor=WHITE, border_color=BORDER)

        def download_sample_csv(e):
            save_to_downloads("PARISAR_Sample_Billing.csv", sample_csv, toast)

        def load_sample_editor(e):
            state["csv_editor"] = sample_csv
            toast("Sample CSV loaded into editor.")
            refresh()

        def validate_and_import(e):
            raw = (tf_csv.value or "").strip()
            state["csv_editor"] = raw
            lines = [ln.strip() for ln in raw.splitlines() if ln.strip()]
            if len(lines) <= 1:
                toast("Add CSV rows or click Load Sample.", True)
                return
            imported_cnt = 0
            for ln in lines[1:]:
                parts = [p.strip() for p in ln.split(",")]
                if len(parts) >= 4:
                    fl = parts[0].upper()
                    title = parts[1] or "Imported Maintenance"
                    due = parts[2] or "10-12-2026"
                    try:
                        base = int(float(parts[3] or "0"))
                        pen = int(float(parts[4] or "0")) if len(parts) > 4 and parts[4] else 0
                        paid = int(float(parts[5] or "0")) if len(parts) > 5 and parts[5] else 0
                    except Exception:
                        continue
                    tot = base + pen
                    st = "Paid" if paid >= tot and tot > 0 else ("Partial" if paid > 0 else "Unpaid")
                    state["invoices"].insert(0, {"flat": fl, "title": title, "due": due, "total": tot, "paid": paid, "status": st, "phone": ""})
                    imported_cnt += 1
            auto_generate_ca_audit(save_file=False)
            toast(f"Imported {imported_cnt} CSV billing record(s) & updated CA Audit.")
            refresh()

        exports_spec = [
            ("Members & Flats", f"{len(state['members'])} records", "Members_Flats.csv", "\n".join([f"{m['flat']},{m['name']},{m['role']},{m['occupancy']},{m['status']}" for m in state["members"]])),
            ("Maintenance Invoices", f"{len(state['invoices'])} records", "Maintenance_Invoices.csv", "\n".join([f"{i['flat']},{i['title']},{i['due']},{i['total']},{i['paid']},{i['status']}" for i in state["invoices"]])),
            ("Payments & Receipts", f"{len(state['pending_upi'])} pending", "Payments_Receipts.csv", "\n".join([f"{u['flat']},{u['amount']},{u['date']},{u['mode']},{u['utr']}" for u in state["pending_upi"]]) or "Flat,Amount,Date,Mode,UTR"),
            ("Society Expenses", f"{len(state['expenses'])} records", "Society_Expenses.csv", "\n".join([f"{x['date']},{x['category']},{x['title']},{x['vendor']},{x['ref']},{x['amount']}" for x in state["expenses"]])),
            ("Facility Bookings", f"{len(state['bookings'])} records", "Facility_Bookings.csv", "\n".join([f"{b['title']},{b['slot']},{b['status']}" for b in state["bookings"]])),
            ("AGM Polls Summary", f"{len(state['polls'])} records", "AGM_Polls.csv", "\n".join([f"{p['title']},{p['meta']},{p['status']}" for p in state["polls"]])),
        ]

        export_tiles = []
        for title, cnt_lbl, fname, csv_data in exports_spec:
            export_tiles.append(
                ft.Container(
                    bgcolor=CANVAS,
                    border_radius=10,
                    padding=10,
                    border=box_border(BORDER, 1),
                    on_click=lambda e, fn=fname, cd=csv_data: save_to_downloads(fn, cd, toast),
                    content=ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        controls=[
                            ft.Column(spacing=1, controls=[ft.Text(title, size=12, weight=ft.FontWeight.BOLD, color=NAVY), ft.Text(cnt_lbl, size=10, color=TEXT_MUTED)]),
                            ft.Icon(name="download_rounded", size=17, color=NAVY),
                        ],
                    ),
                )
            )

        return ft.Column(
            spacing=10,
            controls=[
                ft.Row(spacing=6, vertical_alignment=ft.CrossAxisAlignment.CENTER, controls=[ft.Icon(name="description", size=17, color=NAVY), ft.Text("CSV Billing Import, Data Export & CA Audit", size=15, weight=ft.FontWeight.W_900, color=NAVY, expand=True)]),
                ft.ElevatedButton(
                    content=ft.Row(alignment=ft.MainAxisAlignment.CENTER, spacing=5, controls=[ft.Icon(name="summarize", size=14, color=WHITE), ft.Text("1-Click CA Audit Summary", size=11, weight=ft.FontWeight.BOLD, color=WHITE)]),
                    bgcolor=EMERALD,
                    height=38,
                    on_click=lambda e: auto_generate_ca_audit(save_file=True),
                ),
                ft.Container(
                    bgcolor=WHITE,
                    border_radius=12,
                    padding=12,
                    border=box_border(BORDER, 1),
                    content=ft.Column(
                        spacing=8,
                        controls=[
                            ft.Text("Import Historical Maintenance Billing & Payments (CSV)", size=12, weight=ft.FontWeight.BOLD, color=NAVY),
                            ft.Row(
                                spacing=6,
                                controls=[
                                    ft.OutlinedButton(content=ft.Row(spacing=4, controls=[ft.Icon(name="download", size=13, color=NAVY), ft.Text("Sample CSV", size=10, weight=ft.FontWeight.BOLD, color=NAVY)]), expand=True, on_click=download_sample_csv),
                                    ft.OutlinedButton(content=ft.Row(spacing=4, controls=[ft.Icon(name="edit_note", size=13, color=NAVY), ft.Text("Load Sample", size=10, weight=ft.FontWeight.BOLD, color=NAVY)]), expand=True, on_click=load_sample_editor),
                                ],
                            ),
                            tf_csv,
                            ft.ElevatedButton(
                                content=ft.Text("Validate & Import CSV", size=11, weight=ft.FontWeight.BOLD, color=WHITE),
                                bgcolor=NAVY,
                                height=36,
                                on_click=validate_and_import,
                            ),
                        ],
                    ),
                ),
                ft.Container(
                    bgcolor=WHITE,
                    border_radius=12,
                    padding=12,
                    border=box_border(BORDER, 1),
                    content=ft.Column(spacing=6, controls=[ft.Text("Export Society Ledgers (Downloads Folder)", size=12, weight=ft.FontWeight.BOLD, color=NAVY), *export_tiles]),
                ),
            ],
        )

    # ==========================================
    # 8. BANK & BILLING RULES + CUSTOM QR
    # ==========================================
    def build_bank_billing_rules():
        """Build bank details, custom QR configuration, and penalty rule settings."""
        br = state["bank_rules"]
        locked = state["rules_locked"]

        tf_bank = ft.TextField(value=br["bank_name"], label="Bank Name", disabled=locked, text_size=12, border_radius=9, bgcolor=WHITE, border_color=BORDER)
        tf_ifsc = ft.TextField(value=br["ifsc"], label="IFSC Code", disabled=locked, text_size=12, border_radius=9, bgcolor=WHITE, border_color=BORDER)
        tf_acc_name = ft.TextField(value=br["account_name"], label="Society Bank Account Name", disabled=locked, text_size=12, border_radius=9, bgcolor=WHITE, border_color=BORDER)
        tf_acc_no = ft.TextField(value=br["account_no"], label="Account Number", disabled=locked, text_size=12, border_radius=9, bgcolor=WHITE, border_color=BORDER)
        tf_upi = ft.TextField(value=br["upi_id"], label="Official Society UPI ID (VPA)", disabled=locked, text_size=12, border_radius=9, bgcolor=WHITE, border_color=BORDER)
        tf_payee = ft.TextField(value=br["payee_name"], label="UPI Display Payee Name", disabled=locked, text_size=12, border_radius=9, bgcolor=WHITE, border_color=BORDER)
        tf_qr_custom = ft.TextField(value=br["qr_custom_ref"], label="Custom QR String / Payment Link", disabled=locked, text_size=11, border_radius=9, bgcolor=WHITE, border_color=BORDER)
        tf_m_fee = ft.TextField(value=br["monthly_fee"], label="Monthly Fee (₹)", disabled=locked, keyboard_type=ft.KeyboardType.NUMBER, text_size=12, border_radius=9, bgcolor=WHITE, border_color=BORDER)
        tf_m_due = ft.TextField(value=br["monthly_due"], label="Monthly Due Day", disabled=locked, keyboard_type=ft.KeyboardType.NUMBER, text_size=12, border_radius=9, bgcolor=WHITE, border_color=BORDER)
        tf_pen_rate = ft.TextField(value=br["penalty_rate"], label="Penalty Rate (₹)", disabled=locked, keyboard_type=ft.KeyboardType.NUMBER, text_size=12, border_radius=9, bgcolor=WHITE, border_color=BORDER)
        tf_grace = ft.TextField(value=br["grace_days"], label="Grace Period (Days)", disabled=locked, keyboard_type=ft.KeyboardType.NUMBER, text_size=12, border_radius=9, bgcolor=WHITE, border_color=BORDER)

        def save_all_rules(e):
            if state["rules_locked"]:
                toast("Rules are locked. Unlock first to edit.", True)
                return
            br["bank_name"] = (tf_bank.value or "").strip()
            br["ifsc"] = (tf_ifsc.value or "").strip()
            br["account_name"] = (tf_acc_name.value or "").strip()
            br["account_no"] = (tf_acc_no.value or "").strip()
            br["upi_id"] = (tf_upi.value or "").strip()
            br["payee_name"] = (tf_payee.value or "").strip()
            br["qr_custom_ref"] = (tf_qr_custom.value or "").strip()
            br["monthly_fee"] = (tf_m_fee.value or "4500").strip()
            br["monthly_due"] = (tf_m_due.value or "10").strip()
            br["penalty_rate"] = (tf_pen_rate.value or "25").strip()
            br["grace_days"] = (tf_grace.value or "5").strip()
            toast("Bank, QR & Billing Rules saved.")
            refresh()

        return ft.Column(
            spacing=10,
            controls=[
                ft.Row(
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[
                        ft.Row(spacing=6, expand=True, controls=[ft.Icon(name="tune", size=17, color=NAVY), ft.Text("Bank & Billing Rules", size=15, weight=ft.FontWeight.W_900, color=NAVY, expand=True)]),
                        ft.OutlinedButton(
                            content=ft.Text("Unlock" if locked else "Lock", size=10, weight=ft.FontWeight.BOLD, color=NAVY),
                            on_click=lambda e: (state.update({"rules_locked": not locked}), refresh()),
                        ),
                    ],
                ),
                ft.Container(
                    bgcolor=WHITE,
                    border_radius=12,
                    padding=12,
                    border=box_border(BORDER, 1),
                    alignment=ft.Alignment(0, 0),
                    content=ft.Column(
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        spacing=4,
                        controls=[
                            ft.Text("Resident UPI QR Preview", size=12, weight=ft.FontWeight.BOLD, color=NAVY),
                            ft.Container(
                                width=102,
                                height=102,
                                bgcolor=CANVAS,
                                border_radius=10,
                                border=box_border(NAVY, 1.5),
                                alignment=ft.Alignment(0, 0),
                                content=ft.Icon(name="qr_code_2", size=78, color=NAVY),
                            ),
                            ft.Text(br["payee_name"], size=11, weight=ft.FontWeight.BOLD, color=NAVY),
                            ft.Text(br["upi_id"], size=10, weight=ft.FontWeight.BOLD, color=EMERALD),
                            ft.Text(br["qr_custom_ref"], size=9, color=TEXT_MUTED),
                        ],
                    ),
                ),
                ft.Container(
                    bgcolor=WHITE,
                    border_radius=12,
                    padding=12,
                    border=box_border(BORDER, 1),
                    content=ft.Column(
                        spacing=8,
                        controls=[
                            ft.Text("Bank, Custom QR & Penalty Settings", size=12, weight=ft.FontWeight.BOLD, color=NAVY),
                            tf_bank,
                            tf_ifsc,
                            tf_acc_name,
                            tf_acc_no,
                            tf_upi,
                            tf_payee,
                            tf_qr_custom,
                            ft.Row(spacing=8, controls=[ft.Container(expand=True, content=tf_m_fee), ft.Container(expand=True, content=tf_m_due)]),
                            ft.Row(spacing=8, controls=[ft.Container(expand=True, content=tf_pen_rate), ft.Container(expand=True, content=tf_grace)]),
                            ft.ElevatedButton(
                                content=ft.Text("Save All Settings", size=11, weight=ft.FontWeight.BOLD, color=WHITE),
                                bgcolor=NAVY,
                                height=38,
                                on_click=save_all_rules,
                            ),
                        ],
                    ),
                ),
            ],
        )

    # ==========================================
    # 9. GATE & SECURITY OPERATIONS
    # ==========================================
    def build_gate_security():
        """Build Gate & Security Operations with guard creation, active guards, and visitor logs."""
        tf_gate_post = ft.TextField(value="Main Entrance Gate 1", label="Gate Post Name", text_size=12, border_radius=9, bgcolor=WHITE, border_color=BORDER)
        tf_guard_name = ft.TextField(hint_text="e.g. Suresh Patil", label="Guard Full Name", text_size=12, border_radius=9, bgcolor=WHITE, border_color=BORDER)
        tf_guard_mob = ft.TextField(hint_text="9823000011", label="10-Digit Mobile", keyboard_type=ft.KeyboardType.PHONE, max_length=10, text_size=12, border_radius=9, bgcolor=WHITE, border_color=BORDER)
        tf_guard_pin = ft.TextField(hint_text="4455", label="4-Digit PIN", keyboard_type=ft.KeyboardType.NUMBER, max_length=4, text_size=12, border_radius=9, bgcolor=WHITE, border_color=BORDER)
        dd_shift = ft.Dropdown(
            value="Morning (06:00 AM – 02:00 PM)",
            label="Duty Shift",
            text_size=11,
            border_radius=9,
            bgcolor=WHITE,
            border_color=BORDER,
            options=[
                ft.dropdown.Option("Morning (06:00 AM – 02:00 PM)"),
                ft.dropdown.Option("Evening (02:00 PM – 10:00 PM)"),
                ft.dropdown.Option("Night (10:00 PM – 06:00 AM)"),
            ],
        )

        def add_guard_action(e):
            g_name = (tf_guard_name.value or "").strip()
            g_mob = "".join([c for c in (tf_guard_mob.value or "") if c.isdigit()])
            g_pin = "".join([c for c in (tf_guard_pin.value or "") if c.isdigit()])
            g_post = (tf_gate_post.value or "Main Entrance Gate 1").strip()
            shift_short = (dd_shift.value or "Morning").split(" ")[0]

            if not g_name:
                toast("Enter guard full name.", True)
                return
            if len(g_mob) != 10:
                toast("Enter a valid 10-digit mobile number.", True)
                return
            if len(g_pin) != 4:
                toast("Enter a 4-digit guard PIN.", True)
                return

            state["guards"].insert(
                0,
                {
                    "name": g_name,
                    "gate": g_post,
                    "mobile": g_mob,
                    "pin": g_pin,
                    "shift": shift_short,
                    "status": "Active",
                },
            )
            toast(f"Added security guard {g_name} (PIN {g_pin}).")
            refresh()

        add_guard_card = ft.Container(
            bgcolor=WHITE,
            border_radius=12,
            padding=12,
            border=box_border(BORDER, 1),
            content=ft.Column(
                spacing=8,
                controls=[
                    ft.Row(
                        spacing=6,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        controls=[
                            ft.Icon(name="shield", size=16, color=EMERALD),
                            ft.Text("Add Security Guard", size=13, weight=ft.FontWeight.BOLD, color=NAVY),
                        ],
                    ),
                    tf_gate_post,
                    tf_guard_name,
                    ft.Row(spacing=8, controls=[ft.Container(expand=True, content=tf_guard_mob), ft.Container(expand=True, content=tf_guard_pin)]),
                    dd_shift,
                    ft.ElevatedButton(
                        content=ft.Row(
                            alignment=ft.MainAxisAlignment.CENTER,
                            spacing=5,
                            controls=[
                                ft.Icon(name="add", size=15, color=WHITE),
                                ft.Text("Add Security Guard", size=11, weight=ft.FontWeight.BOLD, color=WHITE),
                            ],
                        ),
                        bgcolor=NAVY,
                        height=38,
                        style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=9)),
                        on_click=add_guard_action,
                    ),
                ],
            ),
        )

        guard_items = []
        for g in state["guards"]:
            def toggle_guard(e, grd=g):
                grd["status"] = "Disabled" if grd["status"] == "Active" else "Active"
                toast(f"{grd['name']} -> {grd['status']}")
                refresh()

            guard_items.append(
                ft.Container(
                    padding=ft.Padding(0, 8, 0, 8),
                    border=ft.Border(bottom=ft.BorderSide(1, BORDER)),
                    content=ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        controls=[
                            ft.Column(
                                spacing=2,
                                expand=True,
                                controls=[
                                    ft.Row(
                                        spacing=4,
                                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                                        controls=[
                                            ft.Text(g["name"], size=12, weight=ft.FontWeight.BOLD, color=NAVY),
                                            ft.Text("•", size=11, weight=ft.FontWeight.BOLD, color=TEXT_MUTED),
                                            ft.Text(g["gate"], size=11, weight=ft.FontWeight.W_600, color=TEXT_MUTED),
                                        ],
                                    ),
                                    ft.Row(
                                        spacing=6,
                                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                                        controls=[
                                            ft.Text("Mobile:", size=10, color=TEXT_MUTED),
                                            ft.Text(g["mobile"], size=10, weight=ft.FontWeight.BOLD, color=NAVY),
                                            ft.Text("• PIN:", size=10, color=TEXT_MUTED),
                                            ft.Text(g["pin"], size=10, weight=ft.FontWeight.BOLD, color=NAVY),
                                            ft.Text(f"• Shift: {g['shift']}", size=10, weight=ft.FontWeight.W_600, color=TEXT_MUTED),
                                        ],
                                    ),
                                ],
                            ),
                            ft.Row(
                                spacing=6,
                                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                                controls=[
                                    status_pill(g["status"]),
                                    ft.OutlinedButton(
                                        content=ft.Text("Disable" if g["status"] == "Active" else "Enable", size=10, weight=ft.FontWeight.BOLD, color=NAVY),
                                        height=28,
                                        on_click=toggle_guard,
                                    ),
                                ],
                            ),
                        ],
                    ),
                )
            )

        active_guards_card = ft.Container(
            bgcolor=WHITE,
            border_radius=12,
            padding=12,
            border=box_border(BORDER, 1),
            content=ft.Column(
                spacing=4,
                controls=[
                    ft.Text(f"Active Gate Guards ({len(state['guards'])})", size=13, weight=ft.FontWeight.BOLD, color=NAVY),
                    *guard_items,
                ],
            ),
        )

        tf_v_search = ft.TextField(
            value=state["visitor_search"],
            hint_text="Search flat, visitor, vehicle",
            text_size=11,
            border_radius=8,
            bgcolor=WHITE,
            border_color=BORDER,
            on_change=lambda e: (state.update({"visitor_search": e.control.value or ""}), refresh()),
        )
        dd_v_status = ft.Dropdown(
            value=state["visitor_status_filter"],
            text_size=11,
            border_radius=8,
            bgcolor=WHITE,
            border_color=BORDER,
            options=[
                ft.dropdown.Option("All Statuses"),
                ft.dropdown.Option("Pre-Approved"),
                ft.dropdown.Option("Inside Campus"),
                ft.dropdown.Option("Checked Out"),
            ],
            on_change=lambda e: (state.update({"visitor_status_filter": e.control.value or "All Statuses"}), refresh()),
        )

        vq = (state["visitor_search"] or "").strip().lower()
        vs_filter = state["visitor_status_filter"]
        filtered_logs = [
            vl for vl in state["visitor_logs"]
            if (vs_filter == "All Statuses" or vl["status"] == vs_filter)
            and (
                not vq
                or vq in vl["flat"].lower()
                or vq in vl["visitor"].lower()
                or vq in vl["vehicle"].lower()
                or vq in vl["category"].lower()
            )
        ]

        log_rows = []
        for vl in filtered_logs:
            log_rows.append(
                ft.Container(
                    padding=ft.Padding(0, 8, 0, 8),
                    border=ft.Border(bottom=ft.BorderSide(1, BORDER)),
                    content=ft.Column(
                        spacing=3,
                        controls=[
                            ft.Row(
                                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                                controls=[
                                    ft.Row(
                                        spacing=8,
                                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                                        controls=[
                                            ft.Text(vl["flat"], size=11, weight=ft.FontWeight.W_900, color=NAVY),
                                            ft.Text(vl["visitor"], size=12, weight=ft.FontWeight.BOLD, color=NAVY),
                                            ft.Text(vl["category"], size=9, weight=ft.FontWeight.BOLD, color=TEXT_MUTED),
                                        ],
                                    ),
                                    status_pill(vl["status"]),
                                ],
                            ),
                            ft.Text(vl["vehicle"], size=10, weight=ft.FontWeight.W_600, color=TEXT_MUTED),
                            ft.Row(
                                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                                controls=[
                                    ft.Text(f"Entry / Valid: {vl['entry_valid']}", size=10, weight=ft.FontWeight.W_600, color=TEXT_MUTED),
                                    ft.Text(f"Exit: {vl['exit']}", size=10, weight=ft.FontWeight.BOLD, color=NAVY),
                                ],
                            ),
                        ],
                    ),
                )
            )

        visitor_logs_card = ft.Container(
            bgcolor=WHITE,
            border_radius=12,
            padding=12,
            border=box_border(BORDER, 1),
            content=ft.Column(
                spacing=6,
                controls=[
                    ft.Text(f"Society Visitor Logs ({len(filtered_logs)})", size=13, weight=ft.FontWeight.BOLD, color=NAVY),
                    tf_v_search,
                    dd_v_status,
                    *log_rows,
                ],
            ),
        )

        return ft.Column(
            spacing=10,
            controls=[
                ft.Row(
                    spacing=6,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[
                        ft.Icon(name="admin_panel_settings", size=18, color=NAVY),
                        ft.Text("Gate & Security Operations", size=16, weight=ft.FontWeight.W_900, color=NAVY),
                    ],
                ),
                ft.Text("Manage gate security personnel PINs and audit society-wide visitor logs.", size=11, weight=ft.FontWeight.W_600, color=TEXT_MUTED),
                add_guard_card,
                active_guards_card,
                visitor_logs_card,
            ],
        )

    # ==========================================
    # 10. CHANGE PASSWORD
    # ==========================================
    def build_change_password():
        """Build password change form for Committee Admin."""
        tf_new = ft.TextField(label="New Committee Password", password=True, can_reveal_password=True, text_size=12, border_radius=9, bgcolor=WHITE, border_color=BORDER)
        tf_cfm = ft.TextField(label="Confirm Password", password=True, can_reveal_password=True, text_size=12, border_radius=9, bgcolor=WHITE, border_color=BORDER)

        def save_pwd(e):
            p1 = (tf_new.value or "").strip()
            p2 = (tf_cfm.value or "").strip()
            if len(p1) < 4 or p1 != p2:
                toast("Password must be at least 4 characters and match.", True)
                return
            state["password"] = p1
            toast("Committee password updated.")
            go_section("Overview")

        return ft.Column(
            spacing=10,
            controls=[
                ft.Row(spacing=6, vertical_alignment=ft.CrossAxisAlignment.CENTER, controls=[ft.Icon(name="lock_reset", size=17, color=NAVY), ft.Text("Change Password", size=15, weight=ft.FontWeight.W_900, color=NAVY)]),
                ft.Container(
                    bgcolor=WHITE,
                    border_radius=12,
                    padding=12,
                    border=box_border(BORDER, 1),
                    content=ft.Column(spacing=8, controls=[tf_new, tf_cfm, ft.ElevatedButton(content=ft.Text("Update Password", size=11, weight=ft.FontWeight.BOLD, color=WHITE), bgcolor=NAVY, height=36, on_click=save_pwd)]),
                ),
            ],
        )

    # ==========================================
    # DRAWER, TOP BAR & ANIMATED RENDER LOOP
    # ==========================================
    sidebar_menu = [
        ("Overview", "grid_view_rounded", None),
        ("Billing & Approvals", "receipt_long", "1"),
        ("Members & Flats", "group", None),
        ("Society Expenses", "currency_rupee", None),
        ("Facility Bookings", "calendar_month", str(pending_bookings_count())),
        ("AGM Polls & Notices", "how_to_vote", None),
        ("CSV Import & Audit", "description", None),
        ("Bank & Billing Rules", "tune", None),
        ("Gate & Security", "shield", None),
        ("Change Password", "lock_reset", None),
    ]

    def build_drawer():
        """Build collapsible navigation drawer."""
        nav_items = []
        for label, ic, badge_txt in sidebar_menu:
            active = state["section"] == label
            trailing = []
            if badge_txt and badge_txt != "0":
                trailing.append(
                    ft.Container(
                        bgcolor=AMBER_BG,
                        padding=ft.Padding(6, 1, 6, 1),
                        border_radius=10,
                        content=ft.Text(badge_txt, size=9, weight=ft.FontWeight.BOLD, color=AMBER_TEXT),
                    )
                )
            nav_items.append(
                ft.Container(
                    bgcolor=WHITE if active else "transparent",
                    border_radius=8,
                    padding=ft.Padding(9, 7, 9, 7),
                    on_click=lambda e, sec=label: go_section(sec),
                    content=ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        controls=[
                            ft.Row(
                                spacing=8,
                                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                                controls=[
                                    ft.Icon(name=ic, size=15, color=NAVY if active else "#CBD5E1"),
                                    ft.Text(label, size=11, weight=ft.FontWeight.BOLD if active else ft.FontWeight.W_600, color=NAVY if active else "#E2E8F0"),
                                ],
                            ),
                            *trailing,
                        ],
                    ),
                )
            )

        return ft.Container(
            width=242,
            bgcolor=NAVY_DARK,
            padding=ft.Padding(12, 38, 12, 14),
            content=ft.Column(
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                controls=[
                    ft.Column(
                        spacing=3,
                        scroll=ft.ScrollMode.AUTO,
                        expand=True,
                        controls=[
                            ft.Row(
                                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                                controls=[
                                    ft.Text("PARISAR®", size=14, weight=ft.FontWeight.W_900, color=WHITE),
                                    ft.IconButton(icon="close", icon_size=15, icon_color="#94A3B8", on_click=lambda e: (state.update({"drawer_open": False}), refresh())),
                                ],
                            ),
                            ft.Text(state["society"], size=11, weight=ft.FontWeight.BOLD, color=WHITE),
                            ft.Text("Committee Admin • @florencia", size=9, weight=ft.FontWeight.W_600, color="#94A3B8"),
                            ft.Divider(height=6, color="#1E293B"),
                            *nav_items,
                        ],
                    ),
                    ft.Column(
                        spacing=5,
                        controls=[
                            ft.Divider(height=5, color="#1E293B"),
                            ft.Text(state["admin_name"], size=11, weight=ft.FontWeight.BOLD, color=WHITE),
                            ft.Text(f"Secretary / Committee • Flat {state['flat_no']}", size=9, weight=ft.FontWeight.W_600, color="#94A3B8"),
                            ft.OutlinedButton(
                                content=ft.Row(alignment=ft.MainAxisAlignment.CENTER, spacing=5, controls=[ft.Icon(name="logout", size=13, color=WHITE), ft.Text("Sign Out", size=11, weight=ft.FontWeight.BOLD, color=WHITE)]),
                                height=32,
                                style=ft.ButtonStyle(side=ft.BorderSide(1, "#334155"), shape=ft.RoundedRectangleBorder(radius=8)),
                                on_click=lambda e: on_logout(),
                            ),
                        ],
                    ),
                ],
            ),
        )

    def refresh():
        """Render the current section with safe status-bar padding and smooth fade transition."""
        page.clean()

        menu_btn = ft.Container(
            width=34,
            height=34,
            border_radius=8,
            alignment=ft.Alignment(0, 0),
            on_click=lambda e: (state.update({"drawer_open": not state["drawer_open"]}), refresh()),
            content=ft.Icon(name="menu", size=20, color=NAVY),
        )

        top_bar = ft.Container(
            bgcolor=WHITE,
            padding=ft.Padding(10, 38, 10, 8),
            border=ft.Border(bottom=ft.BorderSide(1, BORDER)),
            content=ft.Row(
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                controls=[
                    ft.Row(
                        spacing=6,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        controls=[
                            menu_btn,
                            ft.Column(spacing=0, controls=[ft.Text("PARISAR®", size=14, weight=ft.FontWeight.W_900, color=NAVY), ft.Text(state["section"], size=10, weight=ft.FontWeight.BOLD, color=TEXT_MUTED)]),
                        ],
                    ),
                    ft.ElevatedButton(
                        content=ft.Row(spacing=4, controls=[ft.Icon(name="add", size=14, color=WHITE), ft.Text("Generate Bill", size=10, weight=ft.FontWeight.BOLD, color=WHITE)]),
                        bgcolor=NAVY,
                        height=30,
                        style=ft.ButtonStyle(
                            padding=ft.Padding(9, 0, 9, 0),
                            shape=ft.RoundedRectangleBorder(radius=8),
                        ),
                        on_click=lambda e: (state.update({"show_generate_modal": True}), refresh()),
                    ),
                ],
            ),
        )

        section_builders = {
            "Overview": build_overview,
            "Billing & Approvals": build_billing_approvals,
            "Members & Flats": build_members_flats,
            "Society Expenses": build_society_expenses,
            "Facility Bookings": build_facility_bookings,
            "AGM Polls & Notices": build_agm_polls_notices,
            "CSV Import & Audit": build_csv_import_audit,
            "Bank & Billing Rules": build_bank_billing_rules,
            "Gate & Security": build_gate_security,
            "Change Password": build_change_password,
        }

        body_anim = ft.Container(
            expand=True,
            padding=12,
            opacity=0,
            offset=ft.Offset(0, 0.02),
            animate_opacity=ft.Animation(220, ft.AnimationCurve.EASE_OUT),
            animate_offset=ft.Animation(220, ft.AnimationCurve.EASE_OUT),
            content=ft.Column(scroll=ft.ScrollMode.AUTO, controls=[section_builders.get(state["section"], build_overview)()]),
        )

        layers = [ft.Column(expand=True, spacing=0, controls=[top_bar, body_anim])]

        if state["drawer_open"]:
            layers.append(ft.Container(expand=True, bgcolor="#66000000", on_click=lambda e: (state.update({"drawer_open": False}), refresh())))
            layers.append(build_drawer())

        if state["show_generate_modal"]:
            layers.append(build_generate_bill_modal())

        page.add(ft.Stack(expand=True, controls=layers))
        page.update()

        async def _fade():
            await asyncio.sleep(0.02)
            body_anim.opacity = 1
            body_anim.offset = ft.Offset(0, 0)
            page.update()

        page.run_task(_fade)

    refresh()
