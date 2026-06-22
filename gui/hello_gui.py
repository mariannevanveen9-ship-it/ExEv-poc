#!/usr/bin/env python3

import sys
import platform
from PySide6.QtWidgets import (
    QApplication,
    QWidget,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QTextEdit,
)
from PySide6.QtCore import Qt, QProcess


ROS_COMMAND = """
cd ~/ros2_ws/src/experimental_environment_poc &&
./run_robot_poc.sh
"""


class ExEvGui(QWidget):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Experimental Environment PoC")
        self.resize(500, 350)

        self.status_label = QLabel("Status: ready")
        self.status_label.setAlignment(Qt.AlignCenter)

        self.start_button = QPushButton("Start robot movement")
        self.start_button.clicked.connect(self.start_robot)

        self.log_box = QTextEdit()
        self.log_box.setReadOnly(True)

        layout = QVBoxLayout()
        layout.addWidget(self.status_label)
        layout.addWidget(self.start_button)
        layout.addWidget(self.log_box)
        self.setLayout(layout)

        self.process = None

    def start_robot(self):
        if self.process is not None and self.process.state() != QProcess.NotRunning:
            self.log("Robot script is already running.")
            return

        self.status_label.setText("Status: starting robot movement...")
        self.start_button.setEnabled(False)
        self.log("Starting robot run script...")

        self.process = QProcess(self)

        self.process.readyReadStandardOutput.connect(self.read_stdout)
        self.process.readyReadStandardError.connect(self.read_stderr)
        self.process.finished.connect(self.process_finished)

        # Case 1: GUI is running inside Ubuntu / WSL
        if platform.system() != "Windows":
            self.process.start("bash", ["-lc", ROS_COMMAND])

        # Case 2: GUI is running from Windows Python
        else:
            self.process.start(
                "wsl.exe",
                [
                    "-d",
                    "Ubuntu-24.04",
                    "--",
                    "bash",
                    "-lc",
                    ROS_COMMAND,
                ],
            )

    def read_stdout(self):
        output = bytes(self.process.readAllStandardOutput()).decode(errors="replace")
        self.log(output.strip())

    def read_stderr(self):
        output = bytes(self.process.readAllStandardError()).decode(errors="replace")
        self.log("[ERROR] " + output.strip())

    def process_finished(self, exit_code, exit_status):
        self.start_button.setEnabled(True)

        if exit_code == 0:
            self.status_label.setText("Status: movement completed")
            self.log("Robot movement finished successfully.")
        else:
            self.status_label.setText("Status: robot script failed")
            self.log(f"Robot script failed with exit code {exit_code}.")

    def log(self, message):
        if message:
            self.log_box.append(message)


def main():
    app = QApplication(sys.argv)
    window = ExEvGui()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()