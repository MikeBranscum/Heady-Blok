import smtplib
from datetime import datetime
from email.message import EmailMessage
import gspread
import streamlit as st

st.set_page_config(
    page_title="Heady Blok | Custom Order Request",
    page_icon="🪵",
    layout="centered",
)

SHEET_HEADERS = [
    "Timestamp",
    "Status",
    "Name",
    "Email",
    "Instagram",
    "Preferred Contact",
    "10mm Slots",
    "14mm Slots",
    "18mm Slots",
    "Total Slots",
    "Wood Species",
    "Finish",
    "Add-Ons",
    "Notes",
    "Reference Photo",
]

# --- HEADER ---
st.title("🪵 Heady Blok")
st.subheader("Custom Handmade Wood Banger & Slurper Displays")
st.write(
    "Fill out the form below to request a custom-built display. "
    "Once submitted, I'll review your specs and reach out with a quote and turnaround time."
)
st.divider()


def send_order_email(order_data: dict, uploaded_file=None) -> tuple[bool, str]:
    """Sends the submitted order details via Gmail SMTP using Streamlit secrets."""
    try:
        sender_email = st.secrets["email"]["sender_email"]
        sender_password = st.secrets["email"]["sender_app_password"]
        receiver_email = st.secrets["email"]["receiver_email"]
    except KeyError:
        return (
            False,
            "Email secrets are missing. Add [email] credentials in Streamlit Settings -> Secrets.",
        )

    msg = EmailMessage()
    msg["Subject"] = f"New Heady Blok Order Request — {order_data['name']}"
    msg["From"] = sender_email
    msg["To"] = receiver_email
    msg["Reply-To"] = order_data["email"]

    addons_text = ", ".join(order_data["addons"]) if order_data["addons"] else "None"

    body = f"""NEW CUSTOM ORDER REQUEST — HEADY BLOK
Submitted: {order_data['timestamp']}
==================================================

CUSTOMER DETAILS
- Name: {order_data['name']}
- Email: {order_data['email']}
- Instagram: {order_data['instagram'] or 'Not provided'}
- Preferred Contact: {order_data['contact_method']}

DISPLAY SPECIFICATIONS
- 10mm Slots: {order_data['slots_10mm']}
- 14mm Slots: {order_data['slots_14mm']}
- 18mm Slots: {order_data['slots_18mm']}
- Total Slots: {order_data['total_slots']}
- Wood Species: {order_data['wood_species']}
- Finish / Sheen: {order_data['finish']}
- Add-Ons: {addons_text}

NOTES & SPECIAL REQUESTS
{order_data['notes'] or 'None provided.'}
==================================================
"""
    msg.set_content(body)

    if uploaded_file is not None:
        file_bytes = uploaded_file.getvalue()
        mime_type = uploaded_file.type or "application/octet-stream"
        maintype, subtype = mime_type.split("/", 1)
        msg.add_attachment(
            file_bytes,
            maintype=maintype,
            subtype=subtype,
            filename=uploaded_file.name,
        )

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(sender_email, sender_password)
            server.send_message(msg)
        return True, "Email sent."
    except Exception as e:
        return False, f"Email failed: {e}"


def append_order_to_sheet(order_data: dict, uploaded_file=None) -> tuple[bool, str]:
    """Appends the submitted order as a new row in Google Sheets via a service account."""
    try:
        creds_dict = dict(st.secrets["gcp_service_account"])
        spreadsheet_url = st.secrets["gsheets"]["spreadsheet_url"]
    except KeyError:
        return (
            False,
            "Google Sheets secrets are missing. Add [gsheets] and [gcp_service_account] in Streamlit Settings -> Secrets.",
        )

    try:
        gc = gspread.service_account_from_dict(creds_dict)
        spreadsheet = gc.open_by_url(spreadsheet_url)
        worksheet = spreadsheet.sheet1

        # Auto-create header row if the sheet is blank
        if not worksheet.row_values(1):
            worksheet.append_row(SHEET_HEADERS, value_input_option="USER_ENTERED")

        addons_text = ", ".join(order_data["addons"]) if order_data["addons"] else "None"
        photo_status = (
            f"Attached in email ({uploaded_file.name})"
            if uploaded_file is not None
            else "None"
        )

        row = [
            order_data["timestamp"],
            "New Request",
            order_data["name"],
            order_data["email"],
            order_data["instagram"] or "",
            order_data["contact_method"],
            order_data["slots_10mm"],
            order_data["slots_14mm"],
            order_data["slots_18mm"],
            order_data["total_slots"],
            order_data["wood_species"],
            order_data["finish"],
            addons_text,
            order_data["notes"] or "",
            photo_status,
        ]

        worksheet.append_row(row, value_input_option="USER_ENTERED")
        return True, "Logged to Google Sheets."
    except Exception as e:
        return False, f"Google Sheets sync failed: {e}"


# --- ORDER FORM ---
with st.form("heady_blok_order_form", clear_on_submit=False):
    st.markdown("### 1. Contact Info")
    col1, col2 = st.columns(2)
    with col1:
        name = st.text_input("Full Name *", placeholder="Jane Doe")
        instagram = st.text_input("Instagram Handle", placeholder="@yourhandle")
    with col2:
        email = st.text_input("Email Address *", placeholder="you@example.com")
        contact_method = st.selectbox(
            "Preferred Contact Method",
            ["Instagram DM", "Email"],
        )

    st.markdown("### 2. Display Specifications")
    st.caption("Select how many slots of each joint size you want on your block.")
    s1, s2, s3 = st.columns(3)
    with s1:
        slots_10mm = st.number_input("10mm Slots", min_value=0, max_value=20, value=2, step=1)
    with s2:
        slots_14mm = st.number_input("14mm Slots", min_value=0, max_value=20, value=2, step=1)
    with s3:
        slots_18mm = st.number_input("18mm Slots", min_value=0, max_value=20, value=0, step=1)

    w1, w2 = st.columns(2)
    with w1:
        wood_species = st.selectbox(
            "Wood Species",
            [
                "Black Walnut",
                "Hard Maple",
                "Cherry",
                "White Oak",
                "Purpleheart",
                "Padauk",
                "Exotic / Builder's Choice",
                "Other (specify in notes)",
            ],
        )
    with w2:
        finish = st.selectbox(
            "Finish / Sheen",
            [
                "Natural Oil (Matte)",
                "Satin Clear Coat",
                "High Gloss",
                "Charred / Burnt Grain",
                "Builder's Recommendation",
            ],
        )

    addons = st.multiselect(
        "Optional Add-Ons",
        [
            "Marble / Terp Pearl Tray",
            "Carb Cap Slot",
            "Dab Tool Holder",
            "Iso / Q-Tip Station Cutout",
            "Cork / Felt Non-Slip Base",
        ],
    )

    st.markdown("### 3. Custom Details")
    notes = st.text_area(
        "Layout Ideas, Dimensions, or Special Requests",
        placeholder="e.g., Space for XL towers/slurpers, specific row layout, color matching to a rig...",
        height=110,
    )
    reference_image = st.file_uploader(
        "Upload a Reference Photo (Optional)",
        type=["png", "jpg", "jpeg", "webp"],
        help="Optional: Attach a photo of your glass, layout sketch, or inspo pic.",
    )

    submitted = st.form_submit_button("Submit Custom Order Request", use_container_width=True)

# --- FORM VALIDATION & SUBMISSION ---
if submitted:
    total_slots = slots_10mm + slots_14mm + slots_18mm

    if not name.strip() or not email.strip():
        st.error("Please enter your **Full Name** and **Email Address**.")
    elif "@" not in email or "." not in email:
        st.error("Please enter a valid email address.")
    elif total_slots == 0:
        st.error("Please select at least one joint slot (10mm, 14mm, or 18mm).")
    else:
        order_data = {
            "timestamp": datetime.now().strftime("%Y-%m-%d %I:%M %p"),
            "name": name.strip(),
            "email": email.strip(),
            "instagram": instagram.strip(),
            "contact_method": contact_method,
            "slots_10mm": slots_10mm,
            "slots_14mm": slots_14mm,
            "slots_18mm": slots_18mm,
            "total_slots": total_slots,
            "wood_species": wood_species,
            "finish": finish,
            "addons": addons,
            "notes": notes.strip(),
        }

        with st.spinner("Submitting your Heady Blok request..."):
            email_ok, email_msg = send_order_email(order_data, reference_image)
            sheet_ok, sheet_msg = append_order_to_sheet(order_data, reference_image)

        if email_ok and sheet_ok:
            st.success(
                f"Thanks, {order_data['name']}! Your Heady Blok request has been received. "
                f"I'll follow up via {order_data['contact_method']} shortly."
            )
            with st.expander("View Your Order Summary"):
                st.write(f"**Slots:** {slots_10mm}x 10mm | {slots_14mm}x 14mm | {slots_18mm}x 18mm")
                st.write(f"**Wood:** {wood_species} ({finish})")
                st.write(f"**Add-Ons:** {', '.join(addons) if addons else 'None'}")
                if notes.strip():
                    st.write(f"**Notes:** {notes.strip()}")
        elif email_ok or sheet_ok:
            st.warning(
                "Your request was partially processed, but one sync destination had an issue:"
            )
            if not email_ok:
                st.error(email_msg)
            if not sheet_ok:
                st.error(sheet_msg)
        else:
            st.error("Could not submit your request. Please check the app configuration:")
            st.error(email_msg)
            st.error(sheet_msg)
