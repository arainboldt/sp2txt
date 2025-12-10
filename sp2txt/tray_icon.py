"""
System tray icon module for sp2txt service.
Displays listening state and provides menu controls.
"""
import sys
from PyQt6.QtWidgets import QApplication, QSystemTrayIcon, QMenu
from PyQt6.QtGui import QIcon, QPixmap, QPainter, QColor
from PyQt6.QtCore import QObject, pyqtSignal, Qt


class TrayIconController(QObject):
    """Controller for system tray icon with state management."""
    
    # Signals for communication with main service
    toggle_listening_requested = pyqtSignal()
    quit_requested = pyqtSignal()
    
    def __init__(self):
        super().__init__()
        self.app = None
        self.tray_icon = None
        self.listening = False
        
    def create_dot_icon(self, color: str, size: int = 22) -> QIcon:
        """
        Create a simple colored dot icon.
        
        Args:
            color: Color name ('green', 'red', 'yellow', etc.)
            size: Icon size in pixels
        
        Returns:
            QIcon with colored dot
        """
        pixmap = QPixmap(size, size)
        pixmap.fill(Qt.GlobalColor.transparent)
        
        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        # Choose color
        if color == 'green':
            painter.setBrush(QColor(0, 200, 0))
        elif color == 'red':
            painter.setBrush(QColor(200, 0, 0))
        elif color == 'yellow':
            painter.setBrush(QColor(200, 200, 0))
        else:
            painter.setBrush(QColor(128, 128, 128))
        
        # Draw circle
        painter.setPen(Qt.PenStyle.NoPen)
        margin = 2
        painter.drawEllipse(margin, margin, size - 2*margin, size - 2*margin)
        painter.end()
        
        return QIcon(pixmap)
    
    def setup(self):
        """Initialize the system tray icon."""
        if self.app is None:
            self.app = QApplication.instance()
            if self.app is None:
                self.app = QApplication(sys.argv)
        
        # Create tray icon
        self.tray_icon = QSystemTrayIcon()
        
        # Set initial icon (red = not listening)
        self.update_icon(listening=False)
        
        # Create context menu
        menu = QMenu()
        
        # Toggle listening action
        self.toggle_action = menu.addAction("Enable Listening")
        self.toggle_action.triggered.connect(self._on_toggle_clicked)
        
        menu.addSeparator()
        
        # Quit action
        quit_action = menu.addAction("Quit")
        quit_action.triggered.connect(self._on_quit_clicked)
        
        self.tray_icon.setContextMenu(menu)
        
        # Show tray icon
        self.tray_icon.show()
        
        # Set tooltip
        self.tray_icon.setToolTip("Speech-to-Text Service (Not Listening)")
        
        print("System tray icon initialized")
    
    def update_icon(self, listening: bool):
        """
        Update the tray icon to reflect listening state.
        
        Args:
            listening: True for green (listening), False for red (not listening)
        """
        self.listening = listening
        
        if listening:
            icon = self.create_dot_icon('green')
            tooltip = "Speech-to-Text Service (Listening)"
            menu_text = "Disable Listening"
        else:
            icon = self.create_dot_icon('red')
            tooltip = "Speech-to-Text Service (Not Listening)"
            menu_text = "Enable Listening"
        
        if self.tray_icon:
            self.tray_icon.setIcon(icon)
            self.tray_icon.setToolTip(tooltip)
            if hasattr(self, 'toggle_action'):
                self.toggle_action.setText(menu_text)
    
    def _on_toggle_clicked(self):
        """Handle toggle listening menu item click."""
        self.toggle_listening_requested.emit()
    
    def _on_quit_clicked(self):
        """Handle quit menu item click."""
        self.quit_requested.emit()
    
    def show_message(self, title: str, message: str, icon=QSystemTrayIcon.MessageIcon.Information):
        """
        Show a notification message.
        
        Args:
            title: Message title
            message: Message body
            icon: Message icon type
        """
        if self.tray_icon:
            self.tray_icon.showMessage(title, message, icon, 2000)
    
    def cleanup(self):
        """Clean up tray icon resources."""
        if self.tray_icon:
            self.tray_icon.hide()
            self.tray_icon = None

