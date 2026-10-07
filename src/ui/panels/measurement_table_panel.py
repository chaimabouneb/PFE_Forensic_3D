from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QTableWidget,
    QTableWidgetItem
)
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QHeaderView
from PySide6.QtGui import QFont
from core.measurement_controller import MeasurementController

class MeasurementTablePanel(QWidget):
    """
    Tableau dynamique des mesures anthropométriques.
    """

    def __init__(self):
        super().__init__()

        self.controller: MeasurementController | None = None

        layout = QVBoxLayout(self)
        layout.setContentsMargins(4, 4, 4, 4)

        title = QLabel("Mesures anthropométriques")
        title.setStyleSheet("font-weight: bold;")
        layout.addWidget(title)

        self.table = QTableWidget(0, 3)
        self.table.setHorizontalHeaderLabels(
            ["Code", "Landmarks", "Valeur"]
        )
        self.table.verticalHeader().setVisible(False)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)

        

       # self.table.horizontalHeader().setStretchLastSection(True)
        self.table.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        header = self.table.horizontalHeader()
        header.setDefaultAlignment(Qt.AlignCenter)

        header_font = QFont()
        header_font.setBold(True)
        header_font.setPointSize(header_font.pointSize() + 1)  # +1 ou +2 max
        header.setFont(header_font)
       
        # Forcer l'apparence de la ligne sous l'en-tête
        header.setStyleSheet("""
            QHeaderView::section {
                background-color: #f0f0f0;
                border-bottom: 2px solid #a0a0a0;  /* <- ligne visible */
                padding: 4px;
            }
        """)
       # Colonne fixe
        header.setSectionResizeMode(QHeaderView.Fixed)

        # Code : très compact
        # header.setSectionResizeMode(0, header.ResizeToContents)
        # header.setSectionResizeMode(0, QHeaderView.ResizeToContents)

        self.table.setColumnWidth(0, 40)

        # Landmarks : colonne principale
        #header.setSectionResizeMode(1, QHeaderView.ResizeToContents)
        self.table.setColumnWidth(1, 210)

        # Valeur : compacte et lisible
       # header.setSectionResizeMode(2, QHeaderView.ResizeToContents)
        self.table.setColumnWidth(2, 70)

        # Tableau : afficher la grille
        self.table.setShowGrid(True)
        self.table.setStyleSheet("""
            QTableWidget {
                gridline-color: #a0a0a0;
            }
        """)

        self.table.setAlternatingRowColors(True)

        self.table.setWordWrap(False)
        layout.addWidget(self.table)

        self.table.cellClicked.connect(self.on_cell_clicked)
        self.measurement_selected_callback = None

    # --------------------------------------------------    
    def on_cell_clicked(self, row, column):
        # 🔥 surligner la ligne sélectionnée
        self.table.selectRow(row)

        if self.measurement_selected_callback:
            code = self.table.item(row, 0).text()
            self.measurement_selected_callback(code)

    # --------------------------------------------------
    def load_measurement_set(self, measurement_set):
        
        """
        Remplit le tableau selon l’OS sélectionné.
        """
        self.table.setRowCount(0)

        for m in measurement_set.measurements:
            row = self.table.rowCount()
            self.table.insertRow(row)

            self.table.setItem(
                row, 0, QTableWidgetItem(m.code)
            )

            self.table.setItem(
                row, 1,
                QTableWidgetItem(
                    f"{m.landmarks[0]} – {m.landmarks[1]}"
                )
            )

            value_item = QTableWidgetItem("")
            value_item.setTextAlignment(Qt.AlignCenter)
            self.table.setItem(row, 2, value_item)

    # --------------------------------------------------
    def update_value(self, code: str, value: float, unit="mm"):
        """
        Met à jour la valeur d’une mesure calculée.
        """
        for row in range(self.table.rowCount()):
            if self.table.item(row, 0).text() == code:
                self.table.item(row, 2).setText(
                    f"{value:.2f} {unit}"
                )
                break

    def clear(self):
        self.table.setRowCount(0)

    #------------------------------------------------------

    def clear_selected_measurement(self):
        row = self.table.currentRow()
        if row < 0:
            return

        # 🔹 récupérer code mesure
        code_item = self.table.item(row, 0)
        if not code_item:
            return

        code = code_item.text()

        # 🔥 vider cellule valeur
        self.table.setItem(row, 2, QTableWidgetItem(""))

        # 🔥 supprimer backend (IMPORTANT)
        if hasattr(self, "controller") and self.controller:
            self.controller.remove_measurement(code)