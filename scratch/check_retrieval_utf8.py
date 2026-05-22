from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
import os
import re

embeddings = HuggingFaceEmbeddings(model_name="BAAI/bge-small-en-v1.5")
vectorstore = FAISS.load_local("faiss_index", embeddings, allow_dangerous_deserialization=True)

query = "what are the fee need to be paid B.Sc. (Hons.) Botany - under SFS"
clean_query = re.sub(r'(?<!\w)([A-Za-z])\s*\.\s*', r'\1', query)
search_query = f"{query} {clean_query}"

print(f"Search Query: {search_query}")
retriever = vectorstore.as_retriever(search_kwargs={"k": 15})
docs = retriever.invoke(search_query)

print(f"Retrieved {len(docs)} documents.")
for idx, doc in enumerate(docs):
    page = doc.metadata.get("page", "N/A")
    if isinstance(page, int): page += 1
    content = doc.page_content.replace("\u20b9", "Rs. ")
    print(f"\n--- Result {idx + 1} (Page {page}) ---")
    print(content)
