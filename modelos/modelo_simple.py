import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.prompts import PromptTemplate

class ModeloSimple:
    def __init__(self):
        load_dotenv()
        api_key = os.getenv("GOOGLE_API_KEY")
        
        # Configuramos el modelo una sola vez
        self.llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", google_api_key=api_key)

        # Definimos los pasos de la cadena
        # Paso 1: Resumir
        prompt_resumen = PromptTemplate.from_template("Resume el siguiente texto en una frase: {input}")
        
        # Paso 2: Traducir (La entrada de este prompt será la salida del anterior)
        prompt_traduccion = PromptTemplate.from_template("Traduce esto al inglés: {input}")

        # Creamos la tubería (Pipe)
        # Prompt1 -> IA -> Prompt2 -> IA
        self.chain = prompt_resumen | self.llm | prompt_traduccion | self.llm

    def generar(self, texto_usuario):
        if not texto_usuario:
            return "Escribe algo para procesar."
            
        try:
            # Ejecutamos la cadena
            respuesta = self.chain.invoke({"input": texto_usuario})
            
            # Limpiamos la respuesta
            return getattr(respuesta, "content", str(respuesta))
        except Exception as e:
            return f"Error: {str(e)}"