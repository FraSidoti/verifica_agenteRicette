from langchain.tools import tool
from langchain_community.tools import DuckDuckGoSearchRun

search = DuckDuckGoSearchRun()

@tool
def cerca_ricetta_italiana_vera(query: str):
    """
    Cerca ricette della tradizione italiana. 
    Usalo quando hai: persone, ingredienti e vincoli.
    """
    full_query = f"site:giallozafferano.it OR site:cucchiaio.it ricetta italiana {query}"
    return search.run(full_query)