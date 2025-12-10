import os, json
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.prompts import ChatPromptTemplate
from langchain.memory import ConversationBufferMemory

class ModeloPersistencia:
    def __init__(self):
        load_dotenv()
        api_key = os.getenv("GOOGLE_API_KEY")
        self.llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", google_api_key=api_key)
        
        self.MEMORY_FILE = "memoria.json"
        # Inicializamos la memoria
        self.memory = ConversationBufferMemory(return_messages=True)
        # Intentamos cargar conversaciones pasadas
        self._cargar_memoria()

        self.prompt = ChatPromptTemplate.from_messages([
            ("system", "Eres un asistente que recuerda conversaciones pasadas."),
            ("placeholder", "{history}"),
            ("human", "{input}")
        ])
        
        self.chain = self.prompt | self.llm

    def respond(self, texto):
        try:
            # Cargamos historial actual
            history = self.memory.load_memory_variables({}).get("history", [])
            
            # Generamos respuesta
            response = self.chain.invoke({"history": history, "input": texto})
            texto_resp = getattr(response, "content", str(response))
            
            # Guardamos en RAM y en Disco (JSON)
            self.memory.save_context({"input": texto}, {"output": texto_resp})
            self._guardar_en_disco()
            
            return texto_resp
        except Exception as e:
            return f"Error: {e}"

    def _guardar_en_disco(self):
        """Guarda el historial en un archivo JSON local"""
        data = self.memory.load_memory_variables({})
        history_text = []
        for msg in data.get("history", []):
            # Guardamos tipo (humano/ia) y contenido
            if hasattr(msg, "type") and hasattr(msg, "content"):
                history_text.append({"type": msg.type, "content": msg.content})
        
        try:
            with open(self.MEMORY_FILE, "w", encoding="utf-8") as f:
                json.dump({"history": history_text}, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"Error guardando memoria: {e}")

    def _cargar_memoria(self):
        """Lee el archivo JSON y restaura la memoria"""
        if os.path.exists(self.MEMORY_FILE):
            try:
                with open(self.MEMORY_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    for msg in data.get("history", []):
                        if msg["type"] == "human":
                            self.memory.chat_memory.add_user_message(msg["content"])
                        elif msg["type"] == "ai":
                            self.memory.chat_memory.add_ai_message(msg["content"])
            except Exception:
                pass # Si falla, empezamos con memoria vacía