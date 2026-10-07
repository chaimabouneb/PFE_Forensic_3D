# -*- coding: utf-8 -*-

"""
Panneau de selection du type d'OS
"""

from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QLabel,
    QButtonGroup,
    QRadioButton,
    QGridLayout
)

from PySide6.QtWidgets import QSizePolicy
from PySide6.QtCore import Signal

class OsTypePanel(QWidget):
    """
    Permet de selectionner un seul type d'OS à la fois.
    """
    os_selected = Signal(str)

    OS_TYPES = [
        "Crane",
        "Mandibule",
        "Pelvis",
        "Femur",
        "Tibia",
        "Humerus",
        "Radius",
        "Ulna"
    ]

    def __init__(self):
        super().__init__()

# 🔹 Layout principal vertical
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
       
        title = QLabel("Type d’OS")
        title.setStyleSheet("font-size: 16px; font-weight: bold; margin: 0px;")
        #fm = QFontMetrics(title.font())
       # title.setFixedHeight(fm.height())
        title.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(title)

        subtitle = QLabel( "Sélectionnez l’os analysé" "(un seul à la fois)") 
        subtitle.setStyleSheet("color: #555; font-size: 12px; margin: 0px;") 
       # fm2 = QFontMetrics(subtitle.font())
       # subtitle.setFixedHeight(fm2.height()) 
        subtitle.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(subtitle)
        
    
        # 🔹 Grille horizontale pour les boutons
        grid = QGridLayout()
        layout.addLayout(grid)

       # grid.setAlignment(Qt.AlignLeft)
      
        self.button_group = QButtonGroup(self)
        self.button_group.setExclusive(True)

        row = 0
        col = 0
        max_cols = 4

        for i in range(max_cols):
            grid.setColumnStretch(i, 0)

        for os_name in self.OS_TYPES:
            btn = QRadioButton(os_name)
            btn.setStyleSheet ("font-size: 16px; font-weight: bold; margin: 0px;")
            btn.toggled.connect(lambda checked, name=os_name: checked and self.os_selected.emit(name))
            self.button_group.addButton(btn)
            grid.addWidget(btn, row, col)

            col += 1
            if col >= max_cols:
                col = 0
                row += 1

        self.setSizePolicy(
            QSizePolicy.Preferred,
            QSizePolicy.Maximum
        )
        self.setSizePolicy(
            QSizePolicy.Expanding,
            QSizePolicy.Maximum
        )

      #  layout.addStretch()
      #  layout.addStretch(1)
    # --------------------------------------------------
    # Interface publique (IMPORTANT)
    # --------------------------------------------------
    def get_selected_os(self) -> str | None:
        """
        Retourne le type d'OS s�lectionn� ou None.
        """
        btn = self.button_group.checkedButton()
        return btn.text() if btn else None


    def select_os(self, os_name: str | None):
        if os_name is None:
            return

        for btn in self.button_group.buttons():
            if btn.text().upper() == os_name:
                btn.setChecked(True)
                return
