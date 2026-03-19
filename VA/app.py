import streamlit as st
import os
import tempfile
from src.crew import create_crew

st.set_page_config(page_title="PySecure Agent", layout="wide")

st.title("🛡️ Python Vulnerability Auditor & Mentor")
st.markdown("Powered by Google Gemini 1.5 Flash & CrewAI")

api_key = st.sidebar.text_input("Google API Key", type="password")
upload = st.sidebar.file_uploader("Upload Python File", type=["py"])

if st.button("Analyze Code"):
    if not api_key or not upload:
        st.error("Provide API Key and Code File")
        st.stop()

    os.environ["GOOGLE_API_KEY"] = api_key
    
    with st.spinner("Initializing Agents..."):
        try:
            crew = create_crew(api_key)
        except Exception as e:
            st.error(f"Initialization Failed: {e}")
            st.stop()

    with tempfile.TemporaryDirectory() as tmpdir:
        file_path = os.path.join(tmpdir, upload.name)
        with open(file_path, "wb") as f:
            f.write(upload.getvalue())
        
        code_content = upload.getvalue().decode("utf-8")

        with st.spinner("Agents Working (Static + Dynamic Analysis)..."):
            try:
                inputs = {
                    "code_path": tmpdir,
                    "code_content": code_content
                }
                result = crew.kickoff(inputs=inputs)
                st.markdown("### 📑 Security Report")
                st.markdown(result.raw)
                
                with open("security_report.md", "w") as f:
                    f.write(result.raw)
                st.download_button("Download Report", result.raw, "report.md")
            except Exception as e:
                st.error(f"Analysis Failed: {str(e)}")
                st.code(str(e), language="text")