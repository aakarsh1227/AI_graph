import os
from dotenv import load_dotenv
from typing import TypedDict
load_dotenv() # This will now look for a .env file
from langgraph.graph import StateGraph, END
from huggingface_hub import InferenceClient
from langchain_community.tools import DuckDuckGoSearchRun

# CORRECT WAY: Get them from environment variables, no hardcoded strings!
hf_token = os.getenv("HUGGINGFACEHUB_API_TOKEN")

# 2. Define State
class AgentState(TypedDict):
    question: str
    category: str
    final_answer: str

# 3. Initialize Tools
search_tool = DuckDuckGoSearchRun()
# Ensure hf_token is used here
client = InferenceClient(api_key=hf_token)

def call_llm(prompt):
    """Helper to call the LLM reliably"""
    response = client.chat.completions.create(
        model="Qwen/Qwen2.5-7B-Instruct", 
        messages=[{"role": "user", "content": prompt}],
        max_tokens=500
    )
    return response.choices[0].message.content

# ... (rest of your nodes: categorize_query, search_web, normal_chat) ...

# 4. Define Nodes
def categorize_query(state: AgentState):
    q = state["question"].lower()
    if any(word in q for word in ["latest", "news", "search", "today"]):
        return {"category": "web_search"}
    return {"category": "general_chat"}

def search_web(state: AgentState):
    try:
        search_result = search_tool.run(state["question"])
        prompt = (
            f"You are a helpful AI Assistant with real-time web access. "
            f"The user asked: {state['question']}. "
            f"Here is the latest data from the web: {search_result}. "
            f"Please provide a concise summary."
        )
        return {"final_answer": call_llm(prompt)}
    except:
        return {"final_answer": "I had trouble searching the web."}

def normal_chat(state: AgentState):
    return {"final_answer": call_llm(state["question"])}

# 5. Build Graph
def route_logic(state: AgentState):
    return "search_web" if state["category"] == "web_search" else "normal_chat"

workflow = StateGraph(AgentState)
workflow.add_node("categorize_query", categorize_query)
workflow.add_node("search_web", search_web)
workflow.add_node("normal_chat", normal_chat)

workflow.set_entry_point("categorize_query")
workflow.add_conditional_edges("categorize_query", route_logic)
workflow.add_edge("search_web", END)
workflow.add_edge("normal_chat", END)

ai_app = workflow.compile()