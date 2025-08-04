import streamlit as st
import requests
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000")

st.set_page_config(
    page_title="Weather Agent",
    page_icon="🌤️",
    layout="wide"
)

st.title("🌤️ LangChain Weather Agent")
st.markdown("Enter any state name to find its capital and current weather!")

# Create input form
with st.form("weather_form"):
    state = st.text_input(
        "Enter a State or country:", 
        placeholder="e.g., Berlin"
    )
    submitted = st.form_submit_button("Get Weather")

if submitted and state:
    with st.spinner("Finding capital and fetching weather data..."):
        try:
            # Make request to backend
            response = requests.post(
                f"{BACKEND_URL}/weather",
                json={"state": state},
                timeout=30
            )
            
            if response.status_code == 200:
                data = response.json()
                
                if data["success"]:
                    st.success("✅ Weather data retrieved successfully!")
                    
                    # Display the result in a nice format
                    st.markdown("### 📍 Result")
                    st.info(data["answer"])
                    
                else:
                    st.error(f"❌ Error: {data['error']}")
            else:
                st.error(f"❌ Backend error: {response.status_code}")
                
        except requests.exceptions.RequestException as e:
            st.error(f"❌ Connection error: {str(e)}")
        except Exception as e:
            st.error(f"❌ Unexpected error: {str(e)}")

# Sidebar with information
with st.sidebar:
    st.markdown("### ℹ️ About")
    st.markdown("""
    This app uses:
    - **LangChain** for AI agent orchestration
    - **Google Gemini** for language understanding
    - **WeatherStack API** for weather data
    - **DuckDuckGo** for web search
    - **Streamlit** for the frontend
    - **FastAPI** for the backend
    """)
    
    st.markdown("### 🔧 How it works")
    st.markdown("""
    1. Enter a state or country name
    2. The AI agent searches for the state's capital
    3. Gets current weather for that capital city
    4. Returns the combined information
    """)

# Footer
st.markdown("---")
st.markdown("Built with ❤️ by Akash using Streamlit, LangChain, and microservices architecture")