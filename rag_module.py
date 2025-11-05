# rag_module.py
from pymongo import MongoClient
from langchain.embeddings import OpenAIEmbeddings
from langchain.vectorstores import FAISS
from langchain.chat_models import ChatOpenAI
from langchain.chains import LLMChain
from langchain.prompts import PromptTemplate
import os


import os

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# -------------------------------
# 1. Connect to MongoDB
# -------------------------------
client = MongoClient("mongodb://localhost:27017")
db = client["scraper_db"]
collection = db["scraped_data"]

# -------------------------------
# 2. Load cleaned text from MongoDB
# -------------------------------
documents = [item["cleaned_text"] for item in collection.find()]

if not documents:
    print("No documents found in MongoDB. Make sure your scraper has run.")
    exit()

# -------------------------------
# 3. Create embeddings and FAISS vector DB
# -------------------------------
# Set your OpenAI API key as an environment variable
# Example in PowerShell: $env:OPENAI_API_KEY="your_api_key"
api_key = os.getenv("OPENAI_API_KEY")
if not api_key:
    print("Please set your OPENAI_API_KEY environment variable before running.")
    exit()

embeddings_model = OpenAIEmbeddings(openai_api_key=api_key)
vectorstore = FAISS.from_texts(documents, embeddings_model)

# Save vector database locally
vectorstore.save_local("faiss_index")

# -------------------------------
# 4. Retrieval function
# -------------------------------
def retrieve(query, k=2):
    vectorstore_loaded = FAISS.load_local("faiss_index", embeddings_model)
    results = vectorstore_loaded.similarity_search(query, k=k)
    return [doc.page_content for doc in results]

# -------------------------------
# 5. Combine with LLM for answers
# -------------------------------
llm = ChatOpenAI(model_name="gpt-3.5-turbo", temperature=0)

prompt = PromptTemplate(
    input_variables=["context", "question"],
    template="Use the following context to answer the question:\nContext: {context}\nQuestion: {question}\nAnswer:"
)

def answer_question(query):
    relevant_texts = retrieve(query)
    context = " ".join(relevant_texts)
    chain = LLMChain(llm=llm, prompt=prompt)
    return chain.run({"context": context, "question": query})

# -------------------------------
# 6. Example query
# -------------------------------
if __name__ == "__main__":
    question = "What is Example Domain used for?"
    answer = answer_question(question)
    print(f"Question: {question}\nAnswer: {answer}")
