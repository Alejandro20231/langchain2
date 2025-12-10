# modelos/modelo_secuencial.py
import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.prompts import PromptTemplate
from langchain_core.runnables import RunnableSequence

class ModeloSecuencial:
    def __init__(self):
        # 1. Cargar configuración (Igual que en tu script original)
        load_dotenv()
        api_key = os.getenv("GOOGLE_API_KEY")
        
        # 2. Configurar el modelo UNA VEZ
        self.llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", google_api_key=api_key)

        # 3. Definir los prompts (Igual que en tu script)
        # Paso 1: Resumir
        prompt_resumen = PromptTemplate.from_template("Resume el siguiente texto: {input}")
        # Paso 2: Traducir
        prompt_traduccion = PromptTemplate.from_template("Traduce el resumen anterior al inglés: {input}")

        # 4. Crear la cadena (La lógica de conexión)
        # Usamos el estilo moderno "|" que vi en tus archivos
        self.chain = (
            prompt_resumen 
            | self.llm 
            | prompt_traduccion 
            | self.llm
        )

    def generar(self, texto_usuario):
        """
        Esta función es la que llamará tu botón 'Enviar'.
        Recibe el texto de la ventana y devuelve la respuesta.
        """
        if not texto_usuario:
            return "Por favor escribe algo."
            
        try:
            # Ejecutamos la cadena con el texto del usuario
            respuesta = self.chain.invoke({"input": texto_usuario})
            
            # Limpiamos la respuesta para devolver solo texto (string)
            return getattr(respuesta, "content", str(respuesta))
            
        except Exception as e:
            return f"Error: {str(e)}"