import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.prompts import PromptTemplate
from langchain.schema.output_parser import StrOutputParser

class ModeloVariosPasos:
    def __init__(self):
        # 1. Configuración inicial
        load_dotenv()
        api_key = os.getenv("GOOGLE_API_KEY")
        
        # 2. Cargar el modelo
        self.llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", google_api_key=api_key)

        # 3. Definir los pasos de la cadena
        
        # Paso A: Resumir el texto original
        prompt_resumen = PromptTemplate.from_template("Resume el siguiente texto: {input}")
        
        # Paso B: Traducir el resultado del Paso A al inglés
        # Nota: La {input} de este prompt será el resumen generado anteriormente
        prompt_traduccion = PromptTemplate.from_template("Traduce el resumen anterior al inglés: {input}")

        # 4. Crear la Cadena Secuencial (Pipeline)
        # Flujo: Prompt Resumen -> IA -> Prompt Traducción -> IA -> Limpiador
        self.chain = (
            prompt_resumen 
            | self.llm 
            | prompt_traduccion 
            | self.llm 
            | StrOutputParser()
        )

    def generar(self, texto_usuario):
        """
        Recibe un texto, lo resume, lo traduce y devuelve el resultado final.
        """
        if not texto_usuario:
            return "Por favor, escribe un texto."
            
        try:
            # Ejecutamos toda la cadena de una sola vez
            return self.chain.invoke({"input": texto_usuario})
        except Exception as e:
            return f"Error en varios pasos: {str(e)}"