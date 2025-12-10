from PyQt5 import QtWidgets, uic, QtCore
from PyQt5.QtCore import QRunnable, QThreadPool, pyqtSignal, QObject
from modelos.llmchain import ModeloLLMChain
from modelos.modelohistorialdos import ModeloHistorialdos
from modelos.modelo_secuencial import ModeloSecuencial
from modelos.modelo_simple import ModeloSimple
from modelos.modelo_parseo import ModeloParseo       
from modelos.modelo_varios_pasos import ModeloVariosPasos 

# --- CLASE WORKER (Hilo secundario para no congelar la app) ---
class Signals(QObject):
    finished = pyqtSignal(str)
    error = pyqtSignal(str)

class Worker(QRunnable): 
    def __init__(self, model, prompt):
        super().__init__()
        self.model = model
        self.prompt = prompt
        self.signals = Signals()

    def run(self):
        try:
            # Verifica si el modelo usa .generar() o .respond()
            if hasattr(self.model, 'generar'):
                respuesta = self.model.generar(self.prompt)
            elif hasattr(self.model, 'respond'):
                respuesta = self.model.respond(self.prompt)
            else:
                respuesta = "Error: El modelo no tiene método 'generar' ni 'respond'."
            
            self.signals.finished.emit(str(respuesta))
        except Exception as e:
            self.signals.error.emit(str(e))

# --- CLASE DE LA VENTANA ---
class Load_ventana_modelos_langchain(QtWidgets.QDialog):
    def __init__(self):
        super().__init__()
        uic.loadUi("interfaces/ventana_modelos_langchain.ui", self)
        
        # Configuración básica de la ventana
        self.setWindowFlag(QtCore.Qt.FramelessWindowHint)
        self.setWindowOpacity(1)
        self.boton_cerrar.clicked.connect(lambda: self.close())
        self.frame_superior.mouseMoveEvent = self.mover_ventana
        self.boton_menu.clicked.connect(self.mover_menu)

        self.threadpool = QThreadPool()

        # 1. INICIALIZACIÓN DE VARIABLES (Una por cada modelo) ---
        self._llm_chain_model = None
        self._memoria_model = None
        self._secuencial_model = None
        self._simple_model = None
        self._parseo_model = None       
        self._varios_pasos_model = None 

 
        # 2. CONEXIONES DE NAVEGACIÓN (Botones Menú -> Páginas)

        # Botones originales
        self.boton_llm_chain.clicked.connect(lambda: self.cambiar_pagina(self.page_llm_chain))
        self.boton_memoria_2.clicked.connect(lambda: self.cambiar_pagina(self.page_memoria))
        
        # Botones Nuevos (Use try/except por si el nombre en el UI varía un poco)
        try: self.boton_cadena_secuencial.clicked.connect(lambda: self.cambiar_pagina(self.page_sequential))
        except: print("AVISO: Revisa nombre 'page_sequential'")

        try: self.boton_simple_secuencial.clicked.connect(lambda: self.cambiar_pagina(self.page_simple_sequential))
        except: print("AVISO: Revisa nombre 'page_simple_sequential'")

        try: self.boton_parseo.clicked.connect(lambda: self.cambiar_pagina(self.page_parseo))
        except: print("AVISO: Revisa nombre 'page_parseo'")

        try: self.boton_varios_pasos.clicked.connect(lambda: self.cambiar_pagina(self.page_varios_pasos))
        except: print("AVISO: Revisa nombre 'page_varios_pasos'")



        # 3. CONEXIONES DE EJECUCIÓN (Botones Enviar -> Funciones)

        
        # 1. LLM Chain
        self.boton_enviar.clicked.connect(self.ejecutar_llm_chain)
        # 2. Memoria
        self.boton_enviar_2.clicked.connect(self.ejecutar_memoria)
        
        # 3. Secuencial
        try: self.boton_enviar_secuencial.clicked.connect(self.ejecutar_secuencial)
        except: pass
        
        # 4. Simple
        try: self.boton_enviar_simple.clicked.connect(self.ejecutar_simple)
        except: pass

        # 5. Parseo
        try: self.boton_enviar_parseo.clicked.connect(self.ejecutar_parseo)
        except: print("AVISO: Falta 'boton_enviar_parseo' en el UI")

        # 6. Varios Pasos
        try: self.boton_enviar_varios.clicked.connect(self.ejecutar_varios_pasos)
        except: print("AVISO: Falta 'boton_enviar_varios' en el UI")


    # --- FUNCIONES DE SOPORTE ---
    def cambiar_pagina(self, pagina_widget):
        self.stackedWidget.setCurrentWidget(pagina_widget)


    # LÓGICA DE LOS MODELOS 
   

    # 1. LLM CHAIN
    def ejecutar_llm_chain(self):
        prompt = self.imput_prompt.text().strip()
        if not prompt: return
        self._bloquear_boton(self.boton_enviar)

        if self._llm_chain_model is None:
            self._llm_chain_model = ModeloLLMChain(model="gemini-2.5-flash")

        self.lanzar_worker(self._llm_chain_model, prompt, self.output_response, self.boton_enviar)

    # 2. MEMORIA (CHAT)
    def ejecutar_memoria(self):
        prompt = self.imput_prompt_2.text().strip()
        if not prompt: return
        self.imput_prompt_2.clear()
        
        previo = self.output_response_2.toPlainText()
        self.output_response_2.setPlainText(f"{previo}\nTú: {prompt}".strip())
        self._bloquear_boton(self.boton_enviar_2)

        if self._memoria_model is None:
            self._memoria_model = ModeloHistorialdos()

        self.lanzar_worker(self._memoria_model, prompt, self.output_response_2, self.boton_enviar_2, modo_chat=True)

    # 3. SECUENCIAL
    def ejecutar_secuencial(self):
        prompt = self.imput_prompt_secuencial.text().strip()
        if not prompt:
            QtWidgets.QMessageBox.warning(self, "Aviso", "Escribe texto.")
            return
        
        self._bloquear_boton(self.boton_enviar_secuencial)

        if self._secuencial_model is None:
            try:
                self._secuencial_model = ModeloSecuencial()
            except Exception as e:
                self.output_response_secuencial.setPlainText(f"Error: {e}")
                self._desbloquear_boton(self.boton_enviar_secuencial)
                return

        self.lanzar_worker(self._secuencial_model, prompt, self.output_response_secuencial, self.boton_enviar_secuencial)

    # 4. SIMPLE
    def ejecutar_simple(self):
        prompt = self.imput_prompt_simple.text().strip()
        if not prompt:
            QtWidgets.QMessageBox.warning(self, "Aviso", "Escribe texto.")
            return

        self._bloquear_boton(self.boton_enviar_simple)

        if self._simple_model is None:
            try:
                self._simple_model = ModeloSimple()
            except Exception as e:
                self.output_response_simple.setPlainText(f"Error: {e}")
                self._desbloquear_boton(self.boton_enviar_simple)
                return

        self.lanzar_worker(self._simple_model, prompt, self.output_response_simple, self.boton_enviar_simple)

    # 5. PARSEO (NUEVO)
    def ejecutar_parseo(self):
        prompt = self.imput_prompt_parseo.text().strip()
        if not prompt:
            QtWidgets.QMessageBox.warning(self, "Aviso", "Escribe un texto para resumir.")
            return

        self._bloquear_boton(self.boton_enviar_parseo)

        if self._parseo_model is None:
            try:
                self._parseo_model = ModeloParseo()
            except Exception as e:
                self.output_response_parseo.setPlainText(f"Error: {e}")
                self._desbloquear_boton(self.boton_enviar_parseo)
                return

        self.lanzar_worker(self._parseo_model, prompt, self.output_response_parseo, self.boton_enviar_parseo)

    # 6. VARIOS PASOS (NUEVO)
    def ejecutar_varios_pasos(self):
        prompt = self.imput_prompt_varios.text().strip()
        if not prompt:
            QtWidgets.QMessageBox.warning(self, "Aviso", "Escribe un texto.")
            return

        self._bloquear_boton(self.boton_enviar_varios)

        if self._varios_pasos_model is None:
            try:
                self._varios_pasos_model = ModeloVariosPasos()
            except Exception as e:
                self.output_response_varios.setPlainText(f"Error: {e}")
                self._desbloquear_boton(self.boton_enviar_varios)
                return

        self.lanzar_worker(self._varios_pasos_model, prompt, self.output_response_varios, self.boton_enviar_varios)


  
    # UTILIDADES UI 

    def lanzar_worker(self, modelo, prompt, widget_salida, boton, modo_chat=False):
        worker = Worker(modelo, prompt)
        
        if modo_chat:
            worker.signals.finished.connect(lambda resp: self.mostrar_chat(resp, widget_salida, boton))
        else:
            worker.signals.finished.connect(lambda resp: self.mostrar_simple(resp, widget_salida, boton))
        
        worker.signals.error.connect(lambda err: self.mostrar_error(err, widget_salida, boton))
        self.threadpool.start(worker)

    def mostrar_simple(self, texto, widget, boton):
        widget.setPlainText(texto)
        self._desbloquear_boton(boton)

    def mostrar_chat(self, texto, widget, boton):
        previo = widget.toPlainText()
        widget.setPlainText(f"{previo}\nBot: {texto}\n-----------------".strip())
        # Auto-scroll al final
        cursor = widget.textCursor()
        cursor.movePosition(cursor.End)
        widget.setTextCursor(cursor)
        self._desbloquear_boton(boton)

    def mostrar_error(self, texto, widget, boton):
        widget.setPlainText(f"ERROR: {texto}")
        self._desbloquear_boton(boton)

    def _bloquear_boton(self, btn):
        btn.setEnabled(False)
        btn.setText("...")

    def _desbloquear_boton(self, btn):
        btn.setEnabled(True)
        btn.setText("Enviar")

    # --- EVENTOS DE VENTANA (Mover y animar menú) ---
    def mousePressEvent(self, event):
        self.clickPosition = event.globalPos()

    def mover_ventana(self, event):
        if not self.isMaximized() and event.buttons() == QtCore.Qt.LeftButton:
            self.move(self.pos() + event.globalPos() - self.clickPosition)
            self.clickPosition = event.globalPos()
            event.accept()
    
    def mover_menu(self):
        width = self.frame_lateral.width()
        extender = 200 if width == 0 else 0
        self.animacion = QtCore.QPropertyAnimation(self.frame_lateral, b"minimumWidth")
        self.animacion.setDuration(300)
        self.animacion.setStartValue(width)
        self.animacion.setEndValue(extender)
        self.animacion.setEasingCurve(QtCore.QEasingCurve.InOutQuart)
        self.animacion.start()