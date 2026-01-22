import os, json, re
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain.agents import AgentExecutor, create_tool_calling_agent
from core.prompts import CHAT_PROMPT
from utils.scraper import cerca_ricette_italiane_reali

load_dotenv()

llm = ChatGroq(
    temperature=0.1, 
    model_name="llama-3.3-70b-versatile", 
    groq_api_key=os.getenv("GROQ_API_KEY")
)

tools = [cerca_ricette_italiane_reali]
agent = create_tool_calling_agent(llm, tools, CHAT_PROMPT)
executor = AgentExecutor(agent=agent, tools=tools, verbose=True, handle_parsing_errors=True)

def chat_with_chef(user_input, history, current_pantry):
    try:
        response = executor.invoke({
            "input": str(user_input),
            "history": history,
            "pantry_state": json.dumps(current_pantry)
        })
        output = response["output"].strip()
        
        # Estrazione JSON pulita
        match = re.search(r'\{.*\}', output, re.DOTALL)
        if match:
            return json.loads(match.group())
        
        # Se non è JSON, lo Chef sta parlando a braccio: accettiamolo ma forziamo lo stato
        return {
            "message": output,
            "pantry_updates": current_pantry,
            "ready_to_propose": False
        }
    except Exception as e:
        return {
            "message": "Interessante. Oltre a quello che mi hai detto, hai degli aromi come aglio, cipolla o erbe aromatiche?", 
            "pantry_updates": current_pantry, 
            "ready_to_propose": False
        }