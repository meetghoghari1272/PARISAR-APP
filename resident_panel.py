import asyncio
from datetime import datetime
import os
import random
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
    side = ft.BorderSide(width, color)
    return ft.Border(top=side, bottom=side, left=side, right=side)


def status_pill(status: str):
    if status in ["Paid", "Approved", "Pre-Approved", "Open", "Verified"]:
        bg, fg = MINT_BG, MINT_TEXT
    elif status in ["Partial", "Pending", "Vote Locked"]:
        bg, fg = BLUE_BG if status == "Partial" else AMBER_BG, BLUE_TEXT if status == "Partial" else AMBER_TEXT
    elif status in ["Unpaid", "Overdue", "Rejected"]:
        bg, fg = RED_BG, RED_TEXT
    else:
        bg, fg = GRAY_BG, TEXT_MUTED

    return ft.Container(
        bgcolor=bg,
        padding=ft.Padding(7, 2, 7, 2),
        border_radius=12,
        content=ft.Text(status, size=10, weight=ft.FontWeight.BOLD, color=fg),
    )


def get_downloads_dir() -> str:
    android_dl = "/storage/emulated/0/Download"
    if os.path.isdir(android_dl):
        return android_dl
    pc_dl = os.path.join(os.path.expanduser("~"), "Downloads")
    os.makedirs(pc_dl, exist_ok=True)
    return pc_dl


def save_to_downloads(filename: str, content: str, on_toast):
    safe_name = os.path.basename(filename or "PARISAR_Doc.txt")
    target = os.path.join(get_downloads_dir(), safe_name)
    try:
        with open(target, "w", encoding="utf-8") as f:
            f.write(content)
        on_toast(f"Downloaded to Downloads: {safe_name}")
    except Exception as exc:
        on_toast(f"Download failed: {exc}", True)


async def send_whatsapp_to_number(page: ft.Page, phone: str, message: str, on_toast):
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
            on_toast("WhatsApp launch nahi thayu — number ane WhatsApp check karo.", True)
        else:
            on_toast(f"WhatsApp open thayo ({digits or 'Recipient'})...")
    except Exception:
        on_toast("WhatsApp open karvama error aavi.", True)


def render_resident_app(page: ft.Page, resident_name: str, flat_no: str, society: str, on_logout):
    page.clean()
    page.bgcolor = CANVAS
    page.scroll = None

    state = {
        "section": "Dashboard",
        "nav_stack": ["Dashboard"],
        "drawer_open": False,
        "resident_name": resident_name or "Aarav Kulkarni",
        "flat_no": flat_no or "A-502",
        "society": society or "Florencia Residency CHS Ltd.",
        "password": "user123",
        "upi_id": "florencia.chs@hdfcbank",
        "expense_filter": "All Categories (5)",
        "invoices": [
            {
                "id": "INV-NOV",
                "title": "Nov 2026 Maintenance",
                "due_date": "10 Nov 2026",
                "desc": "Base ₹4,500 + Penalty ₹125",
                "base": 4500,
                "penalty": 125,
                "paid": 0,
                "balance": 4625,
                "status": "Unpaid",
            },
            {
                "id": "INV-OCT",
                "title": "Oct 2026 Maintenance",
                "due_date": "10 Oct 2026",
                "desc": "Base ₹4,500",
                "base": 4500,
                "penalty": 0,
                "paid": 2500,
                "balance": 2000,
                "status": "Partial",
            },
            {
                "id": "INV-SEP",
                "title": "Sep 2026 Maintenance",
                "due_date": "10 Sep 2026",
                "desc": "Base ₹4,500",
                "base": 4500,
                "penalty": 0,
                "paid": 4500,
                "balance": 0,
                "status": "Paid",
            },
        ],
        "receipts": [
            {"date": "07 Sep 2026", "utr": "UTR625190847112", "mode": "UPI", "amount": 4500, "status": "Approved"},
            {"date": "09 Oct 2026", "utr": "UTR628219044318", "mode": "UPI", "amount": 2500, "status": "Approved"},
        ],
        "visitors": [
            {
                "name": "Rohan Mehta",
                "category": "GUEST",
                "phone": "9823011220",
                "pin": "4829",
                "meta": "MH12 TR 4821 • Valid till 25 Nov 2026",
                "status": "Pre-Approved",
            },
            {
                "name": "Santosh Kumar",
                "category": "DELIVERY",
                "phone": "",
                "pin": "",
                "meta": "Amazon Logistics • In: 01 Dec 2026, 04:42 PM",
                "status": "Checked Out",
            },
        ],
        "expenses": [
            {
                "date": "05 Nov 2026",
                "category": "Security Services",
                "title": "November Guard Agency Retainer (6 Guards)",
                "vendor": "Raksha Shield Security Pvt. Ltd.",
                "ref": "INV-RS-2026-1104",
                "amount": 96000,
            },
            {
                "date": "12 Nov 2026",
                "category": "Electricity (Common Area & Lifts)",
                "title": "MSEDCL Common Area & Lift Electricity Bill",
                "vendor": "MSEDCL Pune",
                "ref": "MSEDCL-4918273",
                "amount": 42850,
            },
            {
                "date": "14 Nov 2026",
                "category": "Lift & Elevator AMC",
                "title": "KONE Passenger Lift Quarterly AMC",
                "vendor": "KONE Elevator India Pvt. Ltd.",
                "ref": "CHQ-004819",
                "amount": 28500,
            },
            {
                "date": "16 Nov 2026",
                "category": "Housekeeping & Sanitation",
                "title": "Housekeeping & Garbage Segregation Staff",
                "vendor": "Swachh Facility Services",
                "ref": "SFS-26-889",
                "amount": 34000,
            },
            {
                "date": "22 Oct 2026",
                "category": "CA Audit & Legal Fees",
                "title": "Statutory Cooperative Audit & ITR Filing",
                "vendor": "M/s Deshpande & Associates CA",
                "ref": "CA-FY2526-09",
                "amount": 18000,
            },
        ],
        "polls": [
            {
                "id": "POLL-04",
                "title": "AGM Resolution 04: Rooftop 40 kW Solar Net-Metering Plant",
                "desc": "Approve ₹18.5 Lakh capital outlay from Sinking Fund for 40 kW rooftop solar panels across Wings A, B & C.",
                "meta": "Closes 30 Nov 2026 • 3 flats voted • Proposed by Rajeshwari Deshmukh",
                "selected_idx": 0,
                "voted_idx": None,
                "options": [
                    {"label": "Approve Solar Installation from Sinking Fund", "votes": 2, "pct": 67},
                    {"label": "Defer to Next FY & Request 3 Additional Quotes", "votes": 1, "pct": 33},
                    {"label": "Reject Proposal", "votes": 0, "pct": 0},
                ],
            },
            {
                "id": "POLL-05",
                "title": "EV Charging Policy in Stilt Parking Bays",
                "desc": "Standardize individual 3.3 kW EV meter sub-connections with safety MCB & fire extinguisher audit.",
                "meta": "Closes 05 Dec 2026 • 0 flats voted • Proposed by Rajeshwari Deshmukh",
                "selected_idx": 0,
                "voted_idx": None,
                "options": [
                    {"label": "Permit Individual Sub-Meter EV Points", "votes": 0, "pct": 0},
                    {"label": "Install 4 Shared Fast Chargers Only", "votes": 0, "pct": 0},
                ],
            },
        ],
        "amenities": {
            "Clubhouse Banquet Hall (₹3,500)": 3500,
            "Terrace Party (₹2,500)": 2500,
            "Multipurpose Hall (₹3,000)": 3000,
        },
        "bookings": [
            {
                "amenity": "Clubhouse Banquet Hall",
                "slot": "02 Dec 2026 • 09:00 AM – 01:00 PM • 40 guests • ₹3,500",
                "purpose": "Family Get-Together",
                "note": "",
                "status": "Pending",
            },
            {
                "amenity": "Clubhouse Banquet Hall",
                "slot": "06 Dec 2026 • 05:00 PM – 10:00 PM • 45 guests • ₹3,500",
                "purpose": "Parents 35th Anniversary Dinner",
                "note": "Committee note: Approved. Please ensure music stops by 10:00 PM.",
                "status": "Approved",
            },
        ],
        "notices": [
            {
                "tag": "AGM • 18 NOV 2026",
                "title": "Annual General Meeting (AGM) — Sunday, 29 Nov 2026 at 10:30 AM",
                "body": "All flat owners are requested to attend the FY 2026–27 AGM in the Clubhouse Banquet Hall.",
            },
            {
                "tag": "MAINTENANCE • 19 NOV 2026",
                "title": "Overhead Water Tank Cleaning — Wing B",
                "body": "Scheduled chlorination and cleaning of Wing B overhead tank on Saturday, 21 Nov 2026 from 11:00 AM to 03:30 PM.",
            },
        ],
    }

    def toast(msg: str, is_error: bool = False):
        sb = ft.SnackBar(
            content=ft.Text(msg, size=11, color=WHITE, weight=ft.FontWeight.W_500),
            bgcolor=RED_TEXT if is_error else EMERALD_DARK,
            behavior=ft.SnackBarBehavior.FLOATING,
            margin=10,
        )
        page.overlay.append(sb)
        sb.open = True
        page.update()

    def total_dues() -> int:
        return sum(inv["balance"] for inv in state["invoices"] if inv["balance"] > 0)

    def go_section(sec: str):
        state["section"] = sec
        state["drawer_open"] = False
        if not state["nav_stack"] or state["nav_stack"][-1] != sec:
            state["nav_stack"].append(sec)
        refresh()

    def handle_back():
        if state["drawer_open"]:
            state["drawer_open"] = False
            refresh()
            return
        if len(state["nav_stack"]) > 1:
            state["nav_stack"].pop()
            state["section"] = state["nav_stack"][-1]
            refresh()
            return
        if state["section"] != "Dashboard":
            state["section"] = "Dashboard"
            state["nav_stack"] = ["Dashboard"]
            refresh()
        else:
            toast("Ame Dashboard par chhiye.")

    page.on_view_pop = lambda e: handle_back()
    page.on_keyboard_event = lambda e: handle_back() if e.key in ["Escape", "BrowserBack", "GoBack"] else None

    # ==========================================
    # 1. DASHBOARD
    # ==========================================
    def build_dashboard():
        dues = total_dues()
        exp_sum = sum(x["amount"] for x in state["expenses"])

        kpi_1 = ft.Container(
            bgcolor=WHITE,
            border_radius=12,
            padding=12,
            border=box_border(BORDER, 1),
            content=ft.Column(
                spacing=4,
                controls=[
                    ft.Text("My Outstanding Maintenance Dues", size=11, color=TEXT_MUTED),
                    ft.Text(f"₹{dues:,}", size=19, weight=ft.FontWeight.BOLD, color=NAVY),
                    ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        controls=[
                            ft.Text("2 open invoices", size=10, color=TEXT_MUTED),
                            ft.TextButton(
                                content=ft.Text("Pay via UPI QR →", size=11, weight=ft.FontWeight.BOLD, color=EMERALD),
                                on_click=lambda e: go_section("Pay Maintenance"),
                            ),
                        ],
                    ),
                ],
            ),
        )

        kpi_2 = ft.Container(
            bgcolor=WHITE,
            border_radius=12,
            padding=12,
            border=box_border(BORDER, 1),
            content=ft.Column(
                spacing=4,
                controls=[
                    ft.Text("Society Collections (Dec 2026)", size=11, color=TEXT_MUTED),
                    ft.Text("₹0", size=19, weight=ft.FontWeight.BOLD, color=EMERALD),
                    ft.Text("Verified deposits across 120 flats", size=10, color=TEXT_MUTED),
                ],
            ),
        )

        kpi_3 = ft.Container(
            bgcolor=WHITE,
            border_radius=12,
            padding=12,
            border=box_border(BORDER, 1),
            content=ft.Column(
                spacing=4,
                controls=[
                    ft.Text("Society Expenses (Dec 2026)", size=11, color=TEXT_MUTED),
                    ft.Text(f"₹{exp_sum:,}", size=19, weight=ft.FontWeight.BOLD, color=NAVY),
                    ft.TextButton(
                        content=ft.Text("Inspect Expense Ledger →", size=11, weight=ft.FontWeight.BOLD, color=NAVY),
                        on_click=lambda e: go_section("Society Expenses"),
                    ),
                ],
            ),
        )

        inv_rows = []
        for inv in state["invoices"]:
            inv_rows.append(
                ft.Container(
                    padding=ft.Padding(0, 8, 0, 8),
                    border=ft.Border(bottom=ft.BorderSide(1, BORDER)),
                    content=ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        controls=[
                            ft.Column(
                                spacing=2,
                                expand=True,
                                controls=[
                                    ft.Text(inv["title"], size=12, weight=ft.FontWeight.BOLD, color=NAVY),
                                    ft.Text(f"Due {inv['due_date']} • {inv['desc']}", size=10, color=TEXT_MUTED),
                                ],
                            ),
                            ft.Column(
                                horizontal_alignment=ft.CrossAxisAlignment.END,
                                spacing=3,
                                controls=[
                                    ft.Text(f"₹{inv['balance'] if inv['balance'] > 0 else inv['base']:,}", size=12, weight=ft.FontWeight.BOLD, color=NAVY),
                                    status_pill(inv["status"]),
                                ],
                            ),
                        ],
                    ),
                )
            )

        invoices_card = ft.Container(
            bgcolor=WHITE,
            border_radius=12,
            padding=12,
            border=box_border(BORDER, 1),
            content=ft.Column(
                spacing=4,
                controls=[
                    ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        controls=[
                            ft.Text(f"Recent Invoices • Flat {state['flat_no']}", size=13, weight=ft.FontWeight.BOLD, color=NAVY),
                            ft.TextButton(
                                content=ft.Text("Full Passbook", size=11, color=TEXT_MUTED),
                                on_click=lambda e: go_section("My Ledger"),
                            ),
                        ],
                    ),
                    *inv_rows,
                ],
            ),
        )

        notice_items = []
        for n in state["notices"]:
            notice_items.append(
                ft.Container(
                    padding=ft.Padding(0, 6, 0, 6),
                    border=ft.Border(bottom=ft.BorderSide(1, BORDER)),
                    content=ft.Column(
                        spacing=2,
                        controls=[
                            ft.Text(n["tag"], size=9, weight=ft.FontWeight.BOLD, color=EMERALD),
                            ft.Text(n["title"], size=12, weight=ft.FontWeight.BOLD, color=NAVY),
                            ft.Text(n["body"], size=10, color=TEXT_MUTED),
                        ],
                    ),
                )
            )

        notices_card = ft.Container(
            bgcolor=WHITE,
            border_radius=12,
            padding=12,
            border=box_border(BORDER, 1),
            content=ft.Column(
                spacing=4,
                controls=[
                    ft.Row(
                        spacing=5,
                        controls=[
                            ft.Icon(name="notifications_none", size=15, color=NAVY),
                            ft.Text("Society Notices", size=13, weight=ft.FontWeight.BOLD, color=NAVY),
                        ],
                    ),
                    *notice_items,
                ],
            ),
        )

        return ft.Column(
            spacing=10,
            controls=[
                ft.Text(f"Flat {state['flat_no']} • FY 2026–27", size=10, color=TEXT_MUTED),
                ft.Row(
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    controls=[
                        ft.Text(f"Welcome, {state['resident_name']}", size=16, weight=ft.FontWeight.BOLD, color=NAVY, expand=True),
                        ft.Container(
                            bgcolor=MINT_BG,
                            padding=ft.Padding(7, 3, 7, 3),
                            border_radius=12,
                            content=ft.Text("0% Direct-to-Bank", size=9, weight=ft.FontWeight.BOLD, color=MINT_TEXT),
                        ),
                    ],
                ),
                kpi_1,
                kpi_2,
                kpi_3,
                invoices_card,
                notices_card,
            ],
        )

    # ==========================================
    # 2. PAY MAINTENANCE
    # ==========================================
    def build_pay_maintenance():
        open_invs = [x for x in state["invoices"] if x["balance"] > 0]
        inv_opts = [ft.dropdown.Option(f"{x['title']} — Bal ₹{x['balance']:,} (Due {x['due_date']})") for x in open_invs]
        if not inv_opts:
            inv_opts = [ft.dropdown.Option("Dec 2026 Maintenance — ₹4,500")]

        dd_inv = ft.Dropdown(value=inv_opts[0].key, text_size=11, border_radius=9, bgcolor=WHITE, border_color=BORDER, options=inv_opts)
        tf_amt = ft.TextField(
            value=str(open_invs[0]["balance"] if open_invs else 4500),
            label="Amount Paid (₹)",
            keyboard_type=ft.KeyboardType.NUMBER,
            text_size=12,
            border_radius=9,
            bgcolor=WHITE,
            border_color=BORDER,
        )
        dd_mode = ft.Dropdown(
            value="UPI (GPay / PhonePe / Paytm)",
            label="Payment Mode",
            text_size=11,
            border_radius=9,
            bgcolor=WHITE,
            border_color=BORDER,
            options=[
                ft.dropdown.Option("UPI (GPay / PhonePe / Paytm)"),
                ft.dropdown.Option("NEFT / IMPS"),
                ft.dropdown.Option("RTGS"),
            ],
        )
        tf_utr = ft.TextField(
            hint_text="e.g. UTR632591820411",
            label="UPI Transaction ID / UTR Reference",
            text_size=12,
            border_radius=9,
            bgcolor=WHITE,
            border_color=BORDER,
        )
        tf_date = ft.TextField(
            value=datetime.now().strftime("%d-%m-%Y"),
            label="Payment Date",
            text_size=12,
            border_radius=9,
            bgcolor=WHITE,
            border_color=BORDER,
        )
        tf_proof = ft.TextField(
            hint_text="Receipt file name (e.g. gpay_receipt.jpg)",
            label="Payment Screenshot / Receipt (Optional)",
            text_size=11,
            border_radius=9,
            bgcolor=WHITE,
            border_color=BORDER,
        )
        tf_remark = ft.TextField(
            hint_text="Paid via GPay / NEFT",
            label="Remarks (Optional)",
            text_size=11,
            border_radius=9,
            bgcolor=WHITE,
            border_color=BORDER,
        )

        def submit_proof(e):
            utr = (tf_utr.value or "").strip()
            if len(utr) < 5:
                toast("Valid UTR / Transaction ID nakho.", True)
                return
            try:
                amt_val = int(float((tf_amt.value or "0").strip()))
            except Exception:
                amt_val = 0
            if amt_val <= 0:
                toast("Valid amount nakho.", True)
                return

            mode_short = "UPI" if "UPI" in (dd_mode.value or "") else (dd_mode.value or "UPI")
            state["receipts"].insert(
                0,
                {
                    "date": (tf_date.value or "").strip() or datetime.now().strftime("%d %b %Y"),
                    "utr": utr,
                    "mode": mode_short,
                    "amount": amt_val,
                    "status": "Pending",
                },
            )

            for inv in state["invoices"]:
                if inv["balance"] > 0:
                    inv["paid"] += amt_val
                    inv["balance"] = max(0, (inv["base"] + inv["penalty"]) - inv["paid"])
                    inv["status"] = "Paid" if inv["balance"] == 0 else "Partial"
                    break

            toast(f"Payment proof ({utr}) submitted for approval!")
            go_section("My Ledger")

        qr_card = ft.Container(
            bgcolor=WHITE,
            border_radius=12,
            padding=12,
            border=box_border(BORDER, 1),
            content=ft.Column(
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=6,
                controls=[
                    ft.Container(
                        width=108,
                        height=108,
                        bgcolor=CANVAS,
                        border_radius=10,
                        border=box_border(NAVY, 1.5),
                        alignment=ft.Alignment(0, 0),
                        content=ft.Icon(name="qr_code_2", size=84, color=NAVY),
                    ),
                    ft.Text(state["society"], size=12, weight=ft.FontWeight.BOLD, color=NAVY),
                    ft.Text(f"UPI ID: {state['upi_id']}", size=11, weight=ft.FontWeight.W_600, color=EMERALD),
                    ft.Text("Scan with GPay, PhonePe, Paytm, or BHIM.", size=10, color=TEXT_MUTED),
                    ft.Divider(height=8, color=BORDER),
                    ft.Row(alignment=ft.MainAxisAlignment.SPACE_BETWEEN, controls=[ft.Text("Bank Name", size=10, color=TEXT_MUTED), ft.Text("HDFC Bank Ltd.", size=10, weight=ft.FontWeight.BOLD, color=NAVY)]),
                    ft.Row(alignment=ft.MainAxisAlignment.SPACE_BETWEEN, controls=[ft.Text("Account No.", size=10, color=TEXT_MUTED), ft.Text("50200048291044", size=10, weight=ft.FontWeight.BOLD, color=NAVY)]),
                    ft.Row(alignment=ft.MainAxisAlignment.SPACE_BETWEEN, controls=[ft.Text("IFSC Code", size=10, color=TEXT_MUTED), ft.Text("HDFC0001824", size=10, weight=ft.FontWeight.BOLD, color=NAVY)]),
                ],
            ),
        )

        form_card = ft.Container(
            bgcolor=WHITE,
            border_radius=12,
            padding=12,
            border=box_border(BORDER, 1),
            content=ft.Column(
                spacing=8,
                controls=[
                    ft.Text("Submit Payment Proof", size=13, weight=ft.FontWeight.BOLD, color=NAVY),
                    dd_inv,
                    tf_amt,
                    dd_mode,
                    tf_utr,
                    tf_date,
                    tf_proof,
                    tf_remark,
                    ft.ElevatedButton(
                        content=ft.Text("Submit Payment Proof", size=12, weight=ft.FontWeight.BOLD, color=WHITE),
                        bgcolor=EMERALD,
                        height=40,
                        style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=9)),
                        on_click=submit_proof,
                    ),
                ],
            ),
        )

        return ft.Column(
            spacing=10,
            controls=[
                ft.Text("Pay Maintenance Dues", size=16, weight=ft.FontWeight.BOLD, color=NAVY),
                ft.Text("Pay via UPI QR or NEFT/IMPS and submit UTR below.", size=11, color=TEXT_MUTED),
                qr_card,
                form_card,
            ],
        )

    # ==========================================
    # 3. MY LEDGER
    # ==========================================
    def build_my_ledger():
        def export_passbook(e):
            lines = [
                f"PARISAR PASSBOOK - FLAT {state['flat_no']} ({state['resident_name']})",
                f"Society: {state['society']}",
                "",
                "--- INVOICES ---",
            ]
            for i in state["invoices"]:
                lines.append(f"{i['title']} | Due: {i['due_date']} | Base: ₹{i['base']} | Pen: ₹{i['penalty']} | Paid: ₹{i['paid']} | Bal: ₹{i['balance']} | {i['status']}")
            lines.append("")
            lines.append("--- RECEIPTS ---")
            for r in state["receipts"]:
                lines.append(f"{r['date']} | {r['utr']} | {r['mode']} | ₹{r['amount']} | {r['status']}")
            save_to_downloads(f"Passbook_{state['flat_no']}.txt", "\n".join(lines), toast)

        inv_cards = []
        for i in state["invoices"]:
            inv_cards.append(
                ft.Container(
                    padding=ft.Padding(0, 7, 0, 7),
                    border=ft.Border(bottom=ft.BorderSide(1, BORDER)),
                    content=ft.Column(
                        spacing=3,
                        controls=[
                            ft.Row(
                                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                                controls=[
                                    ft.Text(i["title"], size=12, weight=ft.FontWeight.BOLD, color=NAVY),
                                    status_pill(i["status"]),
                                ],
                            ),
                            ft.Text(f"Due: {i['due_date']} • Base ₹{i['base']:,} • Penalty ₹{i['penalty']:,}", size=10, color=TEXT_MUTED),
                            ft.Text(f"Paid: ₹{i['paid']:,}  |  Balance: ₹{i['balance']:,}", size=11, weight=ft.FontWeight.W_600, color=NAVY),
                        ],
                    ),
                )
            )

        rec_cards = []
        for r in state["receipts"]:
            rec_cards.append(
                ft.Container(
                    padding=ft.Padding(0, 6, 0, 6),
                    border=ft.Border(bottom=ft.BorderSide(1, BORDER)),
                    content=ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        controls=[
                            ft.Column(
                                spacing=1,
                                controls=[
                                    ft.Text(f"{r['date']} • {r['mode']}", size=11, weight=ft.FontWeight.BOLD, color=NAVY),
                                    ft.Text(r["utr"], size=10, color=TEXT_MUTED),
                                ],
                            ),
                            ft.Column(
                                horizontal_alignment=ft.CrossAxisAlignment.END,
                                spacing=2,
                                controls=[
                                    ft.Text(f"₹{r['amount']:,}", size=11, weight=ft.FontWeight.BOLD, color=NAVY),
                                    status_pill(r["status"]),
                                ],
                            ),
                        ],
                    ),
                )
            )

        return ft.Column(
            spacing=10,
            controls=[
                ft.Row(
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    controls=[
                        ft.Column(
                            spacing=1,
                            controls=[
                                ft.Text(f"Flat {state['flat_no']} Passbook", size=16, weight=ft.FontWeight.BOLD, color=NAVY),
                                ft.Text("Invoices & payment receipts history", size=10, color=TEXT_MUTED),
                            ],
                        ),
                        ft.OutlinedButton(
                            content=ft.Row(
                                spacing=4,
                                controls=[
                                    ft.Icon(name="download", size=13, color=NAVY),
                                    ft.Text("Save", size=10, weight=ft.FontWeight.BOLD, color=NAVY),
                                ],
                            ),
                            height=32,
                            on_click=export_passbook,
                        ),
                    ],
                ),
                ft.Container(
                    bgcolor=WHITE,
                    border_radius=12,
                    padding=12,
                    border=box_border(BORDER, 1),
                    content=ft.Column(spacing=4, controls=[ft.Text("Invoices Issued", size=13, weight=ft.FontWeight.BOLD, color=NAVY), *inv_cards]),
                ),
                ft.Container(
                    bgcolor=WHITE,
                    border_radius=12,
                    padding=12,
                    border=box_border(BORDER, 1),
                    content=ft.Column(spacing=4, controls=[ft.Text("Payment Receipts & Submissions", size=13, weight=ft.FontWeight.BOLD, color=NAVY), *rec_cards]),
                ),
            ],
        )

    # ==========================================
    # 4. GATE & GUESTS
    # ==========================================
    def build_gate_guests():
        tf_name = ft.TextField(hint_text="e.g. Siddharth Verma", label="Guest / Visitor Name", text_size=12, border_radius=9, bgcolor=WHITE, border_color=BORDER)
        tf_phone = ft.TextField(hint_text="10-digit WhatsApp Number", label="Mobile Number", keyboard_type=ft.KeyboardType.PHONE, text_size=12, border_radius=9, bgcolor=WHITE, border_color=BORDER)
        dd_cat = ft.Dropdown(
            value="Guest",
            label="Category",
            text_size=11,
            border_radius=9,
            bgcolor=WHITE,
            border_color=BORDER,
            options=[
                ft.dropdown.Option("Guest"),
                ft.dropdown.Option("Delivery"),
                ft.dropdown.Option("Cab / Auto"),
                ft.dropdown.Option("Service Staff"),
            ],
        )
        tf_veh = ft.TextField(hint_text="e.g. GJ05 AB 1234", label="Vehicle / Company", text_size=12, border_radius=9, bgcolor=WHITE, border_color=BORDER)
        tf_valid = ft.TextField(value=datetime.now().strftime("%d-%m-%Y"), label="Valid Until", text_size=12, border_radius=9, bgcolor=WHITE, border_color=BORDER)

        def generate_pass(e):
            vname = (tf_name.value or "").strip()
            if not vname:
                toast("Visitor nu naam nakho.", True)
                return
            pin = str(random.randint(1000, 9999))
            phone_val = (tf_phone.value or "").strip()
            veh_val = (tf_veh.value or "").strip()
            val_until = (tf_valid.value or "").strip() or "Today"
            state["visitors"].insert(
                0,
                {
                    "name": vname,
                    "category": (dd_cat.value or "GUEST").upper(),
                    "phone": phone_val,
                    "pin": pin,
                    "meta": f"{veh_val or 'Walk-in'} • Valid till {val_until}",
                    "status": "Pre-Approved",
                },
            )
            toast(f"Passcode {pin} generated for {vname}!")
            refresh()

        def send_pass_wa(v):
            phone = (v.get("phone") or "").strip()
            if not phone:
                toast("Visitor no mobile number nakho jethi tena WhatsApp ma jay.", True)
                return
            msg = (
                f"*PARISAR® Gate Pass*\n"
                f"Society: {state['society']}\n"
                f"Host Flat: *{state['flat_no']}* ({state['resident_name']})\n"
                f"Visitor: {v['name']} ({v['category']})\n"
                f"4-Digit PIN: *{v['pin']}*\n"
                f"{v['meta']}"
            )
            page.run_task(send_whatsapp_to_number, page, phone, msg, toast)

        create_card = ft.Container(
            bgcolor=WHITE,
            border_radius=12,
            padding=12,
            border=box_border(BORDER, 1),
            content=ft.Column(
                spacing=8,
                controls=[
                    ft.Row(
                        spacing=6,
                        controls=[
                            ft.Icon(name="vpn_key", size=15, color=EMERALD),
                            ft.Text("Pre-Approve Guest Passcode", size=13, weight=ft.FontWeight.BOLD, color=NAVY),
                        ],
                    ),
                    tf_name,
                    tf_phone,
                    dd_cat,
                    tf_veh,
                    tf_valid,
                    ft.ElevatedButton(
                        content=ft.Text("Generate 4-Digit Passcode", size=12, weight=ft.FontWeight.BOLD, color=WHITE),
                        bgcolor=EMERALD,
                        height=38,
                        style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=9)),
                        on_click=generate_pass,
                    ),
                ],
            ),
        )

        log_items = []
        for v in state["visitors"]:
            right_btns = [status_pill(v["status"])]
            if v.get("pin"):
                right_btns.insert(
                    0,
                    ft.OutlinedButton(
                        content=ft.Text("WhatsApp", size=10, weight=ft.FontWeight.BOLD, color=EMERALD),
                        height=28,
                        on_click=lambda e, item=v: send_pass_wa(item),
                    ),
                )
            log_items.append(
                ft.Container(
                    padding=ft.Padding(0, 7, 0, 7),
                    border=ft.Border(bottom=ft.BorderSide(1, BORDER)),
                    content=ft.Column(
                        spacing=4,
                        controls=[
                            ft.Row(
                                spacing=5,
                                controls=[
                                    ft.Text(v["name"], size=12, weight=ft.FontWeight.BOLD, color=NAVY),
                                    ft.Text(v["category"], size=9, weight=ft.FontWeight.BOLD, color=TEXT_MUTED),
                                    ft.Container(
                                        bgcolor=GRAY_BG,
                                        padding=ft.Padding(5, 1, 5, 1),
                                        border_radius=5,
                                        content=ft.Text(f"PIN {v['pin']}", size=9, weight=ft.FontWeight.BOLD, color=NAVY),
                                    ) if v.get("pin") else ft.Container(),
                                ],
                            ),
                            ft.Text(v["meta"], size=10, color=TEXT_MUTED),
                            ft.Row(alignment=ft.MainAxisAlignment.END, spacing=6, controls=right_btns),
                        ],
                    ),
                )
            )

        log_card = ft.Container(
            bgcolor=WHITE,
            border_radius=12,
            padding=12,
            border=box_border(BORDER, 1),
            content=ft.Column(
                spacing=4,
                controls=[
                    ft.Text(f"Flat {state['flat_no']} Visitor Log ({len(state['visitors'])})", size=13, weight=ft.FontWeight.BOLD, color=NAVY),
                    *log_items,
                ],
            ),
        )

        return ft.Column(spacing=10, controls=[ft.Text("Gate & Guests", size=16, weight=ft.FontWeight.BOLD, color=NAVY), create_card, log_card])

    # ==========================================
    # 5. SOCIETY EXPENSES
    # ==========================================
    def build_society_expenses():
        cats = ["All Categories (5)"] + [e["category"] for e in state["expenses"]]
        dd_filter = ft.Dropdown(
            value=state["expense_filter"],
            text_size=11,
            border_radius=9,
            bgcolor=WHITE,
            border_color=BORDER,
            options=[ft.dropdown.Option(c) for c in cats],
            on_change=lambda e: (state.update({"expense_filter": e.control.value or "All Categories (5)"}), refresh()),
        )

        filtered = (
            state["expenses"]
            if state["expense_filter"].startswith("All")
            else [e for e in state["expenses"] if e["category"] == state["expense_filter"]]
        )
        total_val = sum(e["amount"] for e in filtered)

        def download_expenses(e):
            lines = [f"SOCIETY EXPENSE LEDGER - {state['society']}", f"Filter: {state['expense_filter']}", ""]
            for x in filtered:
                lines.append(f"{x['date']} | {x['category']} | {x['title']} | {x['vendor']} | {x['ref']} | ₹{x['amount']}")
            lines.append(f"\nTotal: ₹{total_val}")
            save_to_downloads("Society_Expenses_FY26_27.txt", "\n".join(lines), toast)

        rows = []
        for x in filtered:
            rows.append(
                ft.Container(
                    padding=ft.Padding(0, 7, 0, 7),
                    border=ft.Border(bottom=ft.BorderSide(1, BORDER)),
                    content=ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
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
                            ft.Text(f"₹{x['amount']:,}", size=12, weight=ft.FontWeight.BOLD, color=NAVY),
                        ],
                    ),
                )
            )

        return ft.Column(
            spacing=10,
            controls=[
                ft.Row(
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    controls=[
                        ft.Text("Society Expenses", size=16, weight=ft.FontWeight.BOLD, color=NAVY),
                        ft.OutlinedButton(
                            content=ft.Row(spacing=4, controls=[ft.Icon(name="download", size=13, color=NAVY), ft.Text("Save", size=10, weight=ft.FontWeight.BOLD, color=NAVY)]),
                            height=32,
                            on_click=download_expenses,
                        ),
                    ],
                ),
                ft.Text("Audited society expenditure across operating heads (FY 2026–27).", size=11, color=TEXT_MUTED),
                dd_filter,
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
                                controls=[
                                    ft.Text(f"Showing {len(filtered)} vouchers", size=11, color=TEXT_MUTED),
                                    ft.Text(f"Total: ₹{total_val:,}", size=12, weight=ft.FontWeight.BOLD, color=NAVY),
                                ],
                            ),
                            *rows,
                        ],
                    ),
                ),
            ],
        )

    # ==========================================
    # 6. AGM POLLS
    # ==========================================
    def build_agm_polls():
        cards = []
        for p in state["polls"]:
            is_locked = p["voted_idx"] is not None
            opt_widgets = []

            for idx, opt in enumerate(p["options"]):
                checked = (p["voted_idx"] == idx) if is_locked else (p["selected_idx"] == idx)

                def pick_opt(e, poll_obj=p, opt_i=idx):
                    if poll_obj["voted_idx"] is not None:
                        toast(f"Flat {state['flat_no']} no vote lock thai gayo chhe.", True)
                        return
                    poll_obj["selected_idx"] = opt_i
                    refresh()

                opt_widgets.append(
                    ft.Container(
                        bgcolor=CANVAS,
                        border_radius=9,
                        padding=9,
                        border=box_border(NAVY if checked else BORDER, 1.5 if checked else 1),
                        on_click=pick_opt,
                        content=ft.Column(
                            spacing=5,
                            controls=[
                                ft.Row(
                                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                                    controls=[
                                        ft.Row(
                                            spacing=6,
                                            expand=True,
                                            controls=[
                                                ft.Icon(
                                                    name="radio_button_checked" if checked else "radio_button_unchecked",
                                                    size=15,
                                                    color=NAVY if checked else TEXT_MUTED,
                                                ),
                                                ft.Text(opt["label"], size=11, weight=ft.FontWeight.W_600, color=NAVY, expand=True),
                                            ],
                                        ),
                                        ft.Text(f"{opt['votes']} ({opt['pct']}%)", size=10, weight=ft.FontWeight.BOLD, color=NAVY),
                                    ],
                                ),
                                ft.ProgressBar(value=opt["pct"] / 100.0, color=NAVY, bgcolor=BORDER, height=4),
                            ],
                        ),
                    )
                )

            def submit_vote(e, poll_obj=p):
                if poll_obj["voted_idx"] is not None:
                    toast(f"Flat {state['flat_no']} already voted in this poll!", True)
                    return
                chosen_i = poll_obj["selected_idx"]
                poll_obj["voted_idx"] = chosen_i
                poll_obj["options"][chosen_i]["votes"] += 1
                total_v = sum(o["votes"] for o in poll_obj["options"])
                for o in poll_obj["options"]:
                    o["pct"] = round((o["votes"] / total_v) * 100) if total_v > 0 else 0
                toast(f"Vote recorded for Flat {state['flat_no']} (1-Vote-Per-Flat locked)!")
                refresh()

            cards.append(
                ft.Container(
                    bgcolor=WHITE,
                    border_radius=12,
                    padding=12,
                    border=box_border(BORDER, 1),
                    content=ft.Column(
                        spacing=8,
                        controls=[
                            ft.Row(
                                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                                controls=[
                                    ft.Text(p["title"], size=13, weight=ft.FontWeight.BOLD, color=NAVY, expand=True),
                                    status_pill("Vote Locked" if is_locked else "Open"),
                                ],
                            ),
                            ft.Text(p["desc"], size=11, color=TEXT_MUTED),
                            ft.Text(p["meta"], size=10, color=TEXT_MUTED),
                            *opt_widgets,
                            ft.ElevatedButton(
                                content=ft.Text(
                                    f"Voted for Flat {state['flat_no']}" if is_locked else f"Submit Vote for Flat {state['flat_no']}",
                                    size=11,
                                    weight=ft.FontWeight.BOLD,
                                    color=WHITE,
                                ),
                                bgcolor=EMERALD if is_locked else NAVY,
                                height=36,
                                style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=9)),
                                on_click=submit_vote,
                            ),
                        ],
                    ),
                )
            )

        return ft.Column(
            spacing=10,
            controls=[
                ft.Text("AGM & Society Governance Polls", size=16, weight=ft.FontWeight.BOLD, color=NAVY),
                ft.Text(f"Strict 1-vote-per-flat-per-poll enforcement for Flat {state['flat_no']}.", size=11, color=TEXT_MUTED),
                *cards,
            ],
        )

    # ==========================================
    # 7. BOOK FACILITY (BANQUET HALL, TERRACE PARTY, MULTIPURPOSE HALL)
    # ==========================================
    def build_book_facility():
        amenity_keys = list(state["amenities"].keys())
        dd_amen = ft.Dropdown(
            value=amenity_keys[0],
            label="Select Amenity",
            text_size=11,
            border_radius=9,
            bgcolor=WHITE,
            border_color=BORDER,
            options=[ft.dropdown.Option(k) for k in amenity_keys],
            on_change=lambda e: refresh(),
        )
        tf_dt = ft.TextField(value=datetime.now().strftime("%d-%m-%Y"), label="Event Date", text_size=12, border_radius=9, bgcolor=WHITE, border_color=BORDER)
        tf_guests = ft.TextField(value="40", label="Est. Guests", keyboard_type=ft.KeyboardType.NUMBER, text_size=12, border_radius=9, bgcolor=WHITE, border_color=BORDER)
        dd_slot = ft.Dropdown(
            value="Morning (09:00 AM – 01:00 PM)",
            label="Time Slot",
            text_size=11,
            border_radius=9,
            bgcolor=WHITE,
            border_color=BORDER,
            options=[
                ft.dropdown.Option("Morning (09:00 AM – 01:00 PM)"),
                ft.dropdown.Option("Afternoon (01:30 PM – 05:00 PM)"),
                ft.dropdown.Option("Evening (05:30 PM – 10:30 PM)"),
            ],
        )
        tf_purpose = ft.TextField(hint_text="e.g. Family Get-Together or Birthday Dinner", label="Event / Purpose", text_size=12, border_radius=9, bgcolor=WHITE, border_color=BORDER)

        selected_amen_key = dd_amen.value or amenity_keys[0]
        fee_amount = state["amenities"].get(selected_amen_key, 3500)
        clean_amen_name = selected_amen_key.split(" (₹")[0]

        def submit_booking(e):
            purp = (tf_purpose.value or "").strip()
            if not purp:
                toast("Event / Purpose lakho.", True)
                return
            g_cnt = (tf_guests.value or "30").strip()
            dt_str = (tf_dt.value or "").strip() or datetime.now().strftime("%d %b %Y")
            slot_str = dd_slot.value or "Morning"
            state["bookings"].insert(
                0,
                {
                    "amenity": clean_amen_name,
                    "slot": f"{dt_str} • {slot_str} • {g_cnt} guests • ₹{fee_amount:,}",
                    "purpose": purp,
                    "note": "",
                    "status": "Pending",
                },
            )
            toast(f"{clean_amen_name} booking request submitted!")
            refresh()

        book_card = ft.Container(
            bgcolor=WHITE,
            border_radius=12,
            padding=12,
            border=box_border(BORDER, 1),
            content=ft.Column(
                spacing=8,
                controls=[
                    ft.Row(
                        spacing=6,
                        controls=[
                            ft.Icon(name="event_available", size=15, color=NAVY),
                            ft.Text("Book Society Facility", size=13, weight=ft.FontWeight.BOLD, color=NAVY),
                        ],
                    ),
                    ft.Text(f"Flat {state['flat_no']}", size=10, color=TEXT_MUTED),
                    dd_amen,
                    tf_dt,
                    tf_guests,
                    dd_slot,
                    tf_purpose,
                    ft.Container(
                        bgcolor=CANVAS,
                        border_radius=9,
                        padding=ft.Padding(10, 8, 10, 8),
                        border=box_border(BORDER, 1),
                        content=ft.Row(
                            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                            controls=[
                                ft.Text("Amenity Booking Fee", size=11, color=TEXT_MUTED),
                                ft.Text(f"₹{fee_amount:,}", size=13, weight=ft.FontWeight.BOLD, color=NAVY),
                            ],
                        ),
                    ),
                    ft.ElevatedButton(
                        content=ft.Text("Submit Booking Request", size=12, weight=ft.FontWeight.BOLD, color=WHITE),
                        bgcolor=NAVY,
                        height=38,
                        style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=9)),
                        on_click=submit_booking,
                    ),
                ],
            ),
        )

        my_book_rows = []
        for b in state["bookings"]:
            extra = [ft.Text(b["purpose"], size=11, color=TEXT_MUTED)]
            if b.get("note"):
                extra.append(ft.Text(b["note"], size=10, weight=ft.FontWeight.W_600, color=EMERALD))
            my_book_rows.append(
                ft.Container(
                    padding=ft.Padding(0, 7, 0, 7),
                    border=ft.Border(bottom=ft.BorderSide(1, BORDER)),
                    content=ft.Column(
                        spacing=2,
                        controls=[
                            ft.Row(
                                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                                controls=[
                                    ft.Text(b["amenity"], size=12, weight=ft.FontWeight.BOLD, color=NAVY),
                                    status_pill(b["status"]),
                                ],
                            ),
                            ft.Text(b["slot"], size=10, color=TEXT_MUTED),
                            *extra,
                        ],
                    ),
                )
            )

        my_book_card = ft.Container(
            bgcolor=WHITE,
            border_radius=12,
            padding=12,
            border=box_border(BORDER, 1),
            content=ft.Column(spacing=4, controls=[ft.Text(f"My Flat Bookings ({len(state['bookings'])})", size=13, weight=ft.FontWeight.BOLD, color=NAVY), *my_book_rows]),
        )

        return ft.Column(spacing=10, controls=[ft.Text("Book Facility", size=16, weight=ft.FontWeight.BOLD, color=NAVY), book_card, my_book_card])

    # ==========================================
    # 8. CHANGE PASSWORD
    # ==========================================
    def build_change_password():
        tf_cur = ft.TextField(label="Current Password", password=True, can_reveal_password=True, text_size=12, border_radius=9, bgcolor=WHITE, border_color=BORDER)
        tf_new = ft.TextField(label="New Password", password=True, can_reveal_password=True, text_size=12, border_radius=9, bgcolor=WHITE, border_color=BORDER)
        tf_cfm = ft.TextField(label="Confirm New Password", password=True, can_reveal_password=True, text_size=12, border_radius=9, bgcolor=WHITE, border_color=BORDER)

        def update_pwd(e):
            n_pwd = (tf_new.value or "").strip()
            c_pwd = (tf_cfm.value or "").strip()
            if len(n_pwd) < 4:
                toast("New password kam se kam 4 characters no rakho.", True)
                return
            if n_pwd != c_pwd:
                toast("New password ane Confirm password match nathi thata.", True)
                return
            state["password"] = n_pwd
            toast("Password successfully updated!")
            go_section("Dashboard")

        return ft.Column(
            spacing=10,
            controls=[
                ft.Text("Change Password", size=16, weight=ft.FontWeight.BOLD, color=NAVY),
                ft.Container(
                    bgcolor=WHITE,
                    border_radius=12,
                    padding=12,
                    border=box_border(BORDER, 1),
                    content=ft.Column(
                        spacing=8,
                        controls=[
                            tf_cur,
                            tf_new,
                            tf_cfm,
                            ft.ElevatedButton(
                                content=ft.Text("Update Password", size=12, weight=ft.FontWeight.BOLD, color=WHITE),
                                bgcolor=NAVY,
                                height=38,
                                style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=9)),
                                on_click=update_pwd,
                            ),
                        ],
                    ),
                ),
            ],
        )

    # ==========================================
    # SIDEBAR DRAWER + TOP BAR + ANIMATED SHELL
    # ==========================================
    menu_items = [
        ("Dashboard", "grid_view_rounded"),
        ("Pay Maintenance", "credit_card"),
        ("My Ledger", "menu_book"),
        ("Gate & Guests", "verified_user"),
        ("Society Expenses", "currency_rupee"),
        ("AGM Polls", "how_to_vote"),
        ("Book Facility", "calendar_month"),
        ("Change Password", "lock_reset"),
    ]

    def build_drawer():
        nav_btns = []
        for label, icon_name in menu_items:
            active = state["section"] == label
            nav_btns.append(
                ft.Container(
                    bgcolor=WHITE if active else "transparent",
                    border_radius=8,
                    padding=ft.Padding(10, 8, 10, 8),
                    on_click=lambda e, sec=label: go_section(sec),
                    content=ft.Row(
                        spacing=9,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        controls=[
                            ft.Icon(name=icon_name, size=16, color=NAVY if active else "#CBD5E1"),
                            ft.Text(
                                label,
                                size=12,
                                weight=ft.FontWeight.BOLD if active else ft.FontWeight.W_500,
                                color=NAVY if active else "#E2E8F0",
                            ),
                        ],
                    ),
                )
            )

        return ft.Container(
            width=238,
            bgcolor=NAVY_DARK,
            padding=ft.Padding(12, 38, 12, 14),
            content=ft.Column(
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                controls=[
                    ft.Column(
                        spacing=4,
                        scroll=ft.ScrollMode.AUTO,
                        expand=True,
                        controls=[
                            ft.Row(
                                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                                controls=[
                                    ft.Text("PARISAR®", size=15, weight=ft.FontWeight.W_900, color=WHITE),
                                    ft.IconButton(
                                        icon="close",
                                        icon_size=16,
                                        icon_color="#94A3B8",
                                        on_click=lambda e: (state.update({"drawer_open": False}), refresh()),
                                    ),
                                ],
                            ),
                            ft.Text(state["society"], size=11, weight=ft.FontWeight.BOLD, color=WHITE),
                            ft.Text("Resident Portal • @florencia", size=10, color="#94A3B8"),
                            ft.Divider(height=8, color="#1E293B"),
                            *nav_btns,
                        ],
                    ),
                    ft.Column(
                        spacing=6,
                        controls=[
                            ft.Divider(height=6, color="#1E293B"),
                            ft.Text(state["resident_name"], size=11, weight=ft.FontWeight.BOLD, color=WHITE),
                            ft.Text(f"Flat {state['flat_no']} • Owner", size=10, color="#94A3B8"),
                            ft.OutlinedButton(
                                content=ft.Row(
                                    alignment=ft.MainAxisAlignment.CENTER,
                                    spacing=5,
                                    controls=[
                                        ft.Icon(name="logout", size=13, color=WHITE),
                                        ft.Text("Sign Out", size=11, weight=ft.FontWeight.BOLD, color=WHITE),
                                    ],
                                ),
                                height=34,
                                style=ft.ButtonStyle(side=ft.BorderSide(1, "#334155"), shape=ft.RoundedRectangleBorder(radius=8)),
                                on_click=lambda e: on_logout(),
                            ),
                        ],
                    ),
                ],
            ),
        )

    def refresh():
        page.clean()
        dues = total_dues()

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
                            ft.Column(
                                spacing=0,
                                controls=[
                                    ft.Text("PARISAR®", size=14, weight=ft.FontWeight.W_900, color=NAVY),
                                    ft.Text(state["section"], size=10, weight=ft.FontWeight.BOLD, color=TEXT_MUTED),
                                ],
                            ),
                        ],
                    ),
                    ft.ElevatedButton(
                        content=ft.Text(f"Pay ₹{dues:,}", size=10, weight=ft.FontWeight.BOLD, color=WHITE),
                        bgcolor=EMERALD,
                        height=30,
                        style=ft.ButtonStyle(
                            padding=ft.Padding(9, 0, 9, 0),
                            shape=ft.RoundedRectangleBorder(radius=8),
                        ),
                        on_click=lambda e: go_section("Pay Maintenance"),
                    ),
                ],
            ),
        )

        section_map = {
            "Dashboard": build_dashboard,
            "Pay Maintenance": build_pay_maintenance,
            "My Ledger": build_my_ledger,
            "Gate & Guests": build_gate_guests,
            "Society Expenses": build_society_expenses,
            "AGM Polls": build_agm_polls,
            "Book Facility": build_book_facility,
            "Change Password": build_change_password,
        }

        body_anim = ft.Container(
            expand=True,
            padding=12,
            opacity=0,
            offset=ft.Offset(0, 0.02),
            animate_opacity=ft.Animation(220, ft.AnimationCurve.EASE_OUT),
            animate_offset=ft.Animation(220, ft.AnimationCurve.EASE_OUT),
            content=ft.Column(scroll=ft.ScrollMode.AUTO, controls=[section_map[state["section"]]()]),
        )

        main_col = ft.Column(expand=True, spacing=0, controls=[top_bar, body_anim])

        if state["drawer_open"]:
            backdrop = ft.Container(
                expand=True,
                bgcolor="#66000000",
                on_click=lambda e: (state.update({"drawer_open": False}), refresh()),
            )
            root_widget = ft.Stack(expand=True, controls=[main_col, backdrop, build_drawer()])
        else:
            root_widget = main_col

        page.add(root_widget)
        page.update()

        async def _animate():
            await asyncio.sleep(0.02)
            body_anim.opacity = 1
            body_anim.offset = ft.Offset(0, 0)
            page.update()

        page.run_task(_animate)

    refresh()
