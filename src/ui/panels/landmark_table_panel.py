# -*- coding: utf-8 -*-
"""
LandmarkTablePanel
------------------
Table Qt dédiée à l'affichage et l'interaction des landmarks.
- Aucune dépendance PyVista
- Communication par signaux Qt
- Synchronisation table ↔ viewer via PickingManager
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QTableWidget,
    QTableWidgetItem, QHeaderView
)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont

from models.landmarks import LandmarkSet, Landmark


class LandmarkTablePanel(QWidget):
    """
    Panneau table des landmarks (Qt pur).

    Rôle :
    - Afficher les landmarks du template actif
    - Permettre sélection / survol
    - Refléter l'état métier (projected / placed / missing)

    Ne fait AUCUN rendu 3D.
    """

    # ============================
    # 🔔 Signaux exposés
    # ============================
    landmark_selected = Signal(str)
    landmark_hovered = Signal(str)
    landmark_unhovered = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)

        # ----------------------------
        # Layout principal
        # ----------------------------
        layout = QVBoxLayout(self)
        layout.setContentsMargins(4, 4, 4, 4)

        title = QLabel("Landmarks anatomiques")
        title.setStyleSheet("font-weight: bold;")
        layout.addWidget(title)

        # ----------------------------
        # Table
        # ----------------------------
        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels([
            "Nom", "X", "Y", "Z", "État"
        ])

        self.table.verticalHeader().setVisible(False)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setSelectionMode(QTableWidget.SingleSelection)
        self.table.setMouseTracking(True)

        # ----------------------------
        # Header
        # ----------------------------
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.Fixed)
        header.setDefaultAlignment(Qt.AlignCenter)

        header_font = QFont()
        header_font.setBold(True)
        header_font.setPointSize(header_font.pointSize() + 1)
        header.setFont(header_font)

        # Largeurs contrôlées
        self.table.setColumnWidth(0, 110)  # Nom
        self.table.setColumnWidth(1, 40)   # X
        self.table.setColumnWidth(2, 40)   # Y
        self.table.setColumnWidth(3, 40)   # Z
        self.table.setColumnWidth(4, 60)   # État

        # ----------------------------
        # Style
        # ----------------------------
        self.table.setShowGrid(True)
        self.table.setStyleSheet("""
            QTableWidget {
                gridline-color: #a0a0a0;
            }
            QTableWidget::item:selected {
                background: #cfe3ff;
            }
        """)

        layout.addWidget(self.table)

        # ----------------------------
        # Connexions internes
        # ----------------------------
        self.table.itemSelectionChanged.connect(self._on_selection_changed)
        self.table.itemEntered.connect(self._on_item_hovered)

        self._landmark_set: LandmarkSet | None = None

    # ==================================================
    # Chargement des landmarks
    # ==================================================
    def load_landmark_set(self, landmark_set: LandmarkSet):
        """
        Charge un ensemble de landmarks dans la table.
        """
        self._landmark_set = landmark_set
        self.table.setRowCount(0)

        for lm in landmark_set.all():
            self._add_landmark_row(lm)

    def _add_landmark_row(self, lm: Landmark):
        row = self.table.rowCount()
        self.table.insertRow(row)

        self.table.setItem(row, 0, QTableWidgetItem(lm.name))
        self.table.setItem(row, 1, QTableWidgetItem(f"{lm.x:.2f}"))
        self.table.setItem(row, 2, QTableWidgetItem(f"{lm.y:.2f}"))
        self.table.setItem(row, 3, QTableWidgetItem(f"{lm.z:.2f}"))

        state_item = QTableWidgetItem(lm.state)
        state_item.setTextAlignment(Qt.AlignCenter)
        self._apply_state_style(state_item, lm.state)
        self.table.setItem(row, 4, state_item)

    # ==================================================
    # Mise à jour depuis le viewer / picking
    # ==================================================
    def update_landmark_position(self, name: str, position):
        """
        Mise à jour des coordonnées après placement / ajustement.
        """
        for row in range(self.table.rowCount()):
            if self.table.item(row, 0).text() == name:
                x, y, z = position
                self.table.item(row, 1).setText(f"{x:.2f}")
                self.table.item(row, 2).setText(f"{y:.2f}")
                self.table.item(row, 3).setText(f"{z:.2f}")

                state_item = self.table.item(row, 4)
                state_item.setText("placed")
                self._apply_state_style(state_item, "placed")
                break

    # ==================================================
    # Interactions utilisateur
    # ==================================================
    def _on_selection_changed(self):
        items = self.table.selectedItems()
        if not items:
            return

        row = items[0].row()
        name = self.table.item(row, 0).text()
        self.landmark_selected.emit(name)

    def _on_item_hovered(self, item: QTableWidgetItem):
        row = item.row()
        name = self.table.item(row, 0).text()
        self.landmark_hovered.emit(name)

    def leaveEvent(self, event):
        self.landmark_unhovered.emit()
        super().leaveEvent(event)

    # ==================================================
    # Styles par état
    # ==================================================
    def _apply_state_style(self, item: QTableWidgetItem, state: str):
        if state == "placed":
            item.setBackground(Qt.green)
        elif state == "projected":
            item.setBackground(Qt.yellow)
        elif state == "missing":
            item.setBackground(Qt.lightGray)
