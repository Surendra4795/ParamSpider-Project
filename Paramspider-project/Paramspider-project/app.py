import streamlit as st
import subprocess
import sys
from pathlib import Path
import shutil

# ---------------- PATHS ----------------
BASE_DIR = Path(__file__).parent.resolve()
PARAMSPIDER_DIR = BASE_DIR / "ParamSpider"
PARAM_RESULTS_DIR = PARAMSPIDER_DIR / "results"
APP_RESULTS_DIR = BASE_DIR / "results"

APP_RESULTS_DIR.mkdir(exist_ok=True)

# ---------------- PAGE CONFIG ----------------
st.set_page_config(page_title="ParamSpider GUI", layout="centered")

# ---------------- CUSTOM CSS ----------------
st.markdown("""
<style>
body {
    background: linear-gradient(135deg, #0f2027, #203a43, #2c5364);
    color: white;
}

.stApp {
    background: linear-gradient(135deg, #0f2027, #203a43, #2c5364);
}

h1, h2, h3, label {
    color: #ffffff !important;
}

input {
    background-color: #1f2933 !important;
    color: white !important;
}

.stButton > button {
    background-color: #4CAF50;
    color: white;
    border-radius: 10px;
    height: 3em;
    width: 100%;
    font-size: 16px;
}

.stButton > button:hover {
    background-color: #45a049;
}

.stTextInput > div > div > input {
    background-color: #1f2933;
    color: white;
}
</style>
""", unsafe_allow_html=True)

# ---------------- UI ----------------
st.title("🕷 ParamSpider GUI")
st.caption("ParamSpider is used to discover hidden URL parameters from archived and live sources.")
st.caption("It helps security testers identify potential XSS, SQLi, and parameter-based vulnerabilities.")
st.write("Extract URL parameters using ParamSpider")

domain = st.text_input("Enter target domain (example.com)")
run = st.button("Run ParamSpider")

# ---------------- RUN ----------------
if run and domain:
    st.info("Running ParamSpider...")

    try:
        param_result_file = PARAM_RESULTS_DIR / f"{domain}.txt"
        app_result_file = APP_RESULTS_DIR / f"{domain}.txt"

        if param_result_file.exists():
            param_result_file.unlink()
        if app_result_file.exists():
            app_result_file.unlink()

        command = [
            sys.executable,
            "-m",
            "paramspider.main",
            "-d",
            domain
        ]

        process = subprocess.run(
            command,
            cwd=str(PARAMSPIDER_DIR),
            capture_output=True,
            text=True
        )

        with st.expander("ParamSpider Output"):
            st.code(process.stdout)
            if process.stderr:
                st.error(process.stderr)

        if param_result_file.exists():
            shutil.copy(param_result_file, app_result_file)

            urls = app_result_file.read_text().splitlines()
            urls = [u for u in urls if "?" in u]

            st.success("Scan completed!")
            st.subheader("Extracted URLs")

            if urls:
                st.code("\n".join(urls))

                st.download_button(
                    "Download Results",
                    "\n".join(urls),
                    file_name=f"{domain}_params.txt"
                )
            else:
                st.warning("No parameters found.")

        else:
            st.error("ParamSpider did not generate a results file. Check your internet.")

    except Exception as e:
        st.error(f"Error: {e}")
