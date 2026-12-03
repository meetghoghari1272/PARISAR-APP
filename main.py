import asyncio
import os
from urllib.parse import quote
import flet as ft

from resident_panel import render_resident_app
from admin_panel import render_admin_app
from super_admin_panel import render_super_admin_app
from guard_panel import render_guard_app

NAVY = "#0F172A"
NAVY_SOFT = "#1E293B"
EMERALD = "#059669"
EMERALD_LIGHT = "#10B981"
EMERALD_DARK = "#065F46"
MINT_BG = "#DCFCE7"
MINT_TEXT = "#166534"
AMBER_BG = "#FEF3C7"
AMBER_TEXT = "#92400E"
BLUE_BG = "#DBEAFE"
BLUE_TEXT = "#1E40AF"
RED_BG = "#FEE2E2"
RED_TEXT = "#B91C1C"
CANVAS = "#F8FAFC"
WHITE = "#FFFFFF"
BORDER = "#E2E8F0"
TEXT_MUTED = "#64748B"


def box_border(color: str, width: float = 1):
    """Return a uniform border across all four sides."""
    side = ft.BorderSide(width, color)
    return ft.Border(top=side, bottom=side, left=side, right=side)


def status_badge(label: str):
    """Return a compact status pill."""
    if label in ["Paid & Active", "Approved", "Active"]:
        bg, fg = MINT_BG, MINT_TEXT
    elif label in ["Accepted - Payment Due", "Pending Approval"]:
        bg, fg = AMBER_BG, AMBER_TEXT
    else:
        bg, fg = BLUE_BG, BLUE_TEXT
    return ft.Container(
        bgcolor=bg,
        padding=ft.Padding(7, 2, 7, 2),
        border_radius=10,
        content=ft.Text(label, size=9, weight=ft.FontWeight.BOLD, color=fg),
    )


def get_system_downloads_dir() -> str:
    """Resolve Mobile or PC Downloads directory."""
    android_dl = "/storage/emulated/0/Download"
    if os.path.isdir(android_dl):
        return android_dl
    pc_dl = os.path.join(os.path.expanduser("~"), "Downloads")
    os.makedirs(pc_dl, exist_ok=True)
    return pc_dl


def download_document_direct(page: ft.Page, filename: str, content: str, on_toast):
    """Save a document directly into the system Downloads folder."""
    safe_name = os.path.basename(filename or "PARISAR_Doc.txt")
    target = os.path.join(get_system_downloads_dir(), safe_name)
    try:
        with open(target, "w", encoding="utf-8") as f:
            f.write(content)
        on_toast(f"Downloaded to Downloads: {safe_name}")
    except Exception as exc:
        on_toast(f"Download failed: {exc}", True)


async def open_whatsapp_direct(page: ft.Page, phone: str, message: str, on_toast):
    """Launch WhatsApp directly for the target recipient mobile number."""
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


def default_demo_societies():
    """Return initial demo society entries."""
    return [
        {
            "name": "Florencia Residency CHS Ltd.",
            "handle": "@florencia",
            "city": "Pune",
            "flats": 120,
            "status_note": "Smart Gate Paid & Enabled",
        },
        {
            "name": "Emerald Greens Co-op Housing Society",
            "handle": "@emeraldgreens",
            "city": "Bengaluru",
            "flats": 48,
            "status_note": "Smart Gate Unpaid / Hidden",
        },
        {
            "name": "Heritage Heights Towers CHS",
            "handle": "@heritageheights",
            "city": "Mumbai",
            "flats": 185,
            "status_note": "Smart Gate Unpaid / Hidden • Subscription Expired",
        },
    ]


def main(page: ft.Page):
    """Main entry point for PARISAR cover screen, onboarding, plans, and role login."""
    page.title = "PARISAR® — Financial Governance & Smart Gate ERP"
    page.bgcolor = CANVAS
    page.padding = 0
    page.spacing = 0
    page.scroll = None
    page.window.width = 390
    page.window.height = 844
    page.window.resizable = True

    plans_catalog = {
        "30-Day Free Trial": {
            "range": "Up to 300 flats",
            "subtitle": "For committees evaluating PARISAR®",
            "price_label": "Free",
            "sub_price": "No setup fee during 30-day trial",
            "amount": 0,
            "features": "Full ERP, 0% Commission UPI QR, AGM Polls & Expense Ledger",
        },
        "Micro Society": {
            "range": "Up to 50 flats",
            "subtitle": "For boutique buildings (≤ 50 flats)",
            "price_label": "₹12,000 / year",
            "sub_price": "+ ₹5,000 one-time onboarding",
            "amount": 17000,
            "features": "Complete billing, CSV import/export & CA audit reports",
        },
        "Standard Society": {
            "range": "51 – 150 flats",
            "subtitle": "For mid-size communities (51–150 flats)",
            "price_label": "₹24,000 / year",
            "sub_price": "+ ₹5,000 one-time onboarding",
            "amount": 29000,
            "features": "Multi-wing billing cycles, facility bookings & AGM voting",
        },
        "Large Township": {
            "range": "151 – 300 flats",
            "subtitle": "For large gated societies (151–300 flats)",
            "price_label": "₹42,000 / year",
            "sub_price": "+ ₹5,000 one-time onboarding",
            "amount": 47000,
            "features": "Priority onboarding, multi-gate support & dedicated audit tools",
        },
    }

    app_state = {
        "view": "cover",  # "cover" | "portal" | "onboarding" | "plans" | "super_queue"
        "nav_stack": ["cover"],
        "role": "Resident",
        "otp_step": False,
        "selected_society": "Florencia Residency CHS Ltd.",
        "selected_handle": "@florencia",
        "handle_slug": "florencia",
        "selected_plan": "Large Township",
        "resident_email": "",
        "resident_password": "",
        "committee_email": "",
        "committee_password": "",
        "guard_mobile": "",
        "guard_pin": "",
        "super_email": "",
        "super_password": "",
        "otp_code": "",
        "societies": default_demo_societies(),
        "onboarding_requests": [
            {
                "id": "REQ-101",
                "society_name": "Shivalik Harmony Residency",
                "secretary": "Vikram Patel",
                "phone": "9825011223",
                "email": "secretary@shivalikharmony.in",
                "city": "Surat",
                "flats": 96,
                "smart_gate": True,
                "notes": "Wing A & B onboarding",
                "plan": "Standard Society",
                "amount": 29000,
                "status": "Pending Approval",
            }
        ],
    }

    def show_toast(msg: str, is_error: bool = False):
        """Display a floating snackbar message."""
        sb = ft.SnackBar(
            content=ft.Text(msg, size=11, color=WHITE, weight=ft.FontWeight.BOLD),
            bgcolor=RED_TEXT if is_error else EMERALD_DARK,
            behavior=ft.SnackBarBehavior.FLOATING,
            margin=10,
        )
        page.overlay.append(sb)
        sb.open = True
        page.update()

    def navigate_view(target: str):
        """Push a new view onto the safe navigation stack."""
        app_state["view"] = target
        if not app_state["nav_stack"] or app_state["nav_stack"][-1] != target:
            app_state["nav_stack"].append(target)
        render_root()

    def handle_safe_back():
        """Handle back actions safely without exiting the app unexpectedly."""
        if app_state["view"] == "portal" and app_state["otp_step"]:
            app_state["otp_step"] = False
            show_toast("Returned to credential step.")
            render_root()
            return
        if len(app_state["nav_stack"]) > 1:
            app_state["nav_stack"].pop()
            app_state["view"] = app_state["nav_stack"][-1]
            render_root()
            return
        if app_state["view"] not in ["cover", "portal"]:
            app_state["view"] = "portal"
            app_state["nav_stack"] = ["cover", "portal"]
            render_root()
        elif app_state["view"] == "portal":
            app_state["view"] = "cover"
            app_state["nav_stack"] = ["cover"]
            render_root()
        else:
            show_toast("Already on PARISAR cover screen.")

    page.on_view_pop = lambda e: handle_safe_back()
    page.on_keyboard_event = lambda e: handle_safe_back() if e.key in ["Escape", "BrowserBack", "GoBack"] else None

    def logout_back():
        """Lock session and return cleanly to portal view."""
        app_state["otp_step"] = False
        app_state["otp_code"] = ""
        app_state["view"] = "portal"
        app_state["nav_stack"] = ["cover", "portal"]
        show_toast("Signed out safely.")
        render_root()

    def open_role_panel(role_name: str, user_label: str, soc_name: str, flat_label: str = "A-502"):
        """Launch the selected role workspace."""
        if role_name == "Resident":
            render_resident_app(page, user_label, flat_label, soc_name, logout_back)
        elif role_name in ["Committee Admin", "Committee"]:
            render_admin_app(page, user_label, flat_label, soc_name, logout_back)
        elif role_name == "Super Admin":
            render_super_admin_app(page, user_label, soc_name, logout_back)
        elif role_name == "Gate Guard":
            render_guard_app(page, user_label, soc_name, logout_back)

    def activate_society_after_payment(req: dict):
        """Mark request paid & active and open that society's portal automatically."""
        req["status"] = "Paid & Active"
        slug = "".join([c.lower() for c in req["society_name"] if c.isalnum()])[:14] or "society"
        handle = f"@{slug}"
        if not any(s["name"].lower() == req["society_name"].lower() for s in app_state["societies"]):
            app_state["societies"].insert(
                0,
                {
                    "name": req["society_name"],
                    "handle": handle,
                    "city": req["city"] or "India",
                    "flats": req["flats"],
                    "status_note": f"{req['plan']} • Paid & Active",
                },
            )
        app_state["selected_society"] = req["society_name"]
        app_state["selected_handle"] = handle
        app_state["handle_slug"] = slug
        show_toast(f"Payment completed! Opening {req['society_name']} portal...")
        open_role_panel("Committee", req["secretary"] or req["email"], req["society_name"], "A-101")

    def clear_demo_societies_state():
        """Clear demo societies list and reset login inputs."""
        app_state["societies"] = []
        app_state["selected_society"] = ""
        app_state["selected_handle"] = ""
        app_state["handle_slug"] = ""
        app_state["resident_email"] = ""
        app_state["resident_password"] = ""
        app_state["committee_email"] = ""
        app_state["committee_password"] = ""
        app_state["guard_mobile"] = ""
        app_state["guard_pin"] = ""
        app_state["super_email"] = ""
        app_state["super_password"] = ""
        app_state["otp_step"] = False
        app_state["otp_code"] = ""
        show_toast("Demo societies cleared!")
        render_root()

    def restore_demo_societies_state():
        """Restore default demo societies if needed."""
        app_state["societies"] = default_demo_societies()
        app_state["selected_society"] = "Florencia Residency CHS Ltd."
        app_state["selected_handle"] = "@florencia"
        app_state["handle_slug"] = "florencia"
        show_toast("Demo societies restored.")
        render_root()

    # ==========================================
    # ANIMATED COVER PAGE (FIRST SCREEN)
    # ==========================================
    def build_cover_view():
        """Render animated cover page with smooth floating aura and role highlights."""
        blob_top = ft.Container(
            width=180,
            height=180,
            border_radius=90,
            bgcolor="#D1FAE5",
            opacity=0.65,
            left=-50,
            top=-45,
            animate_position=ft.Animation(1800, ft.AnimationCurve.EASE_IN_OUT),
        )
        blob_bottom = ft.Container(
            width=210,
            height=210,
            border_radius=105,
            bgcolor="#E0E7FF",
            opacity=0.55,
            right=-65,
            bottom=45,
            animate_position=ft.Animation(2000, ft.AnimationCurve.EASE_IN_OUT),
        )

        hero_badge = ft.Container(
            bgcolor=WHITE,
            border=box_border(BORDER, 1),
            border_radius=20,
            padding=ft.Padding(11, 5, 11, 5),
            opacity=0,
            offset=ft.Offset(0, 0.2),
            animate_opacity=ft.Animation(500, ft.AnimationCurve.EASE_OUT),
            animate_offset=ft.Animation(500, ft.AnimationCurve.EASE_OUT),
            content=ft.Row(
                spacing=6,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                controls=[
                    ft.Container(width=7, height=7, border_radius=4, bgcolor=EMERALD_LIGHT),
                    ft.Text("0% COMMISSION DIRECT-TO-BANK • FY 2026–27", size=9, weight=ft.FontWeight.BOLD, color=NAVY),
                ],
            ),
        )

        brand_title = ft.Column(
            spacing=5,
            opacity=0,
            offset=ft.Offset(0, 0.25),
            animate_opacity=ft.Animation(650, ft.AnimationCurve.EASE_OUT),
            animate_offset=ft.Animation(650, ft.AnimationCurve.EASE_OUT),
            controls=[
                ft.Row(
                    vertical_alignment=ft.CrossAxisAlignment.START,
                    spacing=2,
                    controls=[
                        ft.Text("PARISAR", size=32, weight=ft.FontWeight.W_900, color=NAVY),
                        ft.Text("®", size=14, weight=ft.FontWeight.BOLD, color=EMERALD),
                    ],
                ),
                ft.Text(
                    "Financial Governance & Smart Gate ERP for Indian Housing Societies.",
                    size=17,
                    weight=ft.FontWeight.BOLD,
                    color=NAVY,
                ),
                ft.Text(
                    "Direct-to-Bank UPI QR, 1-flat-1-vote AGM polls, transparent expense ledger & gate security.",
                    size=11,
                    color=TEXT_MUTED,
                ),
            ],
        )

        highlights = [
            ("account_balance_wallet", "Direct-to-Bank UPI QR & Billing Ledger"),
            ("verified_user", "Smart Gate 4-Digit PIN & Visitor Queue"),
            ("groups_rounded", "1-Flat-1-Vote AGM Polls & Society Onboarding"),
        ]
        feature_tiles = []
        for idx, (ic, txt) in enumerate(highlights):
            feature_tiles.append(
                ft.Container(
                    bgcolor=WHITE,
                    border=box_border(BORDER, 1),
                    border_radius=12,
                    padding=ft.Padding(11, 9, 11, 9),
                    opacity=0,
                    offset=ft.Offset(0, 0.2 + idx * 0.07),
                    animate_opacity=ft.Animation(550 + idx * 130, ft.AnimationCurve.EASE_OUT),
                    animate_offset=ft.Animation(550 + idx * 130, ft.AnimationCurve.EASE_OUT),
                    content=ft.Row(
                        spacing=9,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        controls=[
                            ft.Container(
                                width=32,
                                height=32,
                                border_radius=9,
                                bgcolor=MINT_BG if idx == 1 else "#EEF2FF",
                                alignment=ft.Alignment(0, 0),
                                content=ft.Icon(name=ic, size=16, color=EMERALD if idx == 1 else NAVY),
                            ),
                            ft.Text(txt, size=11, weight=ft.FontWeight.BOLD, color=NAVY, expand=True),
                        ],
                    ),
                )
            )

        cta_block = ft.Column(
            spacing=7,
            opacity=0,
            offset=ft.Offset(0, 0.3),
            animate_opacity=ft.Animation(750, ft.AnimationCurve.EASE_OUT),
            animate_offset=ft.Animation(750, ft.AnimationCurve.EASE_OUT),
            controls=[
                ft.ElevatedButton(
                    content=ft.Row(
                        alignment=ft.MainAxisAlignment.CENTER,
                        spacing=8,
                        controls=[
                            ft.Text("Enter PARISAR", size=13, weight=ft.FontWeight.BOLD, color=WHITE),
                            ft.Icon(name="arrow_forward_rounded", size=16, color=WHITE),
                        ],
                    ),
                    bgcolor=NAVY,
                    height=44,
                    style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=11)),
                    on_click=lambda e: navigate_view("portal"),
                ),
                ft.Text(
                    "Powered by GLOBALDSIO IT SOLUTION",
                    size=10,
                    weight=ft.FontWeight.W_600,
                    color=TEXT_MUTED,
                    text_align=ft.TextAlign.CENTER,
                ),
            ],
        )

        foreground = ft.Container(
            expand=True,
            padding=ft.Padding(16, 40, 16, 16),
            content=ft.Column(
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                controls=[
                    ft.Column(spacing=10, controls=[hero_badge, brand_title]),
                    ft.Column(spacing=8, controls=feature_tiles),
                    cta_block,
                ],
            ),
        )

        async def _animate_cover():
            await asyncio.sleep(0.05)
            blob_top.left = -25
            blob_top.top = -25
            blob_bottom.right = -45
            blob_bottom.bottom = 65
            hero_badge.opacity = 1
            hero_badge.offset = ft.Offset(0, 0)
            brand_title.opacity = 1
            brand_title.offset = ft.Offset(0, 0)
            for t in feature_tiles:
                t.opacity = 1
                t.offset = ft.Offset(0, 0)
            cta_block.opacity = 1
            cta_block.offset = ft.Offset(0, 0)
            page.update()

            flip = False
            while app_state["view"] == "cover":
                await asyncio.sleep(2.1)
                if app_state["view"] != "cover":
                    break
                flip = not flip
                blob_top.left = -10 if flip else -32
                blob_top.top = -12 if flip else -28
                blob_bottom.bottom = 78 if flip else 52
                page.update()

        page.run_task(_animate_cover)

        return ft.Stack(expand=True, controls=[blob_top, blob_bottom, foreground])

    # ==========================================
    # TOP BAR WITH SAFE STATUS BAR PADDING & UNDERLINE
    # ==========================================
    def build_top_bar():
        """Render safe-area mobile top bar with active underline and conditional request color."""
        pending_cnt = sum(1 for r in app_state["onboarding_requests"] if r["status"] != "Paid & Active")

        def make_tab(label: str, target_view: str, is_requests: bool = False):
            is_active = app_state["view"] == target_view
            if is_requests and pending_cnt > 0:
                txt_color = EMERALD
                txt_weight = ft.FontWeight.BOLD
            elif is_active:
                txt_color = NAVY
                txt_weight = ft.FontWeight.BOLD
            else:
                txt_color = TEXT_MUTED
                txt_weight = ft.FontWeight.W_600

            return ft.Container(
                padding=ft.Padding(2, 4, 2, 6),
                border=ft.Border(bottom=ft.BorderSide(2 if is_active else 0, NAVY if is_active else "transparent")),
                on_click=lambda e, tv=target_view: navigate_view(tv),
                content=ft.Text(label, size=11, weight=txt_weight, color=txt_color),
            )

        back_btn = ft.Container(
            width=26,
            height=26,
            border_radius=7,
            alignment=ft.Alignment(0, 0),
            on_click=lambda e: handle_safe_back(),
            content=ft.Icon(name="arrow_back_ios_new", size=14, color=NAVY),
        )

        return ft.Container(
            bgcolor=WHITE,
            padding=ft.Padding(10, 36, 10, 6),
            border=ft.Border(bottom=ft.BorderSide(1, BORDER)),
            content=ft.Column(
                spacing=6,
                controls=[
                    ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        controls=[
                            ft.Row(
                                spacing=5,
                                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                                controls=[
                                    back_btn,
                                    ft.Text("PARISAR®", size=14, weight=ft.FontWeight.W_900, color=NAVY),
                                ],
                            ),
                            ft.ElevatedButton(
                                content=ft.Text("Onboard Society", size=10, weight=ft.FontWeight.BOLD, color=WHITE),
                                bgcolor=NAVY,
                                height=30,
                                style=ft.ButtonStyle(
                                    padding=ft.Padding(9, 0, 9, 0),
                                    shape=ft.RoundedRectangleBorder(radius=8),
                                ),
                                on_click=lambda e: navigate_view("onboarding"),
                            ),
                        ],
                    ),
                    ft.Row(
                        scroll=ft.ScrollMode.AUTO,
                        spacing=14,
                        controls=[
                            make_tab("Portals", "portal", is_requests=False),
                            make_tab("Plans", "plans", is_requests=False),
                            make_tab(f"Requests ({pending_cnt})", "super_queue", is_requests=True),
                        ],
                    ),
                ],
            ),
        )

    # ==========================================
    # VIEW 1: PORTAL LOGIN
    # ==========================================
    def build_portal_view():
        """Render Sign in to PARISAR card for Resident, Committee, Gate Guard, and Super Admin."""
        role_tabs = ["Resident", "Committee", "Gate Guard", "Super Admin"]
        role_row_1 = []
        role_row_2 = []
        for idx, r_name in enumerate(role_tabs):
            active = app_state["role"] == r_name
            tile = ft.Container(
                expand=True,
                height=34,
                border_radius=8,
                bgcolor=NAVY if active else WHITE,
                border=box_border(NAVY if active else BORDER, 1),
                alignment=ft.Alignment(0, 0),
                on_click=lambda e, rn=r_name: (app_state.update({"role": rn, "otp_step": False, "otp_code": ""}), render_root()),
                content=ft.Text(r_name, size=10, weight=ft.FontWeight.BOLD, color=WHITE if active else NAVY),
            )
            if idx < 2:
                role_row_1.append(tile)
            else:
                role_row_2.append(tile)

        handle_options = [ft.dropdown.Option(s["handle"]) for s in app_state["societies"]]
        cur_handle_val = app_state["selected_handle"] if any(s["handle"] == app_state["selected_handle"] for s in app_state["societies"]) else None

        def on_handle_dropdown(e):
            chosen_h = e.control.value or ""
            app_state["selected_handle"] = chosen_h
            app_state["handle_slug"] = chosen_h.lstrip("@")
            matched = next((s for s in app_state["societies"] if s["handle"] == chosen_h), None)
            if matched:
                app_state["selected_society"] = matched["name"]
            render_root()

        def on_slug_change(e):
            val = (e.control.value or "").strip().lstrip("@")
            app_state["handle_slug"] = val
            app_state["selected_handle"] = f"@{val}" if val else ""

        handle_selector_row = ft.Column(
            spacing=5,
            controls=[
                ft.Row(
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[
                        ft.Text("Society Portal Handle", size=11, weight=ft.FontWeight.BOLD, color=NAVY),
                        ft.Text(app_state["selected_society"] or "No society selected", size=10, weight=ft.FontWeight.BOLD, color=EMERALD),
                    ],
                ),
                ft.Row(
                    spacing=6,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[
                        ft.Container(
                            expand=True,
                            content=ft.TextField(
                                value=app_state["handle_slug"],
                                hint_text="society handle",
                                text_size=12,
                                border_radius=9,
                                bgcolor=WHITE,
                                border_color=BORDER,
                                on_change=on_slug_change,
                            ),
                        ),
                        ft.Container(
                            width=126,
                            content=ft.Dropdown(
                                value=cur_handle_val,
                                hint_text="Select",
                                text_size=11,
                                border_radius=9,
                                bgcolor=WHITE,
                                border_color=BORDER,
                                options=handle_options,
                                on_change=on_handle_dropdown,
                            ),
                        ),
                    ],
                ),
            ],
        )

        role_fields = []
        primary_btn_text = "Sign In →"
        demo_fill_action = None

        if app_state["role"] == "Resident":
            role_fields = [
                handle_selector_row,
                ft.TextField(
                    value=app_state["resident_email"],
                    hint_text="aarav@florencia.in",
                    label="Resident Email",
                    text_size=12,
                    border_radius=9,
                    bgcolor=WHITE,
                    border_color=BORDER,
                    on_change=lambda e: app_state.update({"resident_email": e.control.value or ""}),
                ),
                ft.TextField(
                    value=app_state["resident_password"],
                    hint_text="Enter password",
                    label="Password",
                    password=True,
                    can_reveal_password=True,
                    text_size=12,
                    border_radius=9,
                    bgcolor=WHITE,
                    border_color=BORDER,
                    on_change=lambda e: app_state.update({"resident_password": e.control.value or ""}),
                ),
            ]
            primary_btn_text = "Sign In to Resident Portal →"

            def _fill_res(e):
                app_state["resident_email"] = "aarav@florencia.in"
                app_state["resident_password"] = "password123"
                show_toast("Resident demo credentials filled.")
                render_root()

            demo_fill_action = _fill_res

        elif app_state["role"] == "Committee":
            role_fields = [
                handle_selector_row,
                ft.TextField(
                    value=app_state["committee_email"],
                    hint_text="admin@florencia.in",
                    label="Committee Admin Email",
                    text_size=12,
                    border_radius=9,
                    bgcolor=WHITE,
                    border_color=BORDER,
                    on_change=lambda e: app_state.update({"committee_email": e.control.value or ""}),
                ),
                ft.TextField(
                    value=app_state["committee_password"],
                    hint_text="Enter password",
                    label="Password",
                    password=True,
                    can_reveal_password=True,
                    text_size=12,
                    border_radius=9,
                    bgcolor=WHITE,
                    border_color=BORDER,
                    on_change=lambda e: app_state.update({"committee_password": e.control.value or ""}),
                ),
            ]
            primary_btn_text = "Sign In to Committee Admin →"

            def _fill_com(e):
                app_state["committee_email"] = "admin@florencia.in"
                app_state["committee_password"] = "admin123"
                show_toast("Committee Admin demo credentials filled.")
                render_root()

            demo_fill_action = _fill_com

        elif app_state["role"] == "Gate Guard":
            role_fields = [
                handle_selector_row,
                ft.TextField(
                    value=app_state["guard_mobile"],
                    hint_text="9823099001",
                    label="Guard 10-Digit Mobile Number",
                    keyboard_type=ft.KeyboardType.PHONE,
                    max_length=10,
                    text_size=12,
                    border_radius=9,
                    bgcolor=WHITE,
                    border_color=BORDER,
                    on_change=lambda e: app_state.update({"guard_mobile": e.control.value or ""}),
                ),
                ft.TextField(
                    value=app_state["guard_pin"],
                    hint_text="••••",
                    label="4-Digit Security PIN",
                    password=True,
                    can_reveal_password=True,
                    keyboard_type=ft.KeyboardType.NUMBER,
                    max_length=4,
                    text_size=12,
                    border_radius=9,
                    bgcolor=WHITE,
                    border_color=BORDER,
                    on_change=lambda e: app_state.update({"guard_pin": e.control.value or ""}),
                ),
            ]
            if app_state["otp_step"]:
                role_fields.append(
                    ft.TextField(
                        value=app_state["otp_code"],
                        hint_text="Enter 6-digit OTP (e.g. 482910)",
                        label="Guard Verification OTP",
                        keyboard_type=ft.KeyboardType.NUMBER,
                        max_length=6,
                        text_size=12,
                        border_radius=9,
                        bgcolor=WHITE,
                        border_color=BORDER,
                        on_change=lambda e: app_state.update({"otp_code": e.control.value or ""}),
                    )
                )
            primary_btn_text = "Verify OTP & Open Guard Terminal →" if app_state["otp_step"] else "Sign In To Guard Terminal →"

            def _fill_guard(e):
                app_state["guard_mobile"] = "9823099001"
                app_state["guard_pin"] = "1234"
                show_toast("Gate Guard demo credentials filled.")
                render_root()

            demo_fill_action = _fill_guard

        else:
            role_fields = [
                ft.TextField(
                    value=app_state["super_email"],
                    hint_text="hey@globaldsio.in",
                    label="Platform Master Email",
                    text_size=12,
                    border_radius=9,
                    bgcolor=WHITE,
                    border_color=BORDER,
                    on_change=lambda e: app_state.update({"super_email": e.control.value or ""}),
                ),
                ft.TextField(
                    value=app_state["super_password"],
                    hint_text="Enter password",
                    label="Master Password",
                    password=True,
                    can_reveal_password=True,
                    text_size=12,
                    border_radius=9,
                    bgcolor=WHITE,
                    border_color=BORDER,
                    on_change=lambda e: app_state.update({"super_password": e.control.value or ""}),
                ),
            ]
            if app_state["otp_step"]:
                role_fields.append(
                    ft.TextField(
                        value=app_state["otp_code"],
                        hint_text="Enter 6-digit OTP (e.g. 482910)",
                        label="6-Digit Email OTP",
                        keyboard_type=ft.KeyboardType.NUMBER,
                        max_length=6,
                        text_size=12,
                        border_radius=9,
                        bgcolor=WHITE,
                        border_color=BORDER,
                        on_change=lambda e: app_state.update({"otp_code": e.control.value or ""}),
                    )
                )
            primary_btn_text = "Verify OTP & Sign In →" if app_state["otp_step"] else "Send 6-Digit Email OTP →"

            def _fill_super(e):
                app_state["super_email"] = "hey@globaldsio.in"
                app_state["super_password"] = "admin123"
                show_toast("Super Admin demo credentials filled.")
                render_root()

            demo_fill_action = _fill_super

        target_soc = app_state["selected_society"] or (app_state["handle_slug"].title() + " CHS Ltd." if app_state["handle_slug"] else "PARISAR Society")

        def submit_login(e):
            cur_role = app_state["role"]
            if cur_role == "Resident":
                em = (app_state["resident_email"] or "").strip()
                pw = (app_state["resident_password"] or "").strip()
                if not em or not pw:
                    show_toast("Enter Resident Email and Password.", True)
                    return
                open_role_panel("Resident", em, target_soc, "A-502")

            elif cur_role == "Committee":
                em = (app_state["committee_email"] or "").strip()
                pw = (app_state["committee_password"] or "").strip()
                if not em or not pw:
                    show_toast("Enter Committee Admin Email and Password.", True)
                    return
                open_role_panel("Committee", em, target_soc, "A-101")

            elif cur_role == "Gate Guard":
                mob = "".join([c for c in (app_state["guard_mobile"] or "") if c.isdigit()])
                pin = "".join([c for c in (app_state["guard_pin"] or "") if c.isdigit()])
                if len(mob) != 10 or len(pin) != 4:
                    show_toast("Enter 10-digit Guard Mobile and 4-digit PIN.", True)
                    return
                if not app_state["otp_step"]:
                    app_state["otp_step"] = True
                    show_toast("Gate Guard OTP sent (Demo OTP: 482910).")
                    render_root()
                    return
                if (app_state["otp_code"] or "").strip() != "482910":
                    show_toast("Invalid OTP. Use 482910.", True)
                    return
                open_role_panel("Gate Guard", f"Guard ({mob})", target_soc)

            else:
                em = (app_state["super_email"] or "").strip()
                pw = (app_state["super_password"] or "").strip()
                if not em or not pw:
                    show_toast("Enter Platform Master Email and Password.", True)
                    return
                if not app_state["otp_step"]:
                    app_state["otp_step"] = True
                    show_toast("6-digit email OTP sent (Demo OTP: 482910).")
                    render_root()
                    return
                if (app_state["otp_code"] or "").strip() != "482910":
                    show_toast("Invalid OTP. Use 482910.", True)
                    return
                open_role_panel("Super Admin", em, target_soc)

        sign_in_card = ft.Container(
            bgcolor=WHITE,
            border_radius=12,
            padding=12,
            border=box_border(BORDER, 1),
            content=ft.Column(
                spacing=8,
                controls=[
                    ft.Text("Sign in to PARISAR®", size=15, weight=ft.FontWeight.W_900, color=NAVY),
                    ft.Text("Choose your portal role and enter your society handle to begin.", size=10, color=TEXT_MUTED),
                    ft.Row(spacing=6, controls=role_row_1),
                    ft.Row(spacing=6, controls=role_row_2),
                    *role_fields,
                    ft.Row(
                        spacing=6,
                        controls=[
                            ft.ElevatedButton(
                                content=ft.Text(primary_btn_text, size=11, weight=ft.FontWeight.BOLD, color=WHITE),
                                bgcolor=NAVY,
                                expand=True,
                                height=38,
                                style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=9)),
                                on_click=submit_login,
                            ),
                            ft.OutlinedButton(
                                content=ft.Text("Fill Demo Credentials", size=10, weight=ft.FontWeight.BOLD, color=NAVY),
                                height=38,
                                style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=9)),
                                on_click=demo_fill_action,
                            ),
                        ],
                    ),
                    ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        controls=[
                            ft.Row(spacing=4, controls=[ft.Icon(name="shield", size=12, color=EMERALD), ft.Text("Multi-Tenant Isolation Active", size=9, weight=ft.FontWeight.W_600, color=TEXT_MUTED)]),
                            ft.Text("hey@globaldsio.in", size=9, color=TEXT_MUTED),
                        ],
                    ),
                ],
            ),
        )

        soc_cards = []
        for s in app_state["societies"]:
            def launch_direct_role(e, sc=s, r_lbl="Resident"):
                app_state["selected_society"] = sc["name"]
                app_state["selected_handle"] = sc["handle"]
                app_state["handle_slug"] = sc["handle"].lstrip("@")
                if r_lbl == "Resident":
                    open_role_panel("Resident", "Aarav Kulkarni", sc["name"], "A-502")
                elif r_lbl == "Admin":
                    open_role_panel("Committee", "Rajeshwari Deshmukh", sc["name"], "A-101")
                else:
                    open_role_panel("Gate Guard", "Mahesh Bhosale", sc["name"])

            soc_cards.append(
                ft.Container(
                    bgcolor=WHITE,
                    border_radius=10,
                    padding=10,
                    border=box_border(BORDER, 1),
                    content=ft.Column(
                        spacing=5,
                        controls=[
                            ft.Text(s["name"], size=12, weight=ft.FontWeight.BOLD, color=NAVY),
                            ft.Text(f"{s['handle']} • {s['city']} • {s['flats']} Flats • {s['status_note']}", size=10, color=TEXT_MUTED),
                            ft.Row(
                                spacing=6,
                                controls=[
                                    ft.OutlinedButton(content=ft.Text("Resident", size=10, weight=ft.FontWeight.BOLD, color=NAVY), height=28, on_click=lambda e, sc=s: launch_direct_role(e, sc, "Resident")),
                                    ft.OutlinedButton(content=ft.Text("Admin", size=10, weight=ft.FontWeight.BOLD, color=NAVY), height=28, on_click=lambda e, sc=s: launch_direct_role(e, sc, "Admin")),
                                    ft.OutlinedButton(content=ft.Text("Guard", size=10, weight=ft.FontWeight.BOLD, color=NAVY), height=28, on_click=lambda e, sc=s: launch_direct_role(e, sc, "Guard")),
                                ],
                            ),
                        ],
                    ),
                )
            )

        if not soc_cards:
            soc_cards.append(
                ft.Container(
                    bgcolor=WHITE,
                    border_radius=10,
                    padding=12,
                    border=box_border(BORDER, 1),
                    content=ft.Column(
                        spacing=6,
                        controls=[
                            ft.Text("Demo societies cleared. Enter handle above or onboard a new society.", size=11, color=TEXT_MUTED),
                            ft.Row(
                                spacing=8,
                                controls=[
                                    ft.OutlinedButton(content=ft.Text("Restore Demo", size=10, weight=ft.FontWeight.BOLD, color=NAVY), height=30, on_click=lambda e: restore_demo_societies_state()),
                                    ft.ElevatedButton(content=ft.Text("Onboard Society", size=10, weight=ft.FontWeight.BOLD, color=WHITE), bgcolor=NAVY, height=30, on_click=lambda e: navigate_view("onboarding")),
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
                    bgcolor=MINT_BG,
                    padding=ft.Padding(8, 3, 8, 3),
                    border_radius=12,
                    content=ft.Text("0% Commission Direct-to-Bank • FY 2026–27 • GLOBALDSIO IT SOLUTION", size=9, weight=ft.FontWeight.BOLD, color=MINT_TEXT),
                ),
                ft.Text("Financial Governance & Smart Gate ERP for Indian Housing Societies.", size=17, weight=ft.FontWeight.W_900, color=NAVY),
                ft.Text("Direct-to-Bank UPI QR, 1-flat-1-vote AGM polls, expense ledger & perimeter security.", size=11, color=TEXT_MUTED),
                sign_in_card,
                ft.Row(
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[
                        ft.Text(f"Registered Society Portals ({len(app_state['societies'])})", size=13, weight=ft.FontWeight.BOLD, color=NAVY),
                        ft.OutlinedButton(content=ft.Text("Reset Demo", size=10, weight=ft.FontWeight.BOLD, color=NAVY), height=28, on_click=lambda e: clear_demo_societies_state()),
                    ],
                ),
                *soc_cards,
            ],
        )

    # ==========================================
    # VIEW 2: REQUEST SOCIETY ONBOARDING
    # ==========================================
    def build_onboarding_view():
        """Render Request Society Onboarding form with plan selector and Super Admin submission."""
        tf_soc_name = ft.TextField(hint_text="e.g. Lakeview Paradise CHS Ltd.", label="Housing Society Name", text_size=12, border_radius=9, bgcolor=WHITE, border_color=BORDER)
        tf_sec_name = ft.TextField(hint_text="Full name", label="Secretary / Contact Name", text_size=12, border_radius=9, bgcolor=WHITE, border_color=BORDER)
        tf_phone = ft.TextField(hint_text="10-digit mobile", label="Mobile / WhatsApp Number", keyboard_type=ft.KeyboardType.PHONE, text_size=12, border_radius=9, bgcolor=WHITE, border_color=BORDER)
        tf_email = ft.TextField(hint_text="committee@society.in", label="Official Email", text_size=12, border_radius=9, bgcolor=WHITE, border_color=BORDER)
        tf_city = ft.TextField(value="Surat", label="City", text_size=12, border_radius=9, bgcolor=WHITE, border_color=BORDER)
        tf_flats = ft.TextField(value="80", label="Total Flats", keyboard_type=ft.KeyboardType.NUMBER, text_size=12, border_radius=9, bgcolor=WHITE, border_color=BORDER)
        tf_notes = ft.TextField(hint_text="Wings, billing cycle, or notes...", label="Requirements / Notes", text_size=11, border_radius=9, bgcolor=WHITE, border_color=BORDER)
        smart_gate_flag = {"enabled": True}

        cb_gate = ft.Checkbox(
            value=True,
            label="Interested in Paid Smart Gate Add-On",
            on_change=lambda e: smart_gate_flag.update({"enabled": bool(e.control.value)}),
        )

        plan_tiles = []
        for p_name, p_info in plans_catalog.items():
            is_sel = app_state["selected_plan"] == p_name
            plan_tiles.append(
                ft.Container(
                    bgcolor=WHITE,
                    border_radius=10,
                    padding=10,
                    border=box_border(EMERALD if is_sel else BORDER, 2 if is_sel else 1),
                    on_click=lambda e, pn=p_name: (app_state.update({"selected_plan": pn}), show_toast(f"Selected {pn}"), render_root()),
                    content=ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        controls=[
                            ft.Column(
                                spacing=2,
                                expand=True,
                                controls=[
                                    ft.Text(f"{p_name} ({p_info['range']})", size=12, weight=ft.FontWeight.BOLD, color=NAVY),
                                    ft.Text(p_info["sub_price"], size=10, color=TEXT_MUTED),
                                ],
                            ),
                            ft.Text(p_info["price_label"], size=12, weight=ft.FontWeight.BOLD, color=EMERALD),
                        ],
                    ),
                )
            )

        def submit_onboarding(e):
            s_name = (tf_soc_name.value or "").strip()
            sec = (tf_sec_name.value or "").strip()
            ph = (tf_phone.value or "").strip()
            em = (tf_email.value or "").strip()
            if not s_name or not sec:
                show_toast("Enter Housing Society Name and Secretary Name.", True)
                return
            try:
                f_cnt = int((tf_flats.value or "80").strip() or "80")
            except Exception:
                f_cnt = 80

            chosen_plan = app_state["selected_plan"]
            amt = plans_catalog[chosen_plan]["amount"]
            app_state["onboarding_requests"].insert(
                0,
                {
                    "id": f"REQ-{102 + len(app_state['onboarding_requests'])}",
                    "society_name": s_name,
                    "secretary": sec,
                    "phone": ph,
                    "email": em,
                    "city": (tf_city.value or "India").strip(),
                    "flats": f_cnt,
                    "smart_gate": smart_gate_flag["enabled"],
                    "notes": (tf_notes.value or "").strip(),
                    "plan": chosen_plan,
                    "amount": amt,
                    "status": "Pending Approval",
                },
            )
            show_toast(f"Onboarding request sent to Super Admin for {s_name} ({chosen_plan}).")
            navigate_view("super_queue")

        return ft.Column(
            spacing=10,
            controls=[
                ft.Text("Request Society Onboarding", size=16, weight=ft.FontWeight.W_900, color=NAVY),
                ft.Text("Submissions route directly to Super Admin. Choose a yearly plan below.", size=11, color=TEXT_MUTED),
                ft.Container(
                    bgcolor=WHITE,
                    border_radius=12,
                    padding=12,
                    border=box_border(BORDER, 1),
                    content=ft.Column(
                        spacing=8,
                        controls=[
                            tf_soc_name,
                            tf_sec_name,
                            tf_phone,
                            tf_email,
                            ft.Row(spacing=8, controls=[ft.Container(expand=True, content=tf_city), ft.Container(expand=True, content=tf_flats)]),
                            cb_gate,
                            tf_notes,
                            ft.Text("Select Yearly Plan", size=12, weight=ft.FontWeight.BOLD, color=NAVY),
                            *plan_tiles,
                            ft.Row(
                                spacing=8,
                                controls=[
                                    ft.OutlinedButton(content=ft.Text("Cancel", size=11, weight=ft.FontWeight.BOLD, color=NAVY), expand=True, height=38, on_click=lambda e: handle_safe_back()),
                                    ft.ElevatedButton(content=ft.Text("Submit Enquiry", size=11, weight=ft.FontWeight.BOLD, color=WHITE), bgcolor=NAVY, expand=True, height=38, on_click=submit_onboarding),
                                ],
                            ),
                        ],
                    ),
                ),
            ],
        )

    # ==========================================
    # VIEW 3: ANNUAL SAAS PLANS (GREEN HIGHLIGHT ON CLICK)
    # ==========================================
    def build_plans_view():
        """Render Annual SaaS Plans with immediate green border highlight when clicked."""
        cards = []
        for p_name, info in plans_catalog.items():
            is_sel = app_state["selected_plan"] == p_name

            def select_only(e, pn=p_name):
                app_state["selected_plan"] = pn
                show_toast(f"Selected plan: {pn}")
                render_root()

            def select_and_onboard(e, pn=p_name):
                app_state["selected_plan"] = pn
                navigate_view("onboarding")

            cards.append(
                ft.Container(
                    bgcolor=WHITE,
                    border_radius=12,
                    padding=12,
                    border=box_border(EMERALD if is_sel else BORDER, 2 if is_sel else 1),
                    on_click=select_only,
                    content=ft.Column(
                        spacing=5,
                        controls=[
                            ft.Row(
                                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                                controls=[
                                    ft.Text(info["range"], size=10, weight=ft.FontWeight.BOLD, color=EMERALD),
                                    ft.Text("SELECTED" if is_sel else "", size=9, weight=ft.FontWeight.W_900, color=EMERALD),
                                ],
                            ),
                            ft.Text(p_name, size=14, weight=ft.FontWeight.BOLD, color=NAVY),
                            ft.Text(info["subtitle"], size=10, color=TEXT_MUTED),
                            ft.Text(info["price_label"], size=16, weight=ft.FontWeight.W_900, color=NAVY),
                            ft.Text(info["sub_price"], size=10, color=TEXT_MUTED),
                            ft.Text(info["features"], size=11, color=NAVY),
                            ft.ElevatedButton(
                                content=ft.Text(
                                    "Selected Plan" if is_sel else "Select Plan & Onboard",
                                    size=11,
                                    weight=ft.FontWeight.BOLD,
                                    color=WHITE,
                                ),
                                bgcolor=EMERALD if is_sel else NAVY,
                                height=36,
                                style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=8)),
                                on_click=select_and_onboard,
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
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[
                        ft.Text("Transparent Annual SaaS Plans", size=15, weight=ft.FontWeight.W_900, color=NAVY, expand=True),
                        ft.ElevatedButton(
                            content=ft.Text("30-Day Trial", size=10, weight=ft.FontWeight.BOLD, color=WHITE),
                            bgcolor=EMERALD,
                            height=32,
                            on_click=lambda e: (app_state.update({"selected_plan": "30-Day Free Trial"}), navigate_view("onboarding")),
                        ),
                    ],
                ),
                ft.Text("Click any plan to highlight in green. Zero ad trackers & zero gateway commission.", size=11, color=TEXT_MUTED),
                *cards,
            ],
        )

    # ==========================================
    # VIEW 4: SUPER ADMIN REQUEST QUEUE -> ACCEPT -> PAYMENT -> AUTO SOCIETY PORTAL
    # ==========================================
    def build_super_queue_view():
        """Render onboarding requests where accepting and completing payment opens the society portal."""
        req_cards = []
        for r in app_state["onboarding_requests"]:
            st = r["status"]
            action_controls = []

            if st == "Pending Approval":
                action_controls.append(
                    ft.ElevatedButton(
                        content=ft.Text("Accept Society", size=11, weight=ft.FontWeight.BOLD, color=WHITE),
                        bgcolor=NAVY,
                        expand=True,
                        height=36,
                        on_click=lambda e, item=r: (item.update({"status": "Accepted - Payment Due"}), show_toast(f"Accepted {item['society_name']}. Complete payment to open portal."), render_root()),
                    )
                )
            elif st == "Accepted - Payment Due":
                action_controls.append(
                    ft.ElevatedButton(
                        content=ft.Text(f"Complete Payment (₹{r['amount']:,}) & Open Portal", size=11, weight=ft.FontWeight.BOLD, color=WHITE),
                        bgcolor=EMERALD,
                        expand=True,
                        height=36,
                        on_click=lambda e, item=r: activate_society_after_payment(item),
                    )
                )
            else:
                action_controls.append(
                    ft.OutlinedButton(
                        content=ft.Text("Open Society Portal →", size=11, weight=ft.FontWeight.BOLD, color=EMERALD),
                        expand=True,
                        height=36,
                        on_click=lambda e, item=r: activate_society_after_payment(item),
                    )
                )

            if r.get("phone"):
                action_controls.append(
                    ft.IconButton(
                        icon="chat",
                        icon_color=EMERALD,
                        on_click=lambda e, item=r: page.run_task(
                            open_whatsapp_direct,
                            page,
                            item["phone"],
                            f"Hello {item['secretary']}, {item['society_name']} onboarding ({item['plan']}) status: {item['status']}.",
                            show_toast,
                        ),
                    )
                )

            req_cards.append(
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
                                    ft.Text(r["society_name"], size=13, weight=ft.FontWeight.BOLD, color=NAVY, expand=True),
                                    status_badge(st),
                                ],
                            ),
                            ft.Text(f"Contact: {r['secretary']} • {r['city']} • {r['flats']} Flats", size=10, color=TEXT_MUTED),
                            ft.Text(f"Plan: {r['plan']} • Amount: ₹{r['amount']:,}", size=11, weight=ft.FontWeight.BOLD, color=NAVY),
                            ft.Row(spacing=6, controls=action_controls),
                        ],
                    ),
                )
            )

        return ft.Column(
            spacing=10,
            controls=[
                ft.Text("Super Admin Onboarding Requests", size=15, weight=ft.FontWeight.W_900, color=NAVY),
                ft.Text("Accept request -> complete payment -> society portal opens automatically.", size=11, color=TEXT_MUTED),
                *(req_cards if req_cards else [ft.Text("No onboarding requests yet.", size=11, color=TEXT_MUTED)]),
            ],
        )

    def render_root():
        """Render active view with smooth fade animation."""
        page.clean()
        if app_state["view"] == "cover":
            anim_body = ft.Container(
                expand=True,
                opacity=0,
                animate_opacity=ft.Animation(240, ft.AnimationCurve.EASE_OUT),
                content=build_cover_view(),
            )
            page.add(anim_body)
            page.update()

            async def _fade_cover():
                await asyncio.sleep(0.02)
                anim_body.opacity = 1
                page.update()

            page.run_task(_fade_cover)
            return

        view_map = {
            "portal": build_portal_view,
            "onboarding": build_onboarding_view,
            "plans": build_plans_view,
            "super_queue": build_super_queue_view,
        }
        active_builder = view_map.get(app_state["view"], build_portal_view)

        anim_body = ft.Container(
            expand=True,
            padding=12,
            opacity=0,
            offset=ft.Offset(0, 0.02),
            animate_opacity=ft.Animation(220, ft.AnimationCurve.EASE_OUT),
            animate_offset=ft.Animation(220, ft.AnimationCurve.EASE_OUT),
            content=ft.Column(scroll=ft.ScrollMode.AUTO, controls=[active_builder()]),
        )

        page.add(ft.Column(expand=True, spacing=0, controls=[build_top_bar(), anim_body]))
        page.update()

        async def _fade():
            await asyncio.sleep(0.02)
            anim_body.opacity = 1
            anim_body.offset = ft.Offset(0, 0)
            page.update()

        page.run_task(_fade)

    render_root()


if __name__ == "__main__":
    ft.app(target=main)
