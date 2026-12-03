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
    """Return a uniform border on all sides."""
    side = ft.BorderSide(width, color)
    return ft.Border(top=side, bottom=side, left=side, right=side)


def status_pill(status: str):
    """Return a compact status badge matching the terminal design."""
    if status in ["Inside Campus", "Pre-Approved", "Active"]:
        bg, fg = MINT_BG, MINT_TEXT
    elif status in ["Pending Approval", "Pending"]:
        bg, fg = AMBER_BG, AMBER_TEXT
    elif status in ["Checked Out"]:
        bg, fg = GRAY_BG, TEXT_MUTED
    else:
        bg, fg = BLUE_BG, BLUE_TEXT

    return ft.Container(
        bgcolor=bg,
        padding=ft.Padding(8, 2, 8, 2),
        border_radius=12,
        alignment=ft.Alignment(0, 0),
        content=ft.Text(status, size=10, weight=ft.FontWeight.BOLD, color=fg),
    )


def get_downloads_dir() -> str:
    """Resolve the device or desktop Downloads directory."""
    android_dl = "/storage/emulated/0/Download"
    if os.path.isdir(android_dl):
        return android_dl
    pc_dl = os.path.join(os.path.expanduser("~"), "Downloads")
    os.makedirs(pc_dl, exist_ok=True)
    return pc_dl


def save_to_downloads(filename: str, content: str, on_toast):
    """Save a report directly to the system Downloads folder."""
    safe_name = os.path.basename(filename or "Gate_Visitor_Register.csv")
    target = os.path.join(get_downloads_dir(), safe_name)
    try:
        with open(target, "w", encoding="utf-8") as f:
            f.write(content)
        on_toast(f"Downloaded to Downloads: {safe_name}")
    except Exception as exc:
        on_toast(f"Download failed: {exc}", True)


async def send_whatsapp_direct(page: ft.Page, phone: str, message: str, on_toast):
    """Open WhatsApp chat directly for a target recipient phone number."""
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
            on_toast("Unable to launch WhatsApp.", True)
        else:
            on_toast("Opening WhatsApp directly...")
    except Exception:
        on_toast("Error while launching WhatsApp.", True)


def render_guard_app(page: ft.Page, guard_name: str, society: str, on_logout):
    """Render the Security Guard Terminal with exact Gate Terminal, Active Queue, and Visitor Register layout."""
    page.clean()
    page.bgcolor = CANVAS
    page.scroll = None

    state = {
        "section": "Gate Terminal",
        "nav_stack": ["Gate Terminal"],
        "drawer_open": False,
        "guard_name": guard_name or "Mahesh Bhosale",
        "gate_post": "Main Entrance Gate 1 • MORNING Shift",
        "society": society or "Florencia Residency CHS Ltd.",
        "pin_input": "4 8 2 9",
        "category": "Service Staff",
        "pre_approved": [
            {
                "visitor": "Rohan Mehta",
                "flat": "A-502",
                "pin": "4829",
                "vehicle": "MH12 TR 4821",
                "category": "GUEST",
                "phone": "9823011220",
                "valid_label": "Valid 25 Nov 2026",
            }
        ],
        "register": [
            {
                "flat": "A-502",
                "visitor": "Rohan Mehta",
                "sub": "MH12 TR 4821",
                "category": "GUEST",
                "in_time": "—",
                "out_time": "—",
                "queue_time": "",
                "status": "Pre-Approved",
                "phone": "9823011220",
            },
            {
                "flat": "A-502",
                "visitor": "Santosh Kumar",
                "sub": "Amazon Logistics",
                "category": "DELIVERY",
                "in_time": "01 Dec 2026, 04:42 PM",
                "out_time": "01 Dec 2026, 04:42 PM",
                "queue_time": "",
                "status": "Checked Out",
                "phone": "",
            },
            {
                "flat": "B-204",
                "visitor": "Imran Shaikh",
                "sub": "Urban Company AC Technician",
                "category": "SERVICE",
                "in_time": "20 Nov 2026, 02:05 PM",
                "out_time": "—",
                "queue_time": "02:05 PM",
                "status": "Inside Campus",
                "phone": "",
            },
            {
                "flat": "C-301",
                "visitor": "Pravin Pawar",
                "sub": "Uber • MH14 GH 9021",
                "category": "CAB",
                "in_time": "20 Nov 2026, 09:10 AM",
                "out_time": "20 Nov 2026, 09:24 AM",
                "queue_time": "",
                "status": "Checked Out",
                "phone": "",
            },
        ],
    }

    def toast(msg: str, is_error: bool = False):
        """Show a floating toast banner."""
        sb = ft.SnackBar(
            content=ft.Text(msg, size=11, color=WHITE, weight=ft.FontWeight.BOLD),
            bgcolor=RED_TEXT if is_error else EMERALD_DARK,
            behavior=ft.SnackBarBehavior.FLOATING,
            margin=10,
        )
        page.overlay.append(sb)
        sb.open = True
        page.update()

    def inside_count() -> int:
        """Return count of visitors currently inside campus."""
        return sum(1 for r in state["register"] if r["status"] == "Inside Campus")

    def pending_count() -> int:
        """Return count of visitors awaiting approval."""
        return sum(1 for r in state["register"] if r["status"] == "Pending Approval")

    def go_section(sec: str):
        """Switch active guard section safely."""
        state["section"] = sec
        state["drawer_open"] = False
        if not state["nav_stack"] or state["nav_stack"][-1] != sec:
            state["nav_stack"].append(sec)
        refresh()

    def handle_back():
        """Navigate back within guard screens without accidental app exit."""
        if state["drawer_open"]:
            state["drawer_open"] = False
            refresh()
            return
        if len(state["nav_stack"]) > 1:
            state["nav_stack"].pop()
            state["section"] = state["nav_stack"][-1]
            refresh()
            return
        if state["section"] != "Gate Terminal":
            state["section"] = "Gate Terminal"
            state["nav_stack"] = ["Gate Terminal"]
            refresh()
        else:
            toast("Already on Gate Terminal.")

    page.on_view_pop = lambda e: handle_back()
    page.on_keyboard_event = lambda e: handle_back() if e.key in ["Escape", "BrowserBack", "GoBack"] else None

    def checkout_visitor(entry: dict):
        """Mark an inside visitor as Checked Out."""
        now_str = datetime.now().strftime("%d %b %Y, %I:%M %p")
        entry["status"] = "Checked Out"
        entry["out_time"] = now_str
        toast(f"Checked out {entry['visitor']} (Flat {entry['flat']}).")
        refresh()

    # ==========================================
    # 1. GATE TERMINAL
    # ==========================================
    def build_gate_terminal():
        """Build Gate Terminal view matching the reference screenshot."""
        tf_pin = ft.TextField(
            value=state["pin_input"],
            text_align=ft.TextAlign.CENTER,
            text_size=18,
            border_radius=10,
            bgcolor=CANVAS,
            border_color=BORDER,
            on_change=lambda e: state.update({"pin_input": e.control.value or ""}),
        )

        def verify_pin(e):
            clean_pin = "".join([c for c in (tf_pin.value or "") if c.isdigit()])
            match = next((p for p in state["pre_approved"] if p["pin"] == clean_pin), None)
            if not match:
                toast(f"Invalid or unknown PIN '{clean_pin}'.", True)
                return

            now_full = datetime.now().strftime("%d %b %Y, %I:%M %p")
            now_short = datetime.now().strftime("%I:%M %p")
            existing = next((r for r in state["register"] if r["visitor"] == match["visitor"] and r["flat"] == match["flat"]), None)
            if existing:
                existing["status"] = "Inside Campus"
                existing["in_time"] = now_full
                existing["queue_time"] = now_short
            else:
                state["register"].insert(
                    0,
                    {
                        "flat": match["flat"],
                        "visitor": match["visitor"],
                        "sub": match["vehicle"],
                        "category": match["category"],
                        "in_time": now_full,
                        "out_time": "—",
                        "queue_time": now_short,
                        "status": "Inside Campus",
                        "phone": match.get("phone", ""),
                    },
                )
            toast(f"PIN {clean_pin} verified! {match['visitor']} allowed inside Flat {match['flat']}.")
            refresh()

        pre_rows = []
        for p in state["pre_approved"]:
            pre_rows.append(
                ft.Container(
                    bgcolor=CANVAS,
                    border_radius=9,
                    padding=ft.Padding(10, 7, 10, 7),
                    border=box_border(BORDER, 1),
                    on_click=lambda e, code=p["pin"]: (state.update({"pin_input": f"{code[0]} {code[1]} {code[2]} {code[3]}"}), refresh()),
                    content=ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        controls=[
                            ft.Text(f"{p['visitor']} → Flat {p['flat']}", size=11, weight=ft.FontWeight.BOLD, color=NAVY),
                            ft.Text(f"PIN {p['pin']}", size=10, weight=ft.FontWeight.W_900, color=EMERALD),
                        ],
                    ),
                )
            )

        verifier_card = ft.Container(
            bgcolor=WHITE,
            border_radius=12,
            padding=12,
            border=box_border(BORDER, 1),
            content=ft.Column(
                spacing=8,
                controls=[
                    ft.Row(
                        spacing=8,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        controls=[
                            ft.Container(
                                width=30,
                                height=30,
                                border_radius=8,
                                bgcolor=MINT_BG,
                                alignment=ft.Alignment(0, 0),
                                content=ft.Icon(name="vpn_key", size=16, color=EMERALD),
                            ),
                            ft.Column(
                                spacing=1,
                                expand=True,
                                controls=[
                                    ft.Text("4-Digit Passcode Verifier", size=13, weight=ft.FontWeight.BOLD, color=NAVY),
                                    ft.Text("Verify resident pre-approved codes & mark visitor Inside", size=10, color=TEXT_MUTED),
                                ],
                            ),
                        ],
                    ),
                    ft.Text("Enter 4-Digit Guest Passcode", size=11, weight=ft.FontWeight.W_600, color=NAVY),
                    tf_pin,
                    ft.ElevatedButton(
                        content=ft.Text("Verify Passcode & Allow In", size=12, weight=ft.FontWeight.BOLD, color=WHITE),
                        bgcolor=EMERALD,
                        height=38,
                        style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=9)),
                        on_click=verify_pin,
                    ),
                    ft.Text(f"Expected Pre-Approved Guests ({len(state['pre_approved'])}):", size=10, weight=ft.FontWeight.W_600, color=TEXT_MUTED),
                    *pre_rows,
                ],
            ),
        )

        inside_items = [r for r in state["register"] if r["status"] == "Inside Campus"]
        queue_rows = []
        for item in inside_items:
            queue_rows.append(
                ft.Container(
                    bgcolor=CANVAS,
                    border_radius=9,
                    padding=ft.Padding(10, 8, 10, 8),
                    border=box_border(BORDER, 1),
                    content=ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        controls=[
                            ft.Column(
                                spacing=2,
                                controls=[
                                    ft.Text(item["visitor"], size=12, weight=ft.FontWeight.BOLD, color=NAVY),
                                    ft.Text(f"Flat {item['flat']} • In {item.get('queue_time') or 'Just now'}", size=10, weight=ft.FontWeight.W_600, color=TEXT_MUTED),
                                ],
                            ),
                            ft.ElevatedButton(
                                content=ft.Row(spacing=4, controls=[ft.Icon(name="logout", size=12, color=WHITE), ft.Text("Check Out", size=10, weight=ft.FontWeight.BOLD, color=WHITE)]),
                                bgcolor=NAVY,
                                height=30,
                                style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=8)),
                                on_click=lambda e, rec=item: checkout_visitor(rec),
                            ),
                        ],
                    ),
                )
            )

        queue_card = ft.Container(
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
                            ft.Text(f"Active Gate Queue ({len(inside_items)})", size=12, weight=ft.FontWeight.BOLD, color=NAVY),
                            ft.TextButton(
                                content=ft.Text("Full Queue", size=10, weight=ft.FontWeight.BOLD, color=TEXT_MUTED),
                                on_click=lambda e: go_section("Active Queue"),
                            ),
                        ],
                    ),
                    *(queue_rows if queue_rows else [ft.Text("No visitors currently inside campus.", size=11, color=TEXT_MUTED)]),
                ],
            ),
        )

        cat_defs = [
            ("Guest", "group"),
            ("Delivery", "inventory_2"),
            ("Cab / Auto", "local_taxi"),
            ("Service Staff", "build"),
        ]
        cat_tiles = []
        for c_label, c_icon in cat_defs:
            selected = state["category"] == c_label
            cat_tiles.append(
                ft.Container(
                    expand=True,
                    height=54,
                    border_radius=9,
                    bgcolor=NAVY if selected else WHITE,
                    border=box_border(NAVY if selected else BORDER, 1.5 if selected else 1),
                    alignment=ft.Alignment(0, 0),
                    on_click=lambda e, lbl=c_label: (state.update({"category": lbl}), refresh()),
                    content=ft.Column(
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        alignment=ft.MainAxisAlignment.CENTER,
                        spacing=2,
                        controls=[
                            ft.Icon(name=c_icon, size=15, color=WHITE if selected else NAVY),
                            ft.Text(c_label, size=9, weight=ft.FontWeight.BOLD, color=WHITE if selected else NAVY),
                        ],
                    ),
                )
            )

        tf_flat = ft.TextField(hint_text="E.G. A-502", label="2. Flat Number", text_size=12, border_radius=9, bgcolor=WHITE, border_color=BORDER)
        tf_vname = ft.TextField(hint_text="e.g. Ramesh Pawar", label="3. Visitor Full Name", text_size=12, border_radius=9, bgcolor=WHITE, border_color=BORDER)
        tf_mob = ft.TextField(hint_text="10-digit mobile", label="Mobile Number", keyboard_type=ft.KeyboardType.PHONE, text_size=12, border_radius=9, bgcolor=WHITE, border_color=BORDER)
        tf_veh = ft.TextField(hint_text="Swiggy / MH12 AB 9021", label="Company / Vehicle No.", text_size=12, border_radius=9, bgcolor=WHITE, border_color=BORDER)

        def log_entry(target_status: str):
            fl = (tf_flat.value or "").strip().upper()
            vn = (tf_vname.value or "").strip()
            ph = (tf_mob.value or "").strip()
            vh = (tf_veh.value or "").strip()
            if not fl or not vn:
                toast("Enter Flat Number and Visitor Full Name.", True)
                return

            cat_short = {
                "Guest": "GUEST",
                "Delivery": "DELIVERY",
                "Cab / Auto": "CAB",
                "Service Staff": "SERVICE",
            }.get(state["category"], "GUEST")

            now_full = datetime.now().strftime("%d %b %Y, %I:%M %p")
            now_short = datetime.now().strftime("%I:%M %p")

            new_rec = {
                "flat": fl,
                "visitor": vn,
                "sub": vh or state["category"],
                "category": cat_short,
                "in_time": now_full if target_status == "Inside Campus" else "—",
                "out_time": "—",
                "queue_time": now_short,
                "status": target_status,
                "phone": ph,
            }
            state["register"].insert(0, new_rec)

            if ph:
                msg = (
                    f"*PARISAR® Gate Alert*\n"
                    f"Society: {state['society']}\n"
                    f"Flat: *{fl}*\n"
                    f"Visitor: *{vn}* ({cat_short})\n"
                    f"Status: *{target_status}*"
                )
                page.run_task(send_whatsapp_direct, page, ph, msg, toast)

            toast(f"{vn} (Flat {fl}) marked {target_status}.")
            refresh()

        entry_card = ft.Container(
            bgcolor=WHITE,
            border_radius=12,
            padding=12,
            border=box_border(BORDER, 1),
            content=ft.Column(
                spacing=8,
                controls=[
                    ft.Row(
                        spacing=8,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        controls=[
                            ft.Container(
                                width=30,
                                height=30,
                                border_radius=8,
                                bgcolor=GRAY_BG,
                                alignment=ft.Alignment(0, 0),
                                content=ft.Icon(name="person_add", size=16, color=NAVY),
                            ),
                            ft.Column(
                                spacing=1,
                                expand=True,
                                controls=[
                                    ft.Text("Log New Gate Entry", size=13, weight=ft.FontWeight.BOLD, color=NAVY),
                                    ft.Text("Select visitor category, enter flat & details, then choose Approval or Direct Entry", size=10, color=TEXT_MUTED),
                                ],
                            ),
                        ],
                    ),
                    ft.Text("1. Visitor Category", size=11, weight=ft.FontWeight.BOLD, color=NAVY),
                    ft.Row(spacing=6, controls=cat_tiles[:2]),
                    ft.Row(spacing=6, controls=cat_tiles[2:]),
                    tf_flat,
                    tf_vname,
                    tf_mob,
                    tf_veh,
                    ft.OutlinedButton(
                        content=ft.Text("Ask Resident Approval (Pending)", size=11, weight=ft.FontWeight.BOLD, color=AMBER_TEXT),
                        height=36,
                        style=ft.ButtonStyle(
                            bgcolor=AMBER_BG,
                            side=ft.BorderSide(1, "#F59E0B"),
                            shape=ft.RoundedRectangleBorder(radius=9),
                        ),
                        on_click=lambda e: log_entry("Pending Approval"),
                    ),
                    ft.ElevatedButton(
                        content=ft.Text("Direct Entry (Mark Inside)", size=11, weight=ft.FontWeight.BOLD, color=WHITE),
                        bgcolor=NAVY,
                        height=38,
                        style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=9)),
                        on_click=lambda e: log_entry("Inside Campus"),
                    ),
                ],
            ),
        )

        return ft.Column(spacing=10, controls=[verifier_card, queue_card, entry_card])

    # ==========================================
    # 2. ACTIVE QUEUE
    # ==========================================
    def build_active_queue():
        """Build Active Queue view showing Pending Approval and Currently Inside Campus."""
        pending_list = [r for r in state["register"] if r["status"] == "Pending Approval"]
        inside_list = [r for r in state["register"] if r["status"] == "Inside Campus"]

        def approve_to_inside(rec: dict):
            rec["status"] = "Inside Campus"
            rec["in_time"] = datetime.now().strftime("%d %b %Y, %I:%M %p")
            rec["queue_time"] = datetime.now().strftime("%I:%M %p")
            toast(f"{rec['visitor']} approved and marked Inside Campus.")
            refresh()

        pending_rows = []
        for p_item in pending_list:
            pending_rows.append(
                ft.Container(
                    bgcolor=CANVAS,
                    border_radius=9,
                    padding=10,
                    border=box_border(BORDER, 1),
                    content=ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        controls=[
                            ft.Column(
                                spacing=2,
                                expand=True,
                                controls=[
                                    ft.Text(f"{p_item['visitor']} • Flat {p_item['flat']}", size=12, weight=ft.FontWeight.BOLD, color=NAVY),
                                    ft.Text(f"{p_item['category']} • {p_item['sub']}", size=10, color=TEXT_MUTED),
                                ],
                            ),
                            ft.ElevatedButton(
                                content=ft.Text("Allow In", size=10, weight=ft.FontWeight.BOLD, color=WHITE),
                                bgcolor=EMERALD,
                                height=30,
                                on_click=lambda e, item=p_item: approve_to_inside(item),
                            ),
                        ],
                    ),
                )
            )

        inside_rows = []
        for i_item in inside_list:
            inside_rows.append(
                ft.Container(
                    bgcolor=MINT_BG,
                    border_radius=9,
                    padding=10,
                    border=box_border("#86EFAC", 1),
                    content=ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        controls=[
                            ft.Column(
                                spacing=2,
                                expand=True,
                                controls=[
                                    ft.Text(f"{i_item['visitor']} • Flat {i_item['flat']}", size=12, weight=ft.FontWeight.BOLD, color=NAVY),
                                    ft.Text(f"Entered {i_item.get('queue_time') or '02:05 PM'} • {i_item['sub']}", size=10, weight=ft.FontWeight.W_600, color=MINT_TEXT),
                                ],
                            ),
                            ft.ElevatedButton(
                                content=ft.Text("Check Out", size=10, weight=ft.FontWeight.BOLD, color=WHITE),
                                bgcolor=NAVY,
                                height=30,
                                on_click=lambda e, item=i_item: checkout_visitor(item),
                            ),
                        ],
                    ),
                )
            )

        pending_card = ft.Container(
            bgcolor=WHITE,
            border_radius=12,
            padding=14,
            border=box_border(BORDER, 1),
            content=ft.Column(
                spacing=8,
                controls=[
                    ft.Text(f"Pending Approval ({len(pending_list)})", size=13, weight=ft.FontWeight.BOLD, color=NAVY),
                    *(pending_rows if pending_rows else [ft.Container(padding=ft.Padding(0, 18, 0, 18), alignment=ft.Alignment(0, 0), content=ft.Text("No visitors awaiting approval.", size=11, color=TEXT_MUTED))]),
                ],
            ),
        )

        inside_card = ft.Container(
            bgcolor=WHITE,
            border_radius=12,
            padding=14,
            border=box_border(BORDER, 1),
            content=ft.Column(
                spacing=8,
                controls=[
                    ft.Text(f"Currently Inside Campus ({len(inside_list)})", size=13, weight=ft.FontWeight.BOLD, color=NAVY),
                    *(inside_rows if inside_rows else [ft.Container(padding=ft.Padding(0, 18, 0, 18), alignment=ft.Alignment(0, 0), content=ft.Text("No visitors inside campus.", size=11, color=TEXT_MUTED))]),
                ],
            ),
        )

        return ft.Column(spacing=10, controls=[pending_card, inside_card])

    # ==========================================
    # 3. VISITOR REGISTER
    # ==========================================
    def build_visitor_register():
        """Build Gate Visitor Register table/list with direct Downloads export."""
        def export_register_csv(e):
            lines = ["Flat,Visitor,Details,Category,In Time,Out Time,Status"]
            for r in state["register"]:
                lines.append(f"{r['flat']},{r['visitor']},{r['sub']},{r['category']},{r['in_time']},{r['out_time']},{r['status']}")
            save_to_downloads("Gate_Visitor_Register.csv", "\n".join(lines), toast)

        reg_rows = []
        for r in state["register"]:
            reg_rows.append(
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
                                            ft.Text(r["flat"], size=11, weight=ft.FontWeight.W_900, color=NAVY),
                                            ft.Column(
                                                spacing=1,
                                                controls=[
                                                    ft.Text(r["visitor"], size=12, weight=ft.FontWeight.BOLD, color=NAVY),
                                                    ft.Text(r["sub"], size=10, color=TEXT_MUTED),
                                                ],
                                            ),
                                        ],
                                    ),
                                    status_pill(r["status"]),
                                ],
                            ),
                            ft.Row(
                                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                                controls=[
                                    ft.Text(r["category"], size=9, weight=ft.FontWeight.BOLD, color=TEXT_MUTED),
                                    ft.Text(f"In: {r['in_time']}", size=10, color=TEXT_MUTED),
                                    ft.Text(f"Out: {r['out_time']}", size=10, weight=ft.FontWeight.BOLD, color=NAVY),
                                ],
                            ),
                        ],
                    ),
                )
            )

        return ft.Column(
            spacing=10,
            controls=[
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
                                    ft.Text(f"Gate Visitor Register ({len(state['register'])})", size=13, weight=ft.FontWeight.BOLD, color=NAVY),
                                    ft.OutlinedButton(
                                        content=ft.Row(spacing=4, controls=[ft.Icon(name="download", size=12, color=NAVY), ft.Text("CSV", size=10, weight=ft.FontWeight.BOLD, color=NAVY)]),
                                        height=28,
                                        on_click=export_register_csv,
                                    ),
                                ],
                            ),
                            *reg_rows,
                        ],
                    ),
                )
            ],
        )

    # ==========================================
    # DRAWER, TOP BAR & ANIMATED RENDER LOOP
    # ==========================================
    def build_drawer():
        """Build Guard sidebar drawer with Gate Terminal, Active Queue, Visitor Register, and Sign Out."""
        q_cnt = pending_count() + inside_count()
        nav_defs = [
            ("Gate Terminal", "vpn_key", None),
            ("Active Queue", "verified_user", str(q_cnt) if q_cnt > 0 else None),
            ("Visitor Register", "assignment", None),
        ]

        nav_widgets = []
        for label, ic, badge_val in nav_defs:
            active = state["section"] == label
            trailing = []
            if badge_val:
                trailing.append(
                    ft.Container(
                        bgcolor=AMBER_BG,
                        padding=ft.Padding(6, 1, 6, 1),
                        border_radius=10,
                        content=ft.Text(badge_val, size=9, weight=ft.FontWeight.BOLD, color=AMBER_TEXT),
                    )
                )
            nav_widgets.append(
                ft.Container(
                    bgcolor=WHITE if active else "transparent",
                    border_radius=8,
                    padding=ft.Padding(10, 8, 10, 8),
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
            width=240,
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
                                    ft.Text("PARISAR®", size=14, weight=ft.FontWeight.W_900, color=WHITE),
                                    ft.IconButton(icon="close", icon_size=15, icon_color="#94A3B8", on_click=lambda e: (state.update({"drawer_open": False}), refresh())),
                                ],
                            ),
                            ft.Text(state["society"], size=11, weight=ft.FontWeight.BOLD, color=WHITE),
                            ft.Text("Security Guard Terminal • @florencia", size=9, weight=ft.FontWeight.W_600, color="#94A3B8"),
                            ft.Divider(height=8, color="#1E293B"),
                            *nav_widgets,
                        ],
                    ),
                    ft.Column(
                        spacing=5,
                        controls=[
                            ft.Divider(height=6, color="#1E293B"),
                            ft.Text(state["guard_name"], size=11, weight=ft.FontWeight.BOLD, color=WHITE),
                            ft.Text(state["gate_post"], size=9, weight=ft.FontWeight.W_600, color="#94A3B8"),
                            ft.OutlinedButton(
                                content=ft.Row(alignment=ft.MainAxisAlignment.CENTER, spacing=5, controls=[ft.Icon(name="logout", size=13, color=WHITE), ft.Text("Sign Out", size=11, weight=ft.FontWeight.BOLD, color=WHITE)]),
                                height=32,
                                style=ft.ButtonStyle(side=ft.BorderSide(1, "#334155"), shape=ft.RoundedRectangleBorder(radius=8)),
                                on_click=lambda e: on_logout(),
                            ),
                            ft.Text("PARISAR® by GLOBALDSIO IT SOLUTION", size=8, color="#64748B"),
                        ],
                    ),
                ],
            ),
        )

    def refresh():
        """Render the current Guard view with safe status-bar padding and smooth fade transition."""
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
                            ft.Column(
                                spacing=0,
                                controls=[
                                    ft.Text("PARISAR®", size=14, weight=ft.FontWeight.W_900, color=NAVY),
                                    ft.Text(state["section"], size=10, weight=ft.FontWeight.BOLD, color=TEXT_MUTED),
                                ],
                            ),
                        ],
                    ),
                    ft.Container(
                        bgcolor=MINT_BG,
                        padding=ft.Padding(8, 4, 8, 4),
                        border_radius=12,
                        content=ft.Text(f"Inside Campus: {inside_count()}", size=10, weight=ft.FontWeight.BOLD, color=MINT_TEXT),
                    ),
                ],
            ),
        )

        section_map = {
            "Gate Terminal": build_gate_terminal,
            "Active Queue": build_active_queue,
            "Visitor Register": build_visitor_register,
        }

        body_anim = ft.Container(
            expand=True,
            padding=12,
            opacity=0,
            offset=ft.Offset(0, 0.02),
            animate_opacity=ft.Animation(220, ft.AnimationCurve.EASE_OUT),
            animate_offset=ft.Animation(220, ft.AnimationCurve.EASE_OUT),
            content=ft.Column(scroll=ft.ScrollMode.AUTO, controls=[section_map.get(state["section"], build_gate_terminal)()]),
        )

        layers = [ft.Column(expand=True, spacing=0, controls=[top_bar, body_anim])]

        if state["drawer_open"]:
            layers.append(ft.Container(expand=True, bgcolor="#66000000", on_click=lambda e: (state.update({"drawer_open": False}), refresh())))
            layers.append(build_drawer())

        page.add(ft.Stack(expand=True, controls=layers))
        page.update()

        async def _fade():
            await asyncio.sleep(0.02)
            body_anim.opacity = 1
            body_anim.offset = ft.Offset(0, 0)
            page.update()

        page.run_task(_fade)

    refresh()
