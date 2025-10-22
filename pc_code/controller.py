"""This is a boilerplate code snippet for a PyQt5 application.
You can use it to try out a widget etc."""


import sys
from PyQt6.QtWidgets import QApplication, QMainWindow, QWidget, QVBoxLayout, QPushButton
from PyQt6.QtCore import pyqtSlot
from PyQt6.QtGui import QFont, QIcon, QCloseEvent
from qtwidgets.sliders import QCustomSliderDecimal
import serial
import time

class MainWindow(QMainWindow):
    def __init__(self, *args, PORT='COM3', BAUD_RATE=115200, **kwargs):
        super(MainWindow, self).__init__(*args, **kwargs)
        
        # Apply style sheet to the main window to affect all children
        self.setStyleSheet("""
            /* 1. Target the custom slider class (or QSlider if you used that) */
            QCustomSliderDecimal {
                font-size: 20pt; /* Increase any text/labels within the widget */
            }

            /* 2. Target the *internal* QSlider component */
            QSlider::groove:horizontal {
                height: 15px; /* Make the track thicker */
                background: #ccc;
            }

            QSlider::handle:horizontal {
                width: 10px; /* Make the handle (thumb) wider */
                height: 20px; /* Make the handle taller */
                margin: -7px 0; /* Adjust vertical position to sit correctly on the groove */
                border-radius: 12px; /* Make it circular/rounded */
                background: #0078d4;
            }
        """)
        self.calibs = {1: 1.0, 2: 1.0, 4:1.0}
        min=-100
        max=100
        try:
            # Set a timeout for read operations
            self.serial = serial.Serial(PORT, BAUD_RATE, timeout=1) 
            # Give the port a moment to initialize after opening
            time.sleep(2) 
        except serial.SerialException as e:
            print(f"Error opening port {PORT}: {e}")
    
        central_widget = QWidget()
        vbox = QVBoxLayout(central_widget)

        self.slider1 = QCustomSliderDecimal(title="mini_pump1", min_=min*self.calibs[1], max_=max*self.calibs[1], step_=1*self.calibs[1],value_=0,label=True, spinbox=True)
        self.slider2 = QCustomSliderDecimal(title="mini_pump2",min_=min*self.calibs[2], max_=max*self.calibs[2], step_=1*self.calibs[2],value_=0,label=True, spinbox=True)
        self.slider3 = QCustomSliderDecimal(title="big_pump",min_=min*self.calibs[4], max_=max*self.calibs[4], step_=1*self.calibs[4], value_=  0,label=True, spinbox=True)
        stop_button = QPushButton(text='Stop')
        
        
        self.slider1.valueChanged.connect(lambda val: self.change(val, 1))
        self.slider2.valueChanged.connect(lambda val: self.change(val, 2))
        self.slider3.valueChanged.connect(lambda val: self.change(val, 4))
        stop_button.clicked.connect(self.stop)

        vbox.addWidget(self.slider1)
        vbox.addWidget(self.slider2)
        vbox.addWidget(self.slider3)
        vbox.addWidget(stop_button)

        self.setCentralWidget(central_widget)
        
        
    @pyqtSlot(float)
    def change(self, value, id):
        print(f'Changing pump {id} flowrate to {value} ml/s')
        if value>=0:
            dir = '+'
        else:
            dir='-'
        self.send_and_receive(f"M{id}"+dir+str(int(abs(value))))
    
    def stop(self):
        print('All pumps stopped')
        self.send_and_receive("S")
        self.slider1.slider.setValue(0.0)
        self.slider2.slider.setValue(0.0)
        self.slider3.slider.setValue(0.0)
        self.slider1.update_label(0.0)
        self.slider2.update_label(0.0)
        self.slider3.update_label(0.0)
        self.slider1.spinbox.setValue(0.0)
        self.slider2.spinbox.setValue(0.0)
        self.slider3.spinbox.setValue(0.0)

    def send_and_receive(self, command_string):
        """
        Sends a command and waits for a single line response.
        This operation is BLOCKING.
        """
        try:
            command_bytes = (command_string + '\n').encode('utf-8')
            self.serial.reset_input_buffer() 
            self.serial.write(command_bytes)
            response_bytes = self.serial.readline() 
            print(response_bytes.decode('utf-8').strip())
        except serial.SerialException as e:
            return f"Serial Communication Error: {e}"   

    def closeEvent(self, event: QCloseEvent):
        """Closes the serial connection."""
        if self.serial and self.serial.is_open:
            self.serial.close()


if __name__ == '__main__':

    app = QApplication([])
    large_font = QFont()
    large_font.setPointSize(14) # Choose your desired size
    app.setFont(large_font)
    window = MainWindow()
    window.setWindowTitle("Pump controller")
    window.resize(1000, 300)
    window.show()

    app.exec()