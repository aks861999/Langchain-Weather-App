import os
from dotenv import load_dotenv
import requests
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Dict, Any

# Load environment variables
load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
WEATHER_API_KEY = os.getenv("WEATHER_API_KEY")

if not GEMINI_API_KEY:
    raise RuntimeError("Missing GEMINI_API_KEY")

if not WEATHER_API_KEY:
    raise RuntimeError("Missing WEATHER_API_KEY")

# LangChain imports
from langchain import hub
from langchain_core.tools import tool
from langchain_core.rate_limiters import InMemoryRateLimiter
from langchain_community.tools import DuckDuckGoSearchRun
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.agents import create_react_agent, AgentExecutor

# Initialize FastAPI app
app = FastAPI(title="Weather Agent API", version="1.0.0")

# Initialize rate limiter
rate_limiter = InMemoryRateLimiter(requests_per_second=1)

# Initialize search tool
search_tool = DuckDuckGoSearchRun()

@tool
def get_weather_data(city: str) -> str:
    """
    This function fetches the current weather data for a given city
    """
    url = f'https://api.weatherstack.com/current?access_key={WEATHER_API_KEY}&query={city}'
    response = requests.get(url)
    return str(response.json())

# Configure Gemini LLM
llm = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash",
    google_api_key=GEMINI_API_KEY,
    temperature=0.0,
    max_retries=2,
    rate_limiter=rate_limiter,
)

# Create agent
prompt = hub.pull("hwchase17/react")
agent = create_react_agent(
    llm=llm,
    tools=[search_tool, get_weather_data],
    prompt=prompt,
)

agent_executor = AgentExecutor(
    agent=agent,
    tools=[search_tool, get_weather_data],
    verbose=False,
    return_intermediate_steps=False
)

# Request/Response models
class WeatherRequest(BaseModel):
    state: str

class WeatherResponse(BaseModel):
    answer: str
    success: bool
    error: str = None

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

@app.post("/weather", response_model=WeatherResponse)
async def get_weather(request: WeatherRequest):
    try:
        response = agent_executor.invoke({
            "input": f"Find the capital of {request.state} and then get the current weather in that city."
        })
        
        return WeatherResponse(
            answer=response["output"],
            success=True
        )
    except Exception as e:
        return WeatherResponse(
            answer="",
            success=False,
            error=str(e)
        )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)