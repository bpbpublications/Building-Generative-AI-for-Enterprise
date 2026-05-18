import openai

# Set OpenAI API key

openai.api_key = YOUR_OPENAI_API_KEY

#The configuration class
class MAConfig:
    _instance = None  # Singleton instance
    _config = {}  # Dictionary to store configurations

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(MAConfig, cls).__new__(cls)

            cls._instance.setConfig()

        return cls._instance

    def setConfig(cls):
        #Set configurations from a dictionary
        cls.set("VectorDBPath","VectorDB")

    def set(cls, key, value):
        #Set a configuration value
        cls._config[key] = value

    def get(cls, key, default=None):
        #Get a configuration value, return default if not found.
        return cls._config.get(key, default)

    def getAllConfig(cls):
        #Return all configurations as a dictionary
        return cls._config.copy()


# Function to add contract to the vector store

import os
from langchain.vectorstores import FAISS
from langchain.embeddings import OpenAIEmbeddings
from langchain.document_loaders import PyPDFLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter

def CI_Ingest_File(pdf_path: str):

    # Load the PDF document
    loader = PyPDFLoader(pdf_path)
    documents = loader.load()

    # Split the documents into manageable chunks
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=100)
    docs = text_splitter.split_documents(documents)

    # Initialize embeddings
    embeddings = OpenAIEmbeddings()

    #faiss_index_path = config.get("VectorDBPath")
    faiss_index_path = "VectorDB"

    # Load existing FAISS index or create a new one
    if os.path.exists(faiss_index_path):
        #print("Loading existing FAISS index...")
        vectorstore = FAISS.load_local(faiss_index_path, embeddings, allow_dangerous_deserialization=True)
    else:
        #print("Creating new FAISS index...")
        vectorstore = FAISS.from_documents(docs, embeddings)

    # Add new documents to the vectorstore
    #vectorstore.add_documents(docs)

    # Save the updated FAISS index
    vectorstore.save_local(faiss_index_path)

    #print(f"PDF added to FAISS index and saved at {faiss_index_path}")


#Function for question answer

from langchain.chat_models import ChatOpenAI
from langchain.prompts import PromptTemplate
from langchain.chains import RetrievalQA

def CI_Answer_Query(query: str) -> str:

    #faiss_index_path = config.get("VectorDBPath")
    faiss_index_path = "VectorDB"

    #Load embeddings and FAISS vector store
    embeddings = OpenAIEmbeddings()
    vectorstore = FAISS.load_local(faiss_index_path, embeddings, allow_dangerous_deserialization=True)

    # Set up retriever and LLM
    retriever = vectorstore.as_retriever(search_type="similarity", search_kwargs={"k": 5})

    # Define a custom prompt template
    prompt_template = """
      You are a legal expert that answers questions based on provided contract documents.

      Context:
      {context}

      Question:
      {question}

      Answer in a clear and concise manner, using only the information in the context. If the answer is not in the context, say "The information is not 	available in the provided documents."
      """

    prompt = PromptTemplate(
        template=prompt_template,
        input_variables=["context", "question"]
    )

    # Load LLM
    llm = ChatOpenAI(model_name="gpt-4o", temperature=0)

    # Set up RetrievalQA with custom prompt
    qa_chain = RetrievalQA.from_chain_type(
        llm=llm,
        chain_type="stuff",
        retriever=retriever,
        chain_type_kwargs={"prompt": prompt},
        return_source_documents=False
    )

    # Run query through the chain
    response = qa_chain.run(query)
    return response


#Function for summary for finance
def CI_Summarize_For_Finance() -> str:

    #faiss_index_path = config.get("VectorDBPath")
    faiss_index_path = "VectorDB"

    # Load FAISS vector store
    embeddings = OpenAIEmbeddings()
    vectorstore = FAISS.load_local(faiss_index_path, embeddings, allow_dangerous_deserialization=True)

    # Set up retriever
    retriever = vectorstore.as_retriever(search_type="similarity", search_kwargs={"k": 10})

    # Define custom summarization prompt for the finance team
    prompt_template = """
You are a legal assistant summarizing a contract for the finance team of a company.

Based on the context provided, generate a clear, concise summary that highlights:
- Payment terms and schedules
- Financial obligations or liabilities
- Penalties for delays or breaches
- Tax responsibilities
- Any clauses with financial impact

Context:
{context}

Write a short summary tailored for the finance team:
"""

    prompt = PromptTemplate(
        input_variables=["context", "question"],
        template=prompt_template
    )

    # Load LLM
    llm = ChatOpenAI(model_name="gpt-4o-mini", temperature=0)

    # Create QA chain using custom prompt (question is dummy because template ignores it)
    qa_chain = RetrievalQA.from_chain_type(
        llm=llm,
        retriever=retriever,
        chain_type="stuff",
        chain_type_kwargs={"prompt": prompt},
        return_source_documents=False
    )

    # Run a dummy query to trigger summarization
    summary = qa_chain.run("Summarize this contract for the finance team.")
    return summary


config = MAConfig()

import streamlit as st

st.set_page_config(page_title="Contract Intelligence", layout="wide")
st.sidebar.title("Features")

# Main Menu
menu_main = st.sidebar.radio("Select Feature", ["Upload Contract", "QA", "Summarize"])
submenu = None

# Submenus if "Summarize" is selected
if menu_main == "Summarize":
    submenu = st.sidebar.radio("Select Summary Type", ["Summary for Finance", "Summary for Operation"])

st.title("Contract Intelligence")

# Upload Contract Section
if menu_main == "Upload Contract":
    st.subheader("Upload Contract")
    uploaded_file = st.file_uploader("Choose a PDF contract file", type=["pdf"])
    if uploaded_file:
        st.success("Contract uploaded successfully.")
        # Placeholder for processing
        st.write("Processing and indexing the contract...")
        CI_Ingest_File(uploaded_file.name)
        st.success("Contract indexed successfully.")
        
# QA Section
elif menu_main == "QA":
    st.subheader("Ask a Question About the Contract")
    user_question = st.text_input("Enter your question")
    if st.button("Get Answer"):
        st.write("Searching for answer...")
        # Replace with your QA function
        response = CI_Answer_Query(user_question)
        st.write(response)

# Summarize Section
elif menu_main == "Summarize":
    st.subheader(f"{submenu}")
    if submenu == "Summary for Finance":
        if st.button("Generate Finance Summary"):
            st.write("Generating summary for the finance team...")
            summary = CI_Summarize_For_Finance()
            st.write(summary)
    elif submenu == "Summary for Operation":
        if st.button("Generate Operations Summary"):
            st.write("Generating summary for the operations team...")
            # Call summarize_contract_for_operations(...)


