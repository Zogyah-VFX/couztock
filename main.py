import sys
import os
from PyQt5 import QtWidgets, uic
from PyQt5.QtGui import QPixmap
from PyQt5.QtCore import Qt
import json


with open(r"D:\Videos\stockshot\metadata.json", "r") as f:
    data = json.load(f)
paths = data["metadata_list"]

# ── Paramètres ────────────────────────────────────────────────────────────────
UI_FILE    = r"D:\Documents\00_LEO\00_PROJECTS\python\couztock\ressources\main.ui"
MAX_COLS   = 3
IMG_WIDTH  = int(384*0.75)
IMG_HEIGHT = int(216*0.75)
# ──────────────────────────────────────────────────────────────────────────────


def load_imgdata(paths: list[str]) -> list[str]:
    imgdata = []

    for p in paths:
        # Charger chaque metadata.json
        with open(p, "r") as f:
            data = json.load(f)
        img_infos = {
            "name": data["name"],
            "thumbnail": data["thumbnail"],
            "filmstrip": data["filmstrip"]
        }
        imgdata.append(img_infos)

    return imgdata


class FilmstripPreview(QtWidgets.QGraphicsView):
    def __init__(self, scene):
        super().__init__(scene)

        self.setFixedSize(IMG_WIDTH, IMG_HEIGHT)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)

        self.setMouseTracking(True)
        self.viewport().setMouseTracking(True)

        self.centerOn(IMG_WIDTH / 2, IMG_HEIGHT / 2)


    def mouseMoveEvent(self, event):
        mouse_x = event.pos().x()
        x_target = round(((round(mouse_x / IMG_WIDTH * 10) / 10) * 9) + 1)
        self.centerOn(x_target * (IMG_WIDTH) - IMG_WIDTH / 2 , (IMG_HEIGHT / 2) * 3)


    def leaveEvent(self, event):
        self.centerOn(IMG_WIDTH / 2, IMG_HEIGHT / 2)


class MainWindow(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()
        uic.loadUi(UI_FILE, self)

        self.grid = QtWidgets.QGridLayout(self.scrollAreaWidgetContents)
        self.fill_grid()


    def fill_grid(self):
        images_datas = load_imgdata(paths)

        for count, image_data in enumerate(images_datas):
            img_name = image_data["name"]
            thumbnail_path = image_data["thumbnail"]
            filmstrip_path = image_data["filmstrip"]

            row = count // MAX_COLS
            col = count % MAX_COLS

            # Layout vertical qui contiendra IMG + NOM IMG
            cellule = QtWidgets.QWidget()
            cellule_layout = QtWidgets.QVBoxLayout(cellule)

            # Scene pour afficher l'image
            img_scene = QtWidgets.QGraphicsScene()
            img_view = FilmstripPreview(img_scene)

            # Creer des pixmap pour le thumbnail et le filmstrip
            pixmap_1 = QPixmap(thumbnail_path)
            pixmap_2 = QPixmap(filmstrip_path)

            scaled_pixmap_1 = pixmap_1.scaled(
                IMG_WIDTH,
                IMG_HEIGHT,
                Qt.KeepAspectRatio,
                Qt.SmoothTransformation
            )
            scaled_pixmap_2 = pixmap_2.scaled(
                pixmap_2.width(),
                IMG_HEIGHT,
                Qt.KeepAspectRatio,
                Qt.SmoothTransformation
            )
            item_1 = img_scene.addPixmap(scaled_pixmap_1)
            item_1.setPos(0,0)
            item_2 = img_scene.addPixmap(scaled_pixmap_2)
            item_2.setPos(0, IMG_HEIGHT)

            img_scene.setSceneRect(0, 0, scaled_pixmap_2.width(), IMG_HEIGHT*2)

            # Label pour afficher le nom de l'image
            img_label = QtWidgets.QLabel()
            img_label.setText(img_name)

            # Ajout des differents widget a la grid
            cellule_layout.addWidget(img_view, alignment=Qt.AlignCenter)
            cellule_layout.addWidget(img_label, alignment=Qt.AlignCenter)
            self.grid.addWidget(cellule, row, col)


def main():
    app = QtWidgets.QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()