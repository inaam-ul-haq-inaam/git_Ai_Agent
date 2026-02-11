import os
from langchain_mistralai import ChatMistralAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough

def get_mistral_response(vector_db, query):
    # --- HARDCODED KEY FOR COMPETITION ---
    # Agar .env kaam nahi kar raha, toh yahan apni key paste karein
    api_key = "WVOGcMyRws9UZFJ3AdZa3beP2hzHN4DT" 
    
    if not api_key or "YAHAN_APNI" in api_key:
        return "System Error: Please paste your Mistral API Key in agent_brain.py"

    # 1. Mistral LLM Setup
    llm = ChatMistralAI(
        model="open-mistral-7b", 
        mistral_api_key=api_key,
        temperature=0
    )

    # 2. Modern RAG Prompt
    template = """You are a technical AI agent specialized in analyzing GitHub repositories. 
    Use the following pieces of retrieved context to answer the question. 
    Context: {context}
    Question: {question}
    Answer:"""
    
    prompt = ChatPromptTemplate.from_template(template)
    retriever = vector_db.as_retriever(search_kwargs={"k": 3})

    def format_docs(docs):
        return "\n\n".join(doc.page_content for doc in docs)

    # 3. Modern LCEL Chain
    rag_chain = (
        {"context": retriever | format_docs, "question": RunnablePassthrough()}
        | prompt
        | llm
        | StrOutputParser()
    )

    try:
        response = rag_chain.invoke(query)
        return response
    except Exception as e:
        return f"Mistral API Error: {str(e)}"