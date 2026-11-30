
import streamlit as st
import json
import re
import uuid
from pathlib import Path

# -------------------------------
# PAGE CONFIGURATION
# -------------------------------

st.set_page_config(
    page_title="Contact Book App",
    page_icon="📒",
    layout="wide"
)

FILE_PATH = Path(__file__).parent / "contacts.json"


# -------------------------------
# JSON STORAGE FUNCTIONS
# -------------------------------

def load_contacts():
    if not FILE_PATH.exists():
        save_contacts([])
        return []

    try:
        with open(FILE_PATH, "r", encoding="utf-8") as file:
            data = json.load(file)

        if not isinstance(data, list):
            raise ValueError("Invalid contacts data format.")

        return data

    except (json.JSONDecodeError, ValueError):
        st.error("Contact file is invalid. Please check contacts.json.")
        return []


def save_contacts(contacts):
    # Write to a temporary file first
    temp_path = FILE_PATH.with_suffix(".tmp")

    with open(temp_path, "w", encoding="utf-8") as file:
        json.dump(contacts, file, indent=4, ensure_ascii=False)

    # Replace the old file safely
    temp_path.replace(FILE_PATH)


# -------------------------------
# VALIDATION FUNCTIONS
# -------------------------------

def validate_contact(name, phone, email):

    if not name.strip():
        return "Name is required."

    if not phone.strip():
        return "Phone number is required."

    if not re.fullmatch(r"\+?[0-9\s()\-]{7,20}", phone.strip()):
        return "Enter a valid phone number."

    digit_count = len(re.sub(r"\D", "", phone))

    if not 7 <= digit_count <= 15:
        return "Phone number must contain 7 to 15 digits."

    if email.strip():
        email_pattern = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"

        if not re.fullmatch(email_pattern, email.strip()):
            return "Enter a valid email address."

    return None


def phone_exists(phone, contacts, exclude_id=None):
    new_phone = re.sub(r"\D", "", phone)

    for contact in contacts:
        if contact["id"] == exclude_id:
            continue

        old_phone = re.sub(r"\D", "", contact["phone"])

        if new_phone == old_phone:
            return True

    return False


# -------------------------------
# APPLICATION HEADER
# -------------------------------

st.title("📒 Contact Book App")
st.write("Manage your contacts easily in one place.")

contacts = load_contacts()

# Sidebar navigation
st.sidebar.title("Navigation")

menu = st.sidebar.radio(
    "Choose an option",
    [
        "Dashboard",
        "Add Contact",
        "View Contacts",
        "Edit Contact",
        "Delete Contact"
    ]
)

st.sidebar.divider()
st.sidebar.info("Contact Book Management System")


# -------------------------------
# DASHBOARD
# -------------------------------

if menu == "Dashboard":

    st.subheader("Dashboard")

    col1, col2 = st.columns(2)

    with col1:
        st.metric("Total Contacts", len(contacts))

    with col2:
        st.metric(
            "Contacts with Email",
            sum(1 for c in contacts if c["email"])
        )

    st.divider()

    st.subheader("Recent Contacts")

    if contacts:
        recent = sorted(
            contacts,
            key=lambda x: x["name"].lower()
        )

        for contact in recent[:5]:
            with st.container(border=True):
                st.write(f"**{contact['name']}**")
                st.write(f"📞 {contact['phone']}")
                st.write(f"📧 {contact['email'] or 'Not provided'}")
    else:
        st.info("No contacts available. Add your first contact!")


# -------------------------------
# ADD CONTACT
# -------------------------------

elif menu == "Add Contact":

    st.subheader("➕ Add New Contact")

    with st.form("add_contact_form"):

        name = st.text_input("Full Name")

        phone = st.text_input("Phone Number")

        email = st.text_input("Email Address")

        address = st.text_area("Address")

        submitted = st.form_submit_button(
            "Save Contact",
            use_container_width=True
        )

        if submitted:

            error = validate_contact(name, phone, email)

            if error:
                st.error(error)

            elif phone_exists(phone, contacts):
                st.error("This phone number already exists.")

            else:
                new_contact = {
                    "id": str(uuid.uuid4()),
                    "name": name.strip(),
                    "phone": phone.strip(),
                    "email": email.strip(),
                    "address": address.strip()
                }

                contacts.append(new_contact)
                save_contacts(contacts)

                st.success("Contact added successfully!")
                st.rerun()


# -------------------------------
# VIEW AND SEARCH CONTACTS
# -------------------------------

elif menu == "View Contacts":

    st.subheader("📋 All Contacts")

    search = st.text_input(
        "🔍 Search by name or phone number",
        placeholder="Enter name or phone number..."
    )

    filtered_contacts = [
        contact for contact in contacts
        if search.lower() in contact["name"].lower()
        or search.lower() in contact["phone"].lower()
    ]

    filtered_contacts.sort(
        key=lambda x: x["name"].lower()
    )

    st.write(f"Found {len(filtered_contacts)} contact(s).")

    if filtered_contacts:

        for contact in filtered_contacts:

            with st.container(border=True):

                col1, col2 = st.columns([3, 1])

                with col1:
                    st.markdown(f"### {contact['name']}")
                    st.write(f"📞 {contact['phone']}")
                    st.write(f"📧 {contact['email'] or 'Not provided'}")
                    st.write(f"📍 {contact['address'] or 'Not provided'}")

                with col2:
                    st.caption("Contact ID")
                    st.code(contact["id"][:8])

    else:
        st.info("No matching contacts found.")


# -------------------------------
# EDIT CONTACT
# -------------------------------

elif menu == "Edit Contact":

    st.subheader("✏️ Edit Contact")

    if contacts:

        contact_ids = [c["id"] for c in contacts]

        selected_id = st.selectbox(
            "Select contact",
            contact_ids,
            format_func=lambda cid: next(
                f"{c['name']} - {c['phone']}"
                for c in contacts if c["id"] == cid
            )
        )

        selected = next(
            c for c in contacts if c["id"] == selected_id
        )

        with st.form("edit_contact_form"):

            name = st.text_input(
                "Full Name",
                value=selected["name"]
            )

            phone = st.text_input(
                "Phone Number",
                value=selected["phone"]
            )

            email = st.text_input(
                "Email Address",
                value=selected["email"]
            )

            address = st.text_area(
                "Address",
                value=selected["address"]
            )

            submitted = st.form_submit_button(
                "Update Contact",
                use_container_width=True
            )

            if submitted:

                error = validate_contact(name, phone, email)

                if error:
                    st.error(error)

                elif phone_exists(phone, contacts, selected_id):
                    st.error("This phone number already exists.")

                else:
                    selected["name"] = name.strip()
                    selected["phone"] = phone.strip()
                    selected["email"] = email.strip()
                    selected["address"] = address.strip()

                    save_contacts(contacts)

                    st.success("Contact updated successfully!")
                    st.rerun()

    else:
        st.info("No contacts available to edit.")


# -------------------------------
# DELETE CONTACT
# -------------------------------

elif menu == "Delete Contact":

    st.subheader("🗑️ Delete Contact")

    if contacts:

        contact_ids = [c["id"] for c in contacts]

        selected_id = st.selectbox(
            "Select contact to delete",
            contact_ids,
            format_func=lambda cid: next(
                f"{c['name']} - {c['phone']}"
                for c in contacts if c["id"] == cid
            )
        )

        selected = next(
            c for c in contacts if c["id"] == selected_id
        )

        st.warning(
            f"You selected: {selected['name']} ({selected['phone']})"
        )

        confirm = st.checkbox(
            "I confirm that I want to delete this contact."
        )

        if st.button(
            "Delete Contact",
            type="primary",
            disabled=not confirm
        ):

            updated_contacts = [
                c for c in contacts
                if c["id"] != selected_id
            ]

            save_contacts(updated_contacts)

            st.success("Contact deleted successfully!")
            st.rerun()

    else:
        st.info("No contacts available to delete.")


# -------------------------------
# FOOTER
# -------------------------------

st.divider()

st.caption("Contact Book App | Built using Python and Streamlit")
