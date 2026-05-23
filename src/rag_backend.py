from langchain_nomic.embeddings import NomicEmbeddings
from huggingface_hub import InferenceClient
import os
import re
from dotenv import load_dotenv
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS

load_dotenv()
nomic_api_key = os.getenv("NOMIC_API_KEY")
hf_token = os.getenv("HF_TOKEN")
# Path to the FAISS index relative to this file
FAISS_INDEX_PATH = os.path.join(os.path.dirname(__file__), "..", "faiss_index")

def get_rag_response(query):
    # 1. Initialize High-Precision Embeddings
    # embeddings = HuggingFaceEmbeddings(model_name="BAAI/bge-small-en-v1.5")
    embeddings = NomicEmbeddings(
        model="nomic-embed-text-v1.5",
        nomic_api_key=nomic_api_key
    )

    # 2. Check and Load Vector Store
    if not os.path.exists(FAISS_INDEX_PATH):
        return "Error: FAISS index not found. Please run 'python src/ingest.py' first."
    
    try:
        vectorstore = FAISS.load_local(FAISS_INDEX_PATH, embeddings, allow_dangerous_deserialization=True)
    except Exception as e:
        return f"Error loading index: {str(e)}"

    # 3. Check API Keys
    # hf_token = os.getenv("HF_TOKEN")
    # if not hf_token:
    #     return "Error: HF_TOKEN not found in environment variables."

    # 4. Smart Query Normalization & Expansion
    # clean_query = re.sub(r'(?<!\w)([A-Za-z])\s*\.\s*', r'\1', query)
    # is_phd_query = "phd" in query.lower() or "research" in query.lower() or "doctor" in query.lower()
    
    # Expand search terms
    # terms = [query, clean_query]
    
    # Common abbreviation expansion
    # abbreviations = {
    #     "mca": "Master of Computer Science and Applications",
    #     "bca": "Bachelor of Computer Applications",
    #     "mba": "Master of Business Administration",
    #     "btech": "Bachelor of Technology",
    #     "mtech": "Master of Technology",
    #     "mbbs": "Bachelor of Medicine and Bachelor of Surgery",
    #     "bds": "Bachelor of Dental Surgery"
    # }
    
    # query_words = re.findall(r'\b\w+\b', query.lower())
    # for abbr, full_form in abbreviations.items():
    #     if abbr in query_words:
    #         terms.append(full_form)
            
    # if is_phd_query:
    #     terms.extend(["Research Programme", "Doctor of Philosophy", "Ph.D. Computer Science", "Faculty of Science Research"])
    
    # search_query = " ".join(list(set(terms)))
    
    # 5. Deep Retrieval (K=8)
    retriever = vectorstore.as_retriever(search_kwargs={"k": 30})
    docs = retriever.invoke(query)

    if not docs:
        return "I'm sorry, I couldn't find any information about that in the AMU prospectus."

    # 6. PhD-Priority Reranking (Force "Research" pages to the top)
    # if is_phd_query:
    #     phd_docs = []
    #     other_docs = []
    #     for doc in docs:
    #         content_lower = doc.page_content.lower()
    #         if "research" in content_lower or "doctor" in content_lower or "phd" in content_lower:
    #             phd_docs.append(doc)
    #         else:
    #             other_docs.append(doc)
    #     docs = phd_docs + other_docs # Put PhD/Research docs first

    # 7. Format Context
    context_chunks = []
    for doc in docs:
        page = doc.metadata.get("page", "N/A")
        if isinstance(page, int): page += 1
        context_chunks.append(f"[SOURCE: PAGE {page}]\n{doc.page_content}")

    # context = "\n\n".join(context_chunks)
    # context = context_chunks[:3]
    context = "\n\n".join(context_chunks)
    
    # 8. Dynamic Prompt (Switches logic based on query type)
#     if is_phd_query:
#         rules = """
# 1. You are answering a PhD (Research) question. ONLY use information from "Research Programme" or "Doctor of Philosophy" sections.
# 2. IGNORE Master level or Bachelors level sections for this answer.
# 3. Be extremely strict with citations."""
    # else:
    rules = """
1. Answer the question based on the provided context. 
2. If the user's course name is slightly different from the context (e.g., B.Sc vs B.Sc Hons), use your intelligence to provide the most relevant answer.
3. Provide details on eligibility, duration, and selection process.
4. Mention the page number found in the context."""

    prompt = f"""You are the official AMU Admission Assistant. 
Answer the user's question using ONLY the provided context.

RULES:
{rules}
5. If the information is truly missing, say you couldn't find it.

CONTEXT:
{context}

QUESTION: {query}
ANSWER:"""

    # 9. Call Llamal̥ 3.1 8B
    try:
        client = InferenceClient(api_key=hf_token)
        messages = [
            {"role": "system", "content": "You are a professional academic advisor. You distinguish carefully between Master's and PhD programs."},
            {"role": "user", "content": prompt}
        ]

        response = client.chat_completion(
            model="meta-llama/Llama-3.3-70B-Instruct",
            messages=messages,
            max_tokens=1000,
            temperature=0.1
        )

        return response.choices[0].message.content

    except Exception as e:
        return f"Error connecting to AI Server: {str(e)}"

def get_rag_response_with_details(query):
    """A version of get_rag_response that returns both the answer and the documents.
    Used for evaluation purposes.
    """
    # embeddings = HuggingFaceEmbeddings(model_name="BAAI/bge-small-en-v1.5")

    embeddings = NomicEmbeddings(
        model="nomic-embed-text-v1.5",
        nomic_api_key=nomic_api_key
    )
    if not os.path.exists(FAISS_INDEX_PATH):
        return {"answer": "Error: Index not found", "documents": []}
    
    vectorstore = FAISS.load_local(FAISS_INDEX_PATH, embeddings, allow_dangerous_deserialization=True)
    
    # clean_query = re.sub(r'(?<!\w)([A-Za-z])\s*\.\s*', r'\1', query)
    # is_phd_query = "phd" in query.lower() or "research" in query.lower()
    
    # terms = [query, clean_query]
    
    # Common abbreviation expansion
    # abbreviations = {
    #     "mca": "Master of Computer Science and Applications",
    #     "bca": "Bachelor of Computer Applications",
    #     "mba": "Master of Business Administration",
    #     "btech": "Bachelor of Technology",
    #     "mtech": "Master of Technology",
    #     "mbbs": "Bachelor of Medicine and Bachelor of Surgery",
    #     "bds": "Bachelor of Dental Surgery"
    # }
    
    # query_words = re.findall(r'\b\w+\b', query.lower())
    # for abbr, full_form in abbreviations.items():
    #     if abbr in query_words:
    #         terms.append(full_form)
            
    # if is_phd_query:
    #     terms.extend(["Research Programme", "Doctor of Philosophy"])
    
    # search_query = " ".join(list(set(terms)))
    retriever = vectorstore.as_retriever(search_kwargs={"k": 30})
    # docs = retriever.invoke(query)

    docs = retriever.invoke(query)
    
    answer = get_rag_response(query)
    return {"answer": answer, "documents": docs}
