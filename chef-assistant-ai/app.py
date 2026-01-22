import streamlit as st
import random
from core.agent import chat_with_chef
from langchain_community.chat_message_histories import StreamlitChatMessageHistory

# 1. Configurazione Pagina
st.set_page_config(page_title="Chef AI Italiano Agente", layout="wide", page_icon="👨‍🍳")

# 2. Inizializzazione Memoria Chat
history = StreamlitChatMessageHistory(key="chat_history")

# 3. Inizializzazione Stato Dispensa (se non esiste)
if "pantry" not in st.session_state:
    st.session_state.pantry = {
        "ingredients": [], 
        "constraints": [], 
        "people_count": 0
    }

# --- SIDEBAR: Visualizzazione Stato Agente ---
with st.sidebar:
    st.title("🧠 Stato dell'Agente")
    
    # Widget per il numero di persone
    p_count = st.session_state.pantry.get("people_count", 0)
    st.metric("👥 Numero Commensali", p_count if p_count > 0 else "Sconosciuto")
    
    st.subheader("🛒 Dispensa Rilevata")
    for ing in st.session_state.pantry.get("ingredients", []):
        nome = ing.get("name") or ing.get("nome") or "Ingrediente"
        quantita = ing.get("amount") or ing.get("quantità") or "q.b."
        scadenza = "⚠️ SCADENZA" if ing.get("expiring_soon") else "✅ OK"
        st.write(f"- **{nome}** ({quantita}) | {scadenza}")

    st.subheader("🚫 Vincoli & Salute")
    vincoli = st.session_state.pantry.get("constraints", [])
    if not vincoli:
        st.write("_Nessun vincolo rilevato_")
    else:
        for c in vincoli:
            st.write(f"- {c}")
    
    st.divider()
    if st.button("🗑️ Svuota Dispensa e Reset"):
        history.clear()
        st.session_state.pantry = {"ingredients": [], "constraints": [], "people_count": 0}
        st.rerun()

# --- INTERFACCIA CHAT PRINCIPALE ---
st.title("👨‍🍳 Lo Chef Agente Italiano")
st.markdown("Identificheremo insieme gli ingredienti e le esigenze per il tuo menu perfetto.")

# Visualizzazione dei messaggi precedenti
for msg in history.messages:
    with st.chat_message(msg.type):
        st.write(msg.content)

# Input Utente
if prompt := st.chat_input("Rispondi allo Chef..."):
    # Mostra messaggio utente
    st.chat_message("human").write(prompt)
    
    # Genera risposta assistente
    with st.chat_message("assistant"):
        with st.spinner("Lo Chef sta analizzando..."):
            # Chiamata alla logica dell'agente (core/agent.py)
            res = chat_with_chef(prompt, history.messages, st.session_state.pantry)
            
            # AGGIORNAMENTO STATO DISPENSA
            new_updates = res.get("pantry_updates", {})
            
            # Aggiorniamo il numero di persone se rilevato
            if new_updates.get("people_count", 0) > 0:
                st.session_state.pantry["people_count"] = new_updates["people_count"]
            
            # Aggiorniamo ingredienti e vincoli
            if new_updates.get("ingredients"):
                st.session_state.pantry["ingredients"] = new_updates["ingredients"]
            if new_updates.get("constraints"):
                st.session_state.pantry["constraints"] = new_updates["constraints"]

            # Mostra risposta testuale
            answer = res.get("message", "Interessante, dimmi di più.")
            st.write(answer)
            
            # Aggiunta alla memoria
            history.add_user_message(prompt)
            history.add_ai_message(answer)

            # MOSTRA LE RICETTE SE L'AGENTE È PRONTO
            if res.get("ready_to_propose") and "recipes" in res:
                st.divider()
                st.subheader("🍽️ Le mie 3 proposte della tradizione italiana")
                cols = st.columns(3)
                for i, r in enumerate(res["recipes"][:3]):
                    with cols[i]:
                        st.success(f"### {r.get('nome', 'Ricetta')}")
                        st.write(f"⏱️ **Tempo:** {r.get('tempo', 'N/A')}")
                        with st.expander("🛒 Ingredienti"):
                            for item in r.get('ingredienti_con_dosi', []):
                                st.write(f"- {item}")
                        with st.expander("👨‍🍳 Preparazione"):
                            st.write(r.get('preparazione', "Dettagli non forniti."))
                st.divider()
            
            # Refresh per aggiornare la sidebar
            st.rerun()