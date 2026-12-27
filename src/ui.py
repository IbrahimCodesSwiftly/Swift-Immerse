import sys
from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QApplication, QLabel, QPushButton, QVBoxLayout, QWidget
from src.engine import Engine
from src.instance_lock import SingleInstance


class Window(QWidget):
    def __init__(self):
        super().__init__()
        self.engine = Engine()
        self.setWindowTitle("Swift Immerse")
        self.resize(300, 140)

        self.status = QLabel("Stopped")
        self.start_button = QPushButton("Start")
        self.stop_button = QPushButton("Stop")
        self.start_button.clicked.connect(self.engine.start)
        self.stop_button.clicked.connect(self.engine.stop)

        layout = QVBoxLayout(self)
        for widget in (self.status, self.start_button, self.stop_button):
            layout.addWidget(widget)

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.refresh)
        self.timer.start(200)
        self.refresh()

    def refresh(self):
        running = self.engine.is_running()
        if running:
            self.status.setText("Running")
        elif self.engine.error:
            self.status.setText(f"Error: {self.engine.error}")
        else:
            self.status.setText("Stopped")
        self.start_button.setEnabled(not running)
        self.stop_button.setEnabled(running)

    def closeEvent(self, event):
        self.engine.stop()
        event.accept()


instance = SingleInstance()
if not instance.acquire():
    print("Swift Immerse is already running.")
    raise SystemExit(1)

app = QApplication(sys.argv)
window = Window()
window.show()
try:
    code = app.exec()
finally:
    window.engine.stop()
    instance.release()
sys.exit(code)