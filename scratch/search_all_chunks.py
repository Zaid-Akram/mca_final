from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
import os

embeddings = HuggingFaceEmbeddings(model_name="BAAI/bge-small-en-v1.5")
vectorstore = FAISS.load_local("faiss_index", embeddings, allow_dangerous_deserialization=True)

# Get all documents from vectorstore
# Since FAISS doesn't have an easy "get_all" method, we can access the underlying docstore
all_docs = list(vectorstore.docstore._dict.values())

print(f"Total chunks in FAISS index: {len(all_docs)}")

botany_chunks = []
for doc in all_docs:
    if "botany" in doc.page_content.lower():
        botany_chunks.append(doc)

print(f"Found {len(botany_chunks)} chunks containing 'botany':")
for idx, doc in enumerate(botany_chunks):
    page = doc.metadata.get("page", "N/A")
    if isinstance(page, int): page += 1
    print(f"\n--- Botany Chunk {idx + 1} (Page {page}) ---")
    content = doc.page_content.replace("\u20b9", "Rs. ")
    print(content)
