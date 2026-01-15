import streamlit as st
from core.agent import get_chef_response
from langchain_community.chat_message_histories import StreamlitChatMessageHistory

# --- CONFIGURAZIONE PAGINA ---
st.set_page_config(page_title="Chef AI Italiano", layout="wide", page_icon="👨‍🍳")

history = StreamlitChatMessageHistory(key="chat_messages")

if "pantry" not in st.session_state:
    st.session_state.pantry = {"ingredients": [], "preferences": [], "constraints": [], "people_count": 0}
if "current_recipes" not in st.session_state:
    st.session_state.current_recipes = None

# --- SIDEBAR ---
with st.sidebar:
    st.header("🧠 Stato dell'Agente")
    
    p_count = st.session_state.pantry.get("people_count", 0)
    st.metric("👥 Commensali", p_count if p_count > 0 else "Sconosciuto")
    
    st.subheader("🛒 Ingredienti")
    for ing in st.session_state.pantry.get("ingredients", []):
        nome = ing.get("name") or ing.get("nome") or "Ingrediente"
        quantita = ing.get("amount") or ing.get("quantità") or "q.b."
        pref = "⚠️" if ing.get("expiring_soon") else "✅"
        st.write(f"{pref} **{nome}** ({quantita})")

    st.subheader("🚫 Vincoli & Allergie")
    for v in st.session_state.pantry.get("constraints", []):
        st.write(f"- {v}")
    
    st.divider()
    if st.button("🗑️ Reset"):
        history.clear()
        st.session_state.current_recipes = None
        st.session_state.pantry = {"ingredients": [], "preferences": [], "constraints": [], "people_count": 0}
        st.rerun()

# --- MAIN UI ---
st.title("👨‍🍳 Lo Chef Agente Italiano")

for msg in history.messages:
    with st.chat_message(msg.type):
        st.write(msg.content)

# Visualizzazione Ricette (Senza Immagini)
if st.session_state.current_recipes:
    st.divider()
    st.subheader("🍽️ Le mie proposte della tradizione italiana")
    
    cols = st.columns(3)
    recipes_list = st.session_state.current_recipes[:3]
    
    for i, recipe in enumerate(recipes_list):
        with cols[i]:
            if isinstance(recipe, dict):
                nome = recipe.get("nome", "Ricetta Italiana")
                tempo = recipe.get("tempo", "N/A")
                preparazione = recipe.get("preparazione", "Dettagli non forniti.")
                ingredienti = recipe.get("ingredienti_dettagli", [])
            else:
                nome = str(recipe)
                tempo = "N/A"
                preparazione = "Chiedi i dettagli per la preparazione!"
                ingredienti = []

            # Visualizzazione testuale pulita
            st.markdown(f"### 🍝 {nome}")
            st.info(f"⏱️ **Tempo:** {tempo}")
            
            with st.expander("📝 Ingredienti necessari"):
                if ingredienti:
                    for item in ingredienti:
                        st.write(f"- {item}")
                else:
                    st.write("Dosi non specificate.")
            
            with st.expander("👨‍🍳 Preparazione"):
                st.write(preparazione)
    st.divider()

if prompt := st.chat_input("Scrivi qui allo Chef..."):
    st.chat_message("human").write(prompt)
    
    with st.chat_message("assistant"):
        with st.spinner("Lo Chef sta scrivendo..."):
            response_data = get_chef_response(prompt, history.messages, st.session_state.pantry)
            
            st.session_state.pantry = response_data.get("new_pantry_state", st.session_state.pantry)
            
            if response_data.get("ready_to_propose") and "recipes" in response_data:
                st.session_state.current_recipes = response_data["recipes"]
            else:
                st.session_state.current_recipes = None
            
            answer = response_data.get("message", "")
            st.write(answer)
            history.add_user_message(prompt)
            history.add_ai_message(answer)
            st.rerun()