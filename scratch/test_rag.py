from src.rag_backend import get_rag_response

query = "what are the fee need to be paid B.Sc. (Hons.) Botany - under SFS"
print(f"Querying RAG: '{query}'")
response = get_rag_response(query)
print("\n--- RAG RESPONSE ---")
print(response)
print("--------------------")
