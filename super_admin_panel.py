import asyncio
import flet as ft

NAVY = "#0F172A"
EMERALD = "#065F46"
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
TEXT_MUTED = "#475569"


def box_border(color: str, width: float = 1):
    """Return a uniform border across all four sides."""
    side = ft.BorderSide(width, color)
    return ft.Border(top=side, bottom=side, left=side, right=side)


def status_pill(text: str):
    """Return a compact status pill."""
    if text in ["Gate Enabled", "Onboarded", "Email OTP Verified", "Active"]:
        bg, fg = MINT_BG, MINT_TEXT
    elif text in ["STANDARD Plan", "New Enquiry", "TRIAL Plan"]:
        bg, fg = BLUE_BG, BLUE_TEXT
    elif text in ["Contacted", "LARGE Plan"]:
        bg, fg = AMBER_BG, AMBER_TEXT
    elif text in ["Sub Expired"]:
        bg, fg = RED_BG, RED_TEXT
    else:
        bg, fg = GRAY_BG, TEXT_MUTED

    return ft.Container(
        bgcolor=bg,
        padding=ft.Padding(10, 4, 10, 4),
        border_radius=20,
        content=ft.Text(text, size=11, weight=ft.FontWeight.BOLD, color=fg),
    )


def render_super_admin_app(page: ft.Page, root_email: str, org_name: str, on_logout):
    """Render Super Admin Control Center with safe mobile status-bar spacing."""
    page.clean()
    page.bgcolor = CANVAS
    page.scroll = None

    state = {
        "tab": "Overview",
        "enq_filter": "All",
        "twofa_remaining": "47m 56s",
        "societies": [
            {
                "id": 1,
                "name": "Florencia Residency CHS Ltd.",
                "city": "Pune",
                "flats": 48,
                "plan": "STANDARD Plan",
                "valid_till": "31 Mar 2027",
                "expired": False,
                "smart_gate_paid": True,
            },
            {
                "id": 2,
                "name": "Emerald Greens Co-op Housing",
                "city": "Bengaluru",
                "flats": 90,
                "plan": "MICRO Plan",
                "valid_till": "31 May 2027",
                "expired": False,
                "smart_gate_paid": False,
            },
            {
                "id": 3,
                "name": "Heritage Heights Towers CHS",
                "city": "Mumbai",
                "flats": 210,
                "plan": "STANDARD Plan",
                "valid_till": "Sub Expired",
                "expired": True,
                "smart_gate_paid": False,
            },
        ],
        "enquiries": [
            {
                "id": 101,
                "society": "Palm Grove Residency CHS",
                "contact": "Deepak Chavan",
                "mobile": "9822011223",
                "city": "Pune",
                "flats": 95,
                "status": "New Enquiry",
                "note": "Migrating from MyGate. Wants UPI QR + Smart Gate.",
            },
            {
                "id": 102,
                "society": "Silver Oak Enclave RWA",
                "contact": "Sunita Nair",
                "mobile": "9811044556",
                "city": "Gurugram",
                "flats": 180,
                "status": "Contacted",
                "note": "Demo requested for Committee on Saturday.",
            },
            {
                "id": 103,
                "society": "Tulsi Vihar Co-op Society",
                "contact": "Kiran Patel",
                "mobile": "9825077889",
                "city": "Surat",
                "flats": 64,
                "status": "Onboarded",
                "note": "Live on 15-Day Free Trial.",
            },
        ],
    }

    def toast(msg: str, is_error: bool = False):
        """Show a floating snackbar toast."""
        sb = ft.SnackBar(
            content=ft.Text(msg, size=11, color=WHITE, weight=ft.FontWeight.W_500),
            bgcolor="#B91C1C" if is_error else EMERALD,
            behavior=ft.SnackBarBehavior.FLOATING,
            margin=10,
        )
        page.overlay.append(sb)
        sb.open = True
        page.update()

    def open_dialog(dlg: ft.AlertDialog):
        """Open an AlertDialog via page overlay."""
        page.overlay.append(dlg)
        dlg.open = True
        page.update()

    def close_dialog(dlg: ft.AlertDialog):
        """Close an open AlertDialog."""
        dlg.open = False
        page.update()

    def paid_gate_count():
        return sum(1 for s in state["societies"] if s["smart_gate_paid"])

    def new_enq_count():
        return sum(1 for e in state["enquiries"] if e["status"] == "New Enquiry")

    # ==========================================
    # LIVE ACTIONS (+ ONBOARD, MANAGE, CONVERT)
    # ==========================================
    def open_onboard_dialog(e, prefill_name="", prefill_city="Surat", prefill_flats="80"):
        tf_sname = ft.TextField(value=prefill_name, label="Society / RWA Name", border_radius=10, text_size=13)
        tf_city = ft.TextField(value=prefill_city, label="City", border_radius=10, text_size=13)
        tf_flats = ft.TextField(value=str(prefill_flats), label="Total Flats", keyboard_type=ft.KeyboardType.NUMBER, border_radius=10, text_size=13)
        dd_plan = ft.Dropdown(
            value="15-Day Free Trial",
            options=[
                ft.dropdown.Option("15-Day Free Trial"),
                ft.dropdown.Option("MICRO Plan"),
                ft.dropdown.Option("STANDARD Plan"),
                ft.dropdown.Option("LARGE Plan"),
            ],
            border_radius=10,
            text_size=13,
        )
        cb_gate = ft.Checkbox(label="Enable Paid Smart Gate Add-On (₹4,500/yr)", value=True)

        def save_onboard(ev):
            sname = (tf_sname.value or "").strip()
            if not sname:
                toast("Enter society / RWA name.", is_error=True)
                return
            try:
                f_cnt = int(tf_flats.value or "60")
            except ValueError:
                f_cnt = 60

            plan_tag = "TRIAL Plan" if "Trial" in (dd_plan.value or "") else (dd_plan.value or "MICRO Plan")
            state["societies"].insert(
                0,
                {
                    "id": len(state["societies"]) + 10,
                    "name": sname,
                    "city": (tf_city.value or "Surat").strip(),
                    "flats": f_cnt,
                    "plan": plan_tag,
                    "valid_till": "17 Dec 2026 (Trial)" if plan_tag == "TRIAL Plan" else "31 Mar 2027",
                    "expired": False,
                    "smart_gate_paid": bool(cb_gate.value),
                },
            )
            close_dialog(dlg)
            toast(f"Onboarded {sname} successfully!")
            state["tab"] = "Societies"
            refresh()

        dlg = ft.AlertDialog(
            title=ft.Text("Onboard New Tenant Society", weight=ft.FontWeight.BOLD, color=NAVY),
            content=ft.Column(tight=True, spacing=10, controls=[tf_sname, tf_city, tf_flats, dd_plan, cb_gate]),
            actions=[
                ft.TextButton("Cancel", on_click=lambda ev: close_dialog(dlg)),
                ft.ElevatedButton("Launch Society", bgcolor=EMERALD, color=WHITE, on_click=save_onboard),
            ],
        )
        open_dialog(dlg)

    def open_manage_society_dialog(soc: dict):
        dd_plan = ft.Dropdown(
            value=soc["plan"] if soc["plan"] in ["MICRO Plan", "STANDARD Plan", "LARGE Plan", "TRIAL Plan"] else "STANDARD Plan",
            options=[
                ft.dropdown.Option("TRIAL Plan"),
                ft.dropdown.Option("MICRO Plan"),
                ft.dropdown.Option("STANDARD Plan"),
                ft.dropdown.Option("LARGE Plan"),
            ],
            border_radius=10,
            text_size=13,
        )
        cb_renew = ft.Checkbox(label="Renew Subscription till 31 Mar 2027", value=not soc["expired"])
        cb_gate = ft.Checkbox(label="Smart Gate Module Paid & Enabled", value=soc["smart_gate_paid"])

        def apply_manage(ev):
            soc["plan"] = dd_plan.value or soc["plan"]
            soc["expired"] = not bool(cb_renew.value)
            soc["valid_till"] = "Sub Expired" if soc["expired"] else "31 Mar 2027"
            soc["smart_gate_paid"] = bool(cb_gate.value)
            close_dialog(dlg)
            toast(f"Updated settings for {soc['name']}!")
            refresh()

        dlg = ft.AlertDialog(
            title=ft.Text(soc["name"], weight=ft.FontWeight.BOLD, color=NAVY),
            content=ft.Column(tight=True, spacing=10, controls=[dd_plan, cb_renew, cb_gate]),
            actions=[
                ft.TextButton("Cancel", on_click=lambda ev: close_dialog(dlg)),
                ft.ElevatedButton("Save Changes", bgcolor=NAVY, color=WHITE, on_click=apply_manage),
            ],
        )
        open_dialog(dlg)

    # ==========================================
    # TAB 1: OVERVIEW (PLATFORM CONTROL CENTER)
    # ==========================================
    def build_overview_tab():
        total_soc = len(state["societies"])
        paid_gate = paid_gate_count()
        new_enq = new_enq_count()

        header_row = ft.Row(
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            controls=[
                ft.Text("Platform Control Center", size=17, weight=ft.FontWeight.BOLD, color=NAVY),
                ft.ElevatedButton("+ Onboard", bgcolor=NAVY, color=WHITE, height=38, on_click=open_onboard_dialog),
            ],
        )

        kpi_top = ft.Row(
            spacing=10,
            controls=[
                ft.Container(
                    expand=True,
                    bgcolor=WHITE,
                    padding=14,
                    border_radius=14,
                    border=box_border(BORDER, 1),
                    content=ft.Column(
                        spacing=4,
                        controls=[
                            ft.Text("Onboarded Societies", size=12, color=TEXT_MUTED),
                            ft.Text(str(total_soc), size=24, weight=ft.FontWeight.BOLD, color=NAVY),
                        ],
                    ),
                ),
                ft.Container(
                    expand=True,
                    bgcolor=WHITE,
                    padding=14,
                    border_radius=14,
                    border=box_border(BORDER, 1),
                    content=ft.Column(
                        spacing=4,
                        controls=[
                            ft.Text("Paid Smart Gate", size=12, color=TEXT_MUTED),
                            ft.Text(f"{paid_gate} / {total_soc}", size=24, weight=ft.FontWeight.BOLD, color=EMERALD),
                        ],
                    ),
                ),
            ],
        )

        enq_banner = ft.Container(
            bgcolor=WHITE,
            padding=14,
            border_radius=14,
            border=box_border(BORDER, 1),
            content=ft.Row(
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                controls=[
                    ft.Text(f"New Landing Page Enquiries: {new_enq}", size=13, weight=ft.FontWeight.BOLD, color=NAVY),
                    ft.TextButton(
                        "Review Enquiries >",
                        on_click=lambda e: (state.update({"tab": "Enquiries"}), refresh()),
                    ),
                ],
            ),
        )

        tiers = [
            ("15-Day Free Trial", "Up to 300 Flats", "Free"),
            ("Micro Society", "1 - 150 Flats", "₹12,000/yr"),
            ("Standard Society", "151 - 350 Flats", "₹24,000/yr"),
            ("Large Township", "351 - 800 Flats", "₹42,000/yr"),
        ]
        tier_rows = [
            ft.Container(
                padding=ft.Padding(0, 8, 0, 8),
                border=ft.Border(bottom=ft.BorderSide(1, BORDER)),
                content=ft.Row(
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    controls=[
                        ft.Column(
                            spacing=1,
                            controls=[
                                ft.Text(t_name, size=13, weight=ft.FontWeight.BOLD, color=NAVY),
                                ft.Text(t_sub, size=11, color=TEXT_MUTED),
                            ],
                        ),
                        ft.Text(t_price, size=13, weight=ft.FontWeight.BOLD, color=EMERALD if t_price == "Free" else NAVY),
                    ],
                ),
            )
            for t_name, t_sub, t_price in tiers
        ]

        pricing_card = ft.Container(
            bgcolor=WHITE,
            padding=16,
            border_radius=14,
            border=box_border(BORDER, 1),
            content=ft.Column(
                spacing=4,
                controls=[
                    ft.Text("SaaS Commercial Pricing Tiers", size=15, weight=ft.FontWeight.BOLD, color=NAVY),
                    *tier_rows,
                ],
            ),
        )

        return ft.Column(spacing=12, controls=[header_row, kpi_top, enq_banner, pricing_card])

    # ==========================================
    # TAB 2: SOCIETIES & SMART GATE CONTROL
    # ==========================================
    def build_societies_tab():
        cards = []
        for s in state["societies"]:
            def toggle_gate_module(ev, item=s):
                item["smart_gate_paid"] = not item["smart_gate_paid"]
                status_txt = "ENABLED (Paid)" if item["smart_gate_paid"] else "LOCKED (Unpaid)"
                toast(f"{item['name']}: Smart Gate {status_txt}")
                refresh()

            gate_box = ft.Container(
                bgcolor=MINT_BG if s["smart_gate_paid"] else GRAY_BG,
                padding=ft.Padding(12, 8, 12, 8),
                border_radius=10,
                content=ft.Text(
                    "Paid Smart Gate: PAID • Module Enabled" if s["smart_gate_paid"] else "Smart Gate: UNPAID • Module Locked",
                    size=12,
                    weight=ft.FontWeight.W_600,
                    color=MINT_TEXT if s["smart_gate_paid"] else TEXT_MUTED,
                ),
            )

            gate_btn = (
                ft.ElevatedButton(
                    content=ft.Text("Gate Enabled ✓", size=12, weight=ft.FontWeight.BOLD, color=WHITE),
                    bgcolor=EMERALD,
                    expand=True,
                    height=40,
                    on_click=toggle_gate_module,
                )
                if s["smart_gate_paid"]
                else ft.ElevatedButton(
                    content=ft.Text("Enable Smart Gate", size=12, weight=ft.FontWeight.BOLD, color=WHITE),
                    bgcolor=NAVY,
                    expand=True,
                    height=40,
                    on_click=toggle_gate_module,
                )
            )

            cards.append(
                ft.Container(
                    bgcolor=WHITE,
                    padding=16,
                    border_radius=14,
                    border=box_border(BORDER, 1),
                    content=ft.Column(
                        spacing=8,
                        controls=[
                            ft.Row(
                                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                                controls=[
                                    ft.Text(s["name"], size=15, weight=ft.FontWeight.BOLD, color=NAVY, expand=True),
                                    status_pill("Sub Expired" if s["expired"] else s["plan"]),
                                ],
                            ),
                            ft.Text(f"{s['city']} • {s['flats']} Flats • Valid till {s['valid_till']}", size=12, color=TEXT_MUTED),
                            gate_box,
                            ft.Row(
                                spacing=10,
                                controls=[
                                    gate_btn,
                                    ft.OutlinedButton(
                                        content=ft.Text("Manage", size=12, weight=ft.FontWeight.BOLD, color=NAVY),
                                        expand=True,
                                        height=40,
                                        on_click=lambda e, item=s: open_manage_society_dialog(item),
                                    ),
                                ],
                            ),
                        ],
                    ),
                )
            )

        return ft.Column(
            spacing=12,
            controls=[
                ft.Row(
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    controls=[
                        ft.Text("Multi-Tenant Societies", size=18, weight=ft.FontWeight.BOLD, color=NAVY),
                        ft.ElevatedButton("+ Onboard", bgcolor=NAVY, color=WHITE, height=38, on_click=open_onboard_dialog),
                    ],
                ),
                *cards,
            ],
        )

    # ==========================================
    # TAB 3: LANDING ENQUIRIES (1-CLICK ONBOARD)
    # ==========================================
    def build_enquiries_tab():
        flt = state["enq_filter"]
        chips = []
        for label in ["All", "New Enquiry", "Contacted", "Onboarded"]:
            active = flt == label
            short_lbl = f"All ({len(state['enquiries'])})" if label == "All" else label.replace(" Enquiry", "")
            chips.append(
                ft.Container(
                    bgcolor=NAVY if active else WHITE,
                    padding=ft.Padding(12, 7, 12, 7),
                    border_radius=20,
                    border=box_border(NAVY if active else BORDER, 1),
                    on_click=lambda e, l=label: (state.update({"enq_filter": l}), refresh()),
                    content=ft.Text(short_lbl, size=12, weight=ft.FontWeight.W_600, color=WHITE if active else NAVY),
                )
            )

        filtered = [x for x in state["enquiries"] if flt == "All" or x["status"] == flt]
        cards = []
        for enq in filtered:
            def whatsapp_lead(ev, item=enq):
                item["status"] = "Contacted" if item["status"] == "New Enquiry" else item["status"]
                msg = f"Hello {item['contact']}, Greetings from PARISAR® Housing Society ERP (GLOBALDSIO). Let's schedule your demo for {item['society']}."
                page.set_clipboard(msg)
                toast(f"WhatsApp intro copied for {item['contact']} ({item['mobile']})!")
                refresh()

            def convert_lead(ev, item=enq):
                item["status"] = "Onboarded"
                open_onboard_dialog(ev, item["society"], item["city"], str(item["flats"]))

            cards.append(
                ft.Container(
                    bgcolor=WHITE,
                    padding=16,
                    border_radius=14,
                    border=box_border(BORDER, 1),
                    content=ft.Column(
                        spacing=8,
                        controls=[
                            ft.Row(
                                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                                controls=[
                                    ft.Text(enq["society"], size=15, weight=ft.FontWeight.BOLD, color=NAVY, expand=True),
                                    status_pill(enq["status"]),
                                ],
                            ),
                            ft.Text(f"{enq['contact']} • {enq['mobile']} • {enq['city']} • {enq['flats']} Flats", size=12, color=TEXT_MUTED),
                            ft.Text(enq["note"], size=12, color=NAVY),
                            ft.Row(
                                spacing=10,
                                controls=[
                                    ft.ElevatedButton(
                                        content=ft.Text("WhatsApp", size=12, weight=ft.FontWeight.BOLD, color=WHITE),
                                        bgcolor=EMERALD,
                                        expand=True,
                                        height=40,
                                        on_click=whatsapp_lead,
                                    ),
                                    ft.ElevatedButton(
                                        content=ft.Text("Convert to Onboard", size=12, weight=ft.FontWeight.BOLD, color=WHITE),
                                        bgcolor=NAVY,
                                        expand=True,
                                        height=40,
                                        on_click=convert_lead,
                                    ),
                                ],
                            ),
                        ],
                    ),
                )
            )

        return ft.Column(
            spacing=12,
            controls=[
                ft.Text(f"Landing Page Enquiries ({len(state['enquiries'])})", size=18, weight=ft.FontWeight.BOLD, color=NAVY),
                ft.Row(spacing=6, scroll=ft.ScrollMode.AUTO, controls=chips),
                *cards,
            ],
        )

    # ==========================================
    # TAB 4: SECURITY & SAAS PRICING TIERS
    # ==========================================
    def build_security_tab():
        def reset_2fa(e):
            state["twofa_remaining"] = "7h 59m"
            toast("New 8-Hour Email OTP 2FA window verified!")
            refresh()

        sec_card = ft.Container(
            bgcolor=WHITE,
            padding=16,
            border_radius=14,
            border=box_border(BORDER, 1),
            content=ft.Column(
                spacing=8,
                controls=[
                    ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        controls=[
                            ft.Text("2FA Session Security", size=16, weight=ft.FontWeight.BOLD, color=NAVY),
                            status_pill("Email OTP Verified"),
                        ],
                    ),
                    ft.Text(f"Account: {root_email} • Platform Root", size=13, color=NAVY),
                    ft.Text(f"Active 8-Hour Security Window • Remaining: {state['twofa_remaining']}", size=12, color=TEXT_MUTED),
                    ft.Row(
                        spacing=10,
                        controls=[
                            ft.OutlinedButton("Refresh 2FA Window", expand=True, height=42, on_click=reset_2fa),
                            ft.ElevatedButton(
                                "Lock & Sign Out",
                                bgcolor="#B91C1C",
                                color=WHITE,
                                expand=True,
                                height=42,
                                on_click=lambda e: on_logout(),
                            ),
                        ],
                    ),
                ],
            ),
        )

        pricing_list = [
            ("1. Smart Gate Add-On", "₹4,500/yr per society (4-Digit PIN & Guard App)"),
            ("2. Micro (1-150 Flats)", "₹12,000/yr + ₹3,500 one-time onboarding"),
            ("3. Standard (151-350 Flats)", "₹24,000/yr + ₹6,000 one-time onboarding"),
            ("4. Large Township (351-800 Flats)", "₹42,000/yr + ₹10,000 one-time onboarding"),
        ]
        p_rows = [
            ft.Container(
                padding=ft.Padding(0, 8, 0, 8),
                border=ft.Border(bottom=ft.BorderSide(1, BORDER)),
                content=ft.Column(
                    spacing=2,
                    controls=[
                        ft.Text(t, size=14, weight=ft.FontWeight.BOLD, color=NAVY),
                        ft.Text(d, size=12, color=TEXT_MUTED),
                    ],
                ),
            )
            for t, d in pricing_list
        ]

        tiers_card = ft.Container(
            bgcolor=WHITE,
            padding=16,
            border_radius=14,
            border=box_border(BORDER, 1),
            content=ft.Column(
                spacing=4,
                controls=[
                    ft.Text("Add-On & Commercial Pricing", size=16, weight=ft.FontWeight.BOLD, color=NAVY),
                    *p_rows,
                ],
            ),
        )

        return ft.Column(spacing=14, controls=[ft.Text("Platform Security & SaaS Tiers", size=18, weight=ft.FontWeight.BOLD, color=NAVY), sec_card, tiers_card])

    # ==========================================
    # MAIN RENDER LOOP (TOP BAR + 4 BOTTOM TABS)
    # ==========================================
    def refresh():
        page.clean()

        top_bar = ft.Container(
            bgcolor=WHITE,
            padding=ft.Padding(14, 38, 14, 10),
            border=ft.Border(bottom=ft.BorderSide(1, BORDER)),
            content=ft.Row(
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                controls=[
                    ft.Column(
                        spacing=1,
                        controls=[
                            ft.Text("PARISAR®", size=18, weight=ft.FontWeight.W_900, color=NAVY),
                            ft.Text(org_name, size=10, color=TEXT_MUTED),
                        ],
                    ),
                    ft.Row(
                        spacing=8,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        controls=[
                            ft.Container(
                                bgcolor=MINT_BG,
                                padding=ft.Padding(10, 5, 10, 5),
                                border_radius=20,
                                on_click=lambda e: (state.update({"tab": "Security"}), refresh()),
                                content=ft.Text(
                                    f"2FA: {state['twofa_remaining'].split()[0]}",
                                    size=10,
                                    weight=ft.FontWeight.BOLD,
                                    color=MINT_TEXT,
                                ),
                            ),
                            ft.Container(
                                width=34,
                                height=34,
                                bgcolor=NAVY,
                                border_radius=17,
                                alignment=ft.Alignment(0, 0),
                                on_click=lambda e: (state.update({"tab": "Security"}), refresh()),
                                content=ft.Text("SA", size=11, weight=ft.FontWeight.BOLD, color=WHITE),
                            ),
                        ],
                    ),
                ],
            ),
        )

        tab_map = {
            "Overview": build_overview_tab,
            "Societies": build_societies_tab,
            "Enquiries": build_enquiries_tab,
            "Security": build_security_tab,
        }

        body_anim = ft.Container(
            expand=True,
            padding=14,
            opacity=0,
            offset=ft.Offset(0, 0.02),
            animate_opacity=ft.Animation(220, ft.AnimationCurve.EASE_OUT),
            animate_offset=ft.Animation(220, ft.AnimationCurve.EASE_OUT),
            content=ft.Column(scroll=ft.ScrollMode.AUTO, controls=[tab_map[state["tab"]]()]),
        )

        nav_items = [
            ("Overview", "Overview", "dashboard"),
            ("Societies", f"Societies ({len(state['societies'])})", "apartment"),
            ("Enquiries", f"Enquiries ({len(state['enquiries'])})", "question_answer"),
            ("Security", "Security", "verified_user"),
        ]
        nav_controls = []
        for key, label, icon_name in nav_items:
            active = state["tab"] == key
            nav_controls.append(
                ft.Container(
                    expand=True,
                    padding=ft.Padding(0, 8, 0, 8),
                    on_click=lambda e, k=key: (state.update({"tab": k}), refresh()),
                    content=ft.Column(
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        spacing=3,
                        controls=[
                            ft.Icon(name=icon_name, size=20, color=NAVY if active else TEXT_MUTED),
                            ft.Text(
                                label,
                                size=10,
                                weight=ft.FontWeight.BOLD if active else ft.FontWeight.W_500,
                                color=NAVY if active else TEXT_MUTED,
                            ),
                        ],
                    ),
                )
            )

        bottom_nav = ft.Container(
            bgcolor=WHITE,
            border=ft.Border(top=ft.BorderSide(1, BORDER)),
            content=ft.Row(controls=nav_controls),
        )

        page.add(ft.Column(expand=True, spacing=0, controls=[top_bar, body_anim, bottom_nav]))
        page.update()

        async def _fade():
            await asyncio.sleep(0.02)
            body_anim.opacity = 1
            body_anim.offset = ft.Offset(0, 0)
            page.update()

        page.run_task(_fade)

    refresh()
