from langchain.tools import tool
from langchain_community.tools import DuckDuckGoSearchRun

search = DuckDuckGoSearchRun()

@tool
def cerca_ricette_italiane_reali(query: str):
    """
    Cerca ricette autentiche della tradizione italiana su siti autorevoli.
    Usalo solo quando hai tutte le informazioni necessarie dall'utente.
    """
    full_query = f"site:giallozafferano.it OR site:cucchiaio.it ricetta italiana {query}"
    return search.run(full_query)