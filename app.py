import streamlit as st
from PIL import Image
import openai
import os
import base64

# Page Configuration
st.set_page_config(
    page_title="Dating Profile Scam Scanner",
    page_icon="🛡️",
    layout="centered"
)

# App Header
st.title("🛡️ Dating Profile Scam Scanner")
st.markdown("Upload a screenshot of any dating profile to scan for fake images, catfishing red flags, and off-platform scam triggers.")

# File Uploader
uploaded_file = st.file_uploader("Upload Profile Screenshot", type=["png", "jpg", "jpeg"])

# Helper function to encode image to base64
def encode_image(uploaded_file):
    return base64.b64encode(uploaded_file.getvalue()).decode('utf-8')

if uploaded_file is not None:
    # Display the uploaded image
    image = Image.open(uploaded_file)
    st.image(image, caption="Uploaded Profile", use_container_width=True)
    
    # Trigger Analysis
    if st.button("🔍 Scan Profile Now"):
        # Ensure API Key is available
        api_key = os.getenv("OPENAI_API_KEY") or st.text_input("Enter OpenAI API Key:", type="password")
        
        if not api_key:
            st.warning("Please provide an OpenAI API key to run the scan.")
        else:
            with st.spinner("Analyzing text, visual artifacts, and scam indicators..."):
                try:
                    client = openai.OpenAI(api_key=api_key)
                    base64_image = encode_image(uploaded_file)
                    
                    # Forensic Analysis Prompt
                    system_prompt = """
                    You are a top-tier fraud analyst and romance scam investigator. 
                    Analyze the provided dating profile screenshot and return a structured report formatted in Markdown:

                    ### 📊 Scam Risk Score
                    * **Risk Rating:** [Score from 0% to 100%]
                    * **Risk Level:** [LOW RISK / MEDIUM RISK / HIGH RISK]

                    ### 🚩 Red Flags & Scam Indicators
                    * **Text Flags:** (e.g., asking to move to WhatsApp/Telegram, hidden numbers, stock bio scripts, investment/crypto mentions).
                    * **Visual Flags:** (e.g., heavy filtering, Midjourney/AI artifacts, stolen influencer imagery tropes, mismatched lifestyle flexes).

                    ### 🟢 Legitimacy Signals
                    * List any elements that favor authenticity (e.g., profile verification badges, organic/candid photos, specific regional context).

                    ### 🛡️ Tactical Action Plan
                    * Provide 2-3 immediate, clear steps the user should take right now.
                    """

                    response = client.chat.completions.create(
                        model="gpt-4o-mini",
                        messages=[
                            {
                                "role": "user",
                                "content": [
                                    {"type": "text", "text": system_prompt},
                                    {
                                        "type": "image_url",
                                        "image_url": {
                                            "url": f"data:image/jpeg;base64,{base64_image}"
                                        }
                                    }
                                ]
                            }
                        ],
                        max_tokens=700
                    )

                    st.success("Scan Complete!")
                    st.markdown("---")
                    st.markdown(response.choices[0].message.content)

                except Exception as e:
                    st.error(f"Scan failed: {str(e)}")
