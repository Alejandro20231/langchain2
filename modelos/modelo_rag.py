import os
from dotenv import load_dotenv
# Librerías necesarias para RAG

from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough

class ModeloRAG:
    def __init__(self):
        load_dotenv()
        api_key = os.getenv("GOOGLE_API_KEY")
        self.llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", google_api_key=api_key)
        
        self.INDEX_PATH = "faiss_local_index"
        
        # Verificación de seguridad
        if not os.path.exists(self.INDEX_PATH):
            raise FileNotFoundError("No se encontró la carpeta 'faiss_local_index'. Asegúrate de haber ejecutado el script de ingestión o tener la carpeta en el proyecto.")

        # Cargar base de datos vectorial (esto puede tardar unos segundos al inicio)
        self.embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
        self.vectorstore = FAISS.load_local(self.INDEX_PATH, self.embeddings, allow_dangerous_deserialization=True)
        self.retriever = self.vectorstore.as_retriever(search_kwargs={"k": 3})

        # Prompt para RAG
        template = """Usa el siguiente contexto para responder la pregunta.
        Si no sabes la respuesta, di que no está en el documento.
        
        Contexto: {context}
        
        Pregunta: {question}"""
        
        self.prompt = ChatPromptTemplate.from_template(template)

        self.rag_chain = (
            {"context": self.retriever, "question": RunnablePassthrough()}
            | self.prompt
            | self.llm
        )

    def generar(self, pregunta):
        try:
            resp = self.rag_chain.invoke(pregunta)
            return getattr(resp, "content", str(resp))
        except Exception as e:
            return f"Error RAG: {e}"