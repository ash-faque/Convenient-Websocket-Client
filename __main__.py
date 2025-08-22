import sys
import json  # For parsing JSON messages
from PyQt5.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QLabel, QLineEdit, QPushButton, QHBoxLayout, QSlider, QCheckBox, QMessageBox
)
from PyQt5.QtCore import Qt
from PyQt5.QtCore import QTimer
from simulator import Simulator


class SimulatorClientApp(QWidget):
    def __init__(self):
        super().__init__()
        self.simulator = Simulator()
        self.simulator.set_message_callback(self.handle_server_message)
        self.init_ui()

    def init_ui(self):
        self.setWindowTitle("Simulator Client")
        self.setGeometry(100, 100, 400, 300)

        layout = QVBoxLayout()

        # Server connection
        self.server_label = QLabel("Server Address:")
        self.server_input = QLineEdit("127.0.0.1")
        self.port_label = QLabel("Port:")
        self.port_input = QLineEdit("3435")
        self.connect_button = QPushButton("Connect")
        self.connect_button.clicked.connect(self.connect_to_server)

        server_layout = QHBoxLayout()
        server_layout.addWidget(self.server_label)
        server_layout.addWidget(self.server_input)
        server_layout.addWidget(self.port_label)
        server_layout.addWidget(self.port_input)
        server_layout.addWidget(self.connect_button)

        layout.addLayout(server_layout)

        # Acceleration controls
        self.acceleration_label = QLabel("Set Acceleration:")
        self.acceleration_slider = QSlider(Qt.Orientation.Horizontal)
        self.acceleration_slider.setRange(0, 4000)
        self.acceleration_slider.setSingleStep(40)
        self.acceleration_slider.valueChanged.connect(self.update_acceleration)

        acceleration_layout = QVBoxLayout()
        acceleration_layout.addWidget(self.acceleration_label)
        acceleration_layout.addWidget(self.acceleration_slider)

        layout.addLayout(acceleration_layout)
        
        # brake controls
        self.brake_label = QLabel("Set Brake:")
        self.brake_slider = QSlider(Qt.Orientation.Horizontal)
        self.brake_slider.setRange(0, 800)
        self.brake_slider.setSingleStep(8)
        self.brake_slider.valueChanged.connect(self.update_brake)

        brake_layout = QVBoxLayout()
        brake_layout.addWidget(self.brake_label)
        brake_layout.addWidget(self.brake_slider)

        layout.addLayout(brake_layout)

        # Cruise control controls
        self.cruise_label = QLabel("Cruise Control:")
        self.cruise_checkbox = QCheckBox("Active")
        self.cruise_checkbox.stateChanged.connect(self.update_cruise_control)

        cruise_layout = QHBoxLayout()
        cruise_layout.addWidget(self.cruise_label)
        cruise_layout.addWidget(self.cruise_checkbox)

        layout.addLayout(cruise_layout)

        # Server messages
        self.messages_label = QLabel("Server Messages:")
        self.messages_display = QLabel("")
        self.messages_display.setWordWrap(True)

        layout.addWidget(self.messages_label)
        layout.addWidget(self.messages_display)

        self.setLayout(layout)

    def connect_to_server(self):
        host = self.server_input.text()
        port = int(self.port_input.text())

        try:
            message = self.simulator.connect(host, port)
            QMessageBox.information(self, "Connection", message)

            # After successful connection, start receiving messages
            self.start_receiving_messages()

        except Exception as e:
            # QMessageBox.critical(self, "Connection Error", str(e))
            print("Connection error", e)
            
    def start_receiving_messages(self):
        """
        Start receiving messages from the server and update the UI.
        """
        self.message_timer = QTimer(self)
        self.message_timer.timeout.connect(self.receive_message)
        self.message_timer.start(100)  # Check for messages every 100 milliseconds

    def receive_message(self):
        """
        Periodically check for new messages and update the UI.
        """
        try:
            message = self.simulator.receive_response()
            self.handle_server_message(message)
        except Exception as e:
            # QMessageBox.critical(self, "Error", f"Failed to receive message: {str(e)}")
            print(f"Failed to receive message: {str(e)}")

    def update_acceleration(self):
        acceleration = self.acceleration_slider.value()
        try:
            self.simulator.send_acceleration(acceleration)
        except Exception as e:
            QMessageBox.critical(self, "Send Error", str(e))

    def update_brake(self):
        brake = self.brake_slider.value()
        try:
            self.simulator.send_brake(brake)
        except Exception as e:
            QMessageBox.critical(self, "Send Error", str(e))

    def update_cruise_control(self):
        cruise_state = self.cruise_checkbox.isChecked()
        try:
            self.simulator.send_cruise_control(cruise_state)
        except Exception as e:
            QMessageBox.critical(self, "Send Error", str(e))

    def handle_server_message(self, message):
        # Ensure the message is a string
        message_text = ''.join(message) if isinstance(message, (list, tuple)) else message
        self.messages_display.setText(message_text)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = SimulatorClientApp()
    window.show()
    sys.exit(app.exec_())
