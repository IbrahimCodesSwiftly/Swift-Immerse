import sys
import ctypes
from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QApplication, QMainWindow
from PySide6.QtNetwork import QLocalServer, QLocalSocket
from src.engine import Engine
from src.instance_lock import SingleInstance
from src.gui.main_window_ui import Ui_MainWindow


class Window(QMainWindow):
    def __init__(self):
        super().__init__()
        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)
        self.setWindowTitle("Swift Immerse")
        self.engine = Engine()

        self.status = self.ui.statusLabel
        self.start_button = self.ui.startButton
        self.stop_button = self.ui.stopButton
        self.start_button.clicked.connect(self.engine.start)
        self.stop_button.clicked.connect(self.engine.request_stop)

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.refresh)
        self.timer.start(200)
        self.refresh()

    def refresh(self):
        running = self.engine.is_running()
        if running:
            if self.engine.connected:
                self.status.setText("Running...")
            else:
                self.status.setText("Connecting...")
        elif self.engine.error:
            self.status.setText(f"Error: {self.engine.error}")
        else:
            self.status.setText("Stopped")
        self.start_button.setEnabled(not running)
        self.stop_button.setEnabled(running)

    def closeEvent(self, event):
        self.engine.stop()
        event.accept()

app = QApplication(sys.argv)

instance = SingleInstance()
if not instance.acquire():
    ctypes.windll.user32.AllowSetForegroundWindow(-1)
    socket = QLocalSocket()
    socket.connectToServer("SwiftImmerse")  # knock on the first copy's door
    socket.waitForConnected(1000)
    raise SystemExit(0)

window = Window()

def show_window():
    server.nextPendingConnection()
    window.showNormal()      # restore if minimized
    window.raise_()          # bring to the front
    window.activateWindow()  # give it focus

server = QLocalServer()
server.newConnection.connect(show_window)
server.listen("SwiftImmerse")
window.show()
try:
    code = app.exec()
finally:
    window.engine.stop()
    instance.release()
sys.exit(code)