import streamlit as st
from datetime import datetime
import openai
import requests

# ====== CONFIG ======
openai.api_key = st.secrets["OPENAI_API_KEY"]
SERPAPI_KEY = st.secrets["SERPAPI_KEY"]

# ====== STREAMLIT UI ======
st.set_page_config(page_title="AI Sports Prediction Bot", layout="centered")
st.title("⚽ AI Sports Prediction Bot")
st.write("Ask for sports predictions based on global expert analysis and real-time data.")

# ====== INPUT ======
user_query = st.text_input("Enter your sports prediction query:", "Who is likely to win between Barcelona and Real Madrid this weekend?")

# ====== FUNCTION: Search Sports News ======
def search_sports_news(query):
    search_url = "https://serpapi.com/search.json"
    params = {
        "q": query,
        "api_key": SERPAPI_KEY,
        "engine": "google",
        "hl": "en",
        "gl": "us"
    }
    response = requests.get(search_url, params=params)
    results = response.json()
    snippets = []
    for result in results.get("organic_results", [])[:5]:
        snippet = result.get("snippet")
        if snippet:
            snippets.append(snippet)
    return "\n".join(snippets)

# ====== FUNCTION: Generate AI Prediction ======
def generate_prediction(context, question):
    prompt = f"""
You are a world-class sports analyst AI. Based on the following real-time expert commentary and data, analyze the upcoming match and predict the most likely outcome. Justify your prediction.

Context:
{context}

Question: {question}

Answer:
"""
    response = openai.ChatCompletion.create(
        model="gpt-4",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.7,
        max_tokens=500
    )
    return response["choices"][0]["message"]["content"].strip()

# ====== MAIN LOGIC ======
if st.button("Get Prediction"):
    with st.spinner("🔍 Searching for real-time data and expert insights..."):
        try:
            context_data = search_sports_news(user_query)
            if not context_data:
                st.warning("Couldn't retrieve enough data. Try refining your question.")
            else:
                prediction = generate_prediction(context_data, user_query)
                st.success("✅ Prediction Generated")
                st.markdown(prediction)
        except Exception as e:
            st.error(f"❌ Error: {e}")

st.caption("Powered by OpenAI + SerpAPI + Streamlit | v0.1")
