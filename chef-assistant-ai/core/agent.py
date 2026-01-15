import os
import json
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from core.prompts import CHAT_PROMPT

load_dotenv()

# Inizializzazione con JSON MODE attivato
llm = ChatGroq(
    temperature=0.1, 
    model_name="llama-3.3-70b-versatile", 
    groq_api_key=os.getenv("GROQ_API_KEY"),
    model_kwargs={"response_format": {"type": "json_object"}} # OBBLIGA IL JSON
)

def get_chef_response(user_input, session_history, current_pantry):
    chain = CHAT_PROMPT | llm
    
    try:
        response = chain.invoke({
            "input": str(user_input),
            "history": session_history,
            "pantry_state": json.dumps(current_pantry)
        })
        
        raw_content = response.content.strip()
        
        # Debug nel terminale (così vedi cosa risponde lo chef)
        print(f"--- RAW RESPONSE ---\n{raw_content}\n--------------------")
            
        parsed_json = json.loads(raw_content)
        return parsed_json

    except Exception as e:
        print(f"--- ERRORE TECNICO ---\n{str(e)}\n--------------------")
        return {
            "message": "Scusami, ho avuto un problema tecnico nel comporre il menu. Puoi ripetere l'ultima informazione?", 
            "new_pantry_state": current_pantry,
            "ready_to_propose": False,
            "recipes": []
        }