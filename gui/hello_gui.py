#!/usr/bin/env python3

import sys
from PySide6.QtWidgets import QApplication, QWidget, QLabel, QPushButton, QVBoxLayout
from PySide6.QtCore import Qt


# test test

class HelloWorldWindow(QWidget):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("GUI Proof of Concept")
        self.resize(300, 150)

        self.label = QLabel("Hello world")
        self.label.setAlignment(Qt.AlignCenter)

        self.button = QPushButton("Klik mij")
        self.button.clicked.connect(self.on_button_clicked)

        layout = QVBoxLayout()
        layout.addWidget(self.label)
        layout.addWidget(self.button)

        self.setLayout(layout)

    def on_button_clicked(self):
        self.label.setText("Button clicked")


def main():
    app = QApplication(sys.argv)

    window = HelloWorldWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
