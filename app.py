import streamlit as st
import os
import pandas as pd

# ----------------------------
# App Config
# ----------------------------
st.set_page_config(page_title="Role Based File System", layout="wide")

UPLOAD_FOLDER = "uploads"

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

# ----------------------------
# Session State
# ----------------------------
if "role" not in st.session_state:
    st.session_state.role = None

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

# ----------------------------
# Login Section
# ----------------------------
st.title("🔐 Role Based File Management System")

menu = st.sidebar.selectbox("Select Role", ["Employee", "Admin"])

if not st.session_state.logged_in:

    if menu == "Admin":
        st.subheader("Admin Login")

        username = st.text_input("Username")
        password = st.text_input("Password", type="password")

        if st.button("Login"):
            if username == "admin" and password == "1234":
                st.session_state.logged_in = True
                st.session_state.role = "Admin"
                st.success("Admin Logged In Successfully!")
                st.rerun()
            else:
                st.error("Invalid Credentials")

    else:
        if st.button("Continue as Employee"):
            st.session_state.logged_in = True
            st.session_state.role = "Employee"
            st.rerun()

# ----------------------------
# After Login
# ----------------------------
if st.session_state.logged_in:

    st.sidebar.write(f"Logged in as: {st.session_state.role}")

    if st.sidebar.button("Logout"):
        st.session_state.logged_in = False
        st.session_state.role = None
        st.rerun()

    # ----------------------------
    # Upload Section
    # ----------------------------
    st.subheader("📤 Upload File")

    uploaded_file = st.file_uploader(
        "Upload File",
        type=["csv", "xlsx", "txt", "pdf", "png", "jpg", "jpeg"]
    )

    if uploaded_file is not None:
        file_path = os.path.join(UPLOAD_FOLDER, uploaded_file.name)
        with open(file_path, "wb") as f:
            f.write(uploaded_file.getbuffer())
        st.success("File Uploaded Successfully!")

    # ----------------------------
    # Display Files
    # ----------------------------
    st.subheader("📁 Available Files")

    files = os.listdir(UPLOAD_FOLDER)

    if files:
        selected_file = st.selectbox("Select File", files)
        file_path = os.path.join(UPLOAD_FOLDER, selected_file)

        file_ext = selected_file.split(".")[-1]

        # View File
        if file_ext == "csv":
            df = pd.read_csv(file_path)
            st.dataframe(df)

            # Admin Edit
            if st.session_state.role == "Admin":
                st.subheader("✏ Edit CSV")
                edited_df = st.data_editor(df, num_rows="dynamic")

                if st.button("Save Changes"):
                    edited_df.to_csv(file_path, index=False)
                    st.success("File Updated!")

        elif file_ext == "xlsx":
            df = pd.read_excel(file_path)
            st.dataframe(df)

            if st.session_state.role == "Admin":
                st.subheader("✏ Edit Excel")
                edited_df = st.data_editor(df, num_rows="dynamic")

                if st.button("Save Changes"):
                    edited_df.to_excel(file_path, index=False)
                    st.success("Excel Updated!")

        elif file_ext == "txt":
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()

            st.text_area("File Content", content, height=300)

        elif file_ext in ["png", "jpg", "jpeg"]:
            st.image(file_path)

        elif file_ext == "pdf":
            st.write("PDF Preview Not Supported, Download to View")

        # Download
        with open(file_path, "rb") as f:
            st.download_button(
                "⬇ Download File",
                f,
                file_name=selected_file
            )

        # Admin Delete Option
        if st.session_state.role == "Admin":
            if st.button("❌ Delete File"):
                os.remove(file_path)
                st.success("File Deleted!")
                st.rerun()

    else:
        st.info("No files uploaded yet.")
