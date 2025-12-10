import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.prompts import PromptTemplate
from langchain.schema.output_parser import StrOutputParser

class ModeloParseo:
    def __init__(self):
        # 1. Cargar configuración
        load_dotenv()
        api_key = os.getenv("GOOGLE_API_KEY")
        
        # 2. Inicializar modelo
        self.llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", google_api_key=api_key)

        # 3. Definir el prompt (Instrucción específica)
        self.prompt = PromptTemplate.from_template(
            "Resume el siguiente texto en una oración clara y concisa:\n\n{input}"
        )

        # 4. Definir el Parser (Limpiador de salida)
        # Esto asegura que recibas texto puro (string), sin comillas extra ni JSON.
        self.parser = StrOutputParser()

        # 5. Crear la Cadena (Tubería)
        # Flujo: Prompt -> IA -> Parser
        self.chain = self.prompt | self.llm | self.parser

    def generar(self, texto_usuario):
        """
        Ejecuta la cadena y devuelve el texto limpio.
        """
        if not texto_usuario:
            return "Por favor, escribe un texto."
            
        try:
            # Al usar StrOutputParser, invoke devuelve directamente el string final.
            respuesta = self.chain.invoke({"input": texto_usuario})
            return respuesta
            
        except Exception as e:
            return f"Error en el parseo: {str(e)}"