import os
from langchain_community.document_loaders import DirectoryLoader, TextLoader, PyMuPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_nomic.embeddings import NomicEmbeddings
from dotenv import load_dotenv
# from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS

load_dotenv()

nomic_api_key = os.getenv("NOMIC_API_KEY")

DATA_PATH = "data"
FAISS_INDEX_PATH = "faiss_index"

def ingest_data():
    print("Loading documents...")
    documents = []
    
    # Load txt
    txt_loader = DirectoryLoader(DATA_PATH, glob="**/*.txt", loader_cls=TextLoader)
    try:
        documents.extend(txt_loader.load())
    except Exception as e:
        print(f"Text loading issue: {e}")
    
    # Load pdfs
    pdf_loader = DirectoryLoader(DATA_PATH, glob="**/*.pdf", loader_cls=PyMuPDFLoader)
    try:
        documents.extend(pdf_loader.load())
    except Exception as e:
        print(f"PDF loading issue: {e}")

    if not documents:
        print(f"No documents found in {DATA_PATH}. Please add some text or PDF files.")
        return

    print(f"Loaded {len(documents)} document pages. Splitting text...")

    # CLEAN & NORMALIZE TEXT
    import re
    # for doc in documents:
    #     # Remove extra whitespace
    #     # content = " ".join(doc.page_content.split())
    #     content = re.sub(r'\n+', '\n', doc.page_content)
    #     # Normalize acronyms: handle dots and optional spaces (M.C.A. or M. C. A. -> MCA)
    #     content = re.sub(r'(?<!\w)([A-Z])\s*\.\s*', r'\1', content)
    #     doc.page_content = content

    #     # Ensure page metadata exists
    #     if "page" not in doc.metadata:
    #         doc.metadata["page"] = "N/A"

    # print("Splitting documents into chunks...")

    
    # Larger chunks ensure full eligibility rules and complete tables stay together
    # text_splitter = RecursiveCharacterTextSplitter(
    #     chunk_size=700, 
    #     chunk_overlap=150,
    # )
    text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=1500,
    chunk_overlap=300,
    separators=[
        "\n\n",
        "\n",
        ". ",
        " "
    ]
    )
    texts = text_splitter.split_documents(documents)
    for doc in texts:

    # Preserve structure better
        content = re.sub(r'\n+', '\n', doc.page_content)

    # Normalize acronyms
        content = re.sub(r'(?<!\w)([A-Z])\s*\.\s*', r'\1', content)

        doc.page_content = content

    # Ensure page metadata exists
        if "page" not in doc.metadata:
            doc.metadata["page"] = "N/A"

    # -------------------------
    # Extract Course Name
    # -------------------------

        content_lower = content.lower()

        if "master of computer applications" in content_lower or "mca" in content_lower:
            doc.metadata["course"] = "MCA"

        elif "msc computer science" in content_lower:
            doc.metadata["course"] = "MSC_CS"

        elif "phd" in content_lower:
                doc.metadata["course"] = "PHD"

        else:
            doc.metadata["course"] = "GENERAL"

    print("Generating embeddings. This may take a moment...")
    # embeddings = HuggingFaceEmbeddings(model_name="BAAI/bge-small-en-v1.5")
    embeddings = NomicEmbeddings(
        model="nomic-embed-text-v1.5",
        nomic_api_key=nomic_api_key
    )

    print("Creating FAISS index...")
    vectorstore = FAISS.from_documents(texts, embeddings)
    
    vectorstore.save_local(FAISS_INDEX_PATH)
    print(f"Index successfully created and saved to {FAISS_INDEX_PATH}")

if __name__ == "__main__":
    ingest_data()
