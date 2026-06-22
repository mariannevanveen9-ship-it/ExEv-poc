#!/usr/bin/env python3

"""
Experimental Environment PoC GUI.

This GUI lets the user start a robot movement without typing terminal commands.

Current PoC function:
- User selects movement duration
- User clicks "Start robot movement"
- GUI starts run_robot_poc.sh
- run_robot_poc.sh sends the selected duration to the robot script

This is the first step toward changing system variables through a GUI.
"""

import sys
import platform

from PySide6.QtWidgets import (
    QApplication,
    QWidget,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QHBoxLayout,
    QTextEdit,
    QDoubleSpinBox,
)
from PySide6.QtCore import Qt, QProcess


# Project folder inside WSL.
# The GUI uses this path before starting run_robot_poc.sh.
REPO_DIR = "~/ros2_ws/src/experimental_environment_poc"


class ExEvGui(QWidget):
    """
    Main GUI window for the Experimental Environment PoC.
    """

    def __init__(self):
        super().__init__()

        self.setWindowTitle("Experimental Environment PoC")
        self.resize(520, 400)

        # Shows whether the robot script is ready/running/finished/failed.
        self.status_label = QLabel("Status: ready")
        self.status_label.setAlignment(Qt.AlignCenter)

        # This is the first experimental variable in the GUI.
        # Higher value = slower movement.
        # Lower value = faster movement.
        self.duration_label = QLabel("Movement duration / speed:")

        self.duration_spin = QDoubleSpinBox()
        self.duration_spin.setRange(2.0, 10.0)
        self.duration_spin.setSingleStep(0.5)
        self.duration_spin.setValue(3.0)
        self.duration_spin.setSuffix(" s")

        duration_layout = QHBoxLayout()
        duration_layout.addWidget(self.duration_label)
        duration_layout.addWidget(self.duration_spin)

        # Button that starts the robot movement.
        self.start_button = QPushButton("Start robot movement")
        self.start_button.clicked.connect(self.start_robot)

        # Text box for logs from the robot script.
        # This helps make errors visible inside the GUI.
        self.log_box = QTextEdit()
        self.log_box.setReadOnly(True)

        # Put all GUI elements below each other.
        layout = QVBoxLayout()
        layout.addWidget(self.status_label)
        layout.addLayout(duration_layout)
        layout.addWidget(self.start_button)
        layout.addWidget(self.log_box)

        self.setLayout(layout)

        # This will store the running robot process.
        # It lets us check whether the script is already running.
        self.process = None

    def start_robot(self):
        """
        Called when the user clicks the Start button.

        This function:
        1. Reads the selected movement duration from the GUI
        2. Builds the terminal command
        3. Starts run_robot_poc.sh as a separate process
        """
        if self.process is not None and self.process.state() != QProcess.NotRunning:
            self.log("Robot script is already running.")
            return

        # Read the variable from the GUI.
        move_duration = self.duration_spin.value()

        self.status_label.setText("Status: starting robot movement...")
        self.start_button.setEnabled(False)

        self.log(f"Starting robot run script with move duration: {move_duration:.1f} s")

        # Build the command that will run inside Ubuntu/WSL.
        #
        # This becomes for example:
        # cd ~/ros2_ws/src/experimental_environment_poc &&
        # ./run_robot_poc.sh --move-duration 6.0
        ros_command = (
            f"cd {REPO_DIR} && "
            f"./run_robot_poc.sh --move-duration {move_duration:.1f}"
        )

        # QProcess starts another program without freezing the GUI.
        # This means the GUI stays responsive while the robot is moving.
        self.process = QProcess(self)

        # Connect output from the robot script to the GUI log box.
        self.process.readyReadStandardOutput.connect(self.read_stdout)
        self.process.readyReadStandardError.connect(self.read_stderr)
        self.process.finished.connect(self.process_finished)

        # If this GUI is ever run from Windows Python, use wsl.exe.
        # If it is run from Ubuntu/WSL Python, use bash directly.
        if platform.system() == "Windows":
            self.process.start(
                "wsl.exe",
                [
                    "-d",
                    "Ubuntu-24.04",
                    "--",
                    "bash",
                    "-lc",
                    ros_command,
                ],
            )
        else:
            self.process.start("bash", ["-lc", ros_command])

    def read_stdout(self):
        """
        Read normal messages from the robot script.
        """
        output = bytes(self.process.readAllStandardOutput()).decode(errors="replace")
        self.log(output.strip())

    def read_stderr(self):
        """
        Read error/warning messages from the robot script.

        ROS2 often writes log messages to stderr,
        so not every message here is necessarily a real error.
        """
        output = bytes(self.process.readAllStandardError()).decode(errors="replace")
        self.log(output.strip())

    def process_finished(self, exit_code, exit_status):
        """
        Called when the robot script has finished.
        """
        self.start_button.setEnabled(True)

        if exit_code == 0:
            self.status_label.setText("Status: movement completed")
            self.log("Robot movement finished successfully.")
        else:
            self.status_label.setText("Status: robot script failed")
            self.log(f"Robot script failed with exit code {exit_code}.")

    def log(self, message):
        """
        Add a message to the GUI log box.
        """
        if message:
            self.log_box.append(message)


def main():
    """
    Start the Qt application and show the GUI window.
    """
    app = QApplication(sys.argv)

    window = ExEvGui()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()