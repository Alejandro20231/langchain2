import os
os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"

from PyQt5 import QtWidgets
import sys



BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.append(BASE_DIR)

from load.load_ventana_principal import Load_ventana_principal

def main():
    app = QtWidgets.QApplication(sys.argv)
    ventana = Load_ventana_principal()
    ventana.show()
    sys.exit(app.exec_())
    
    main()