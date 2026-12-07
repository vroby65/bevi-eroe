from pathlib import Path
import sys

from PySide6.QtCore import QLockFile, QSaveFile, QStandardPaths, QTimer, QUrl, Qt, QIODevice
from PySide6.QtGui import QColor, QCursor, QFontDatabase, QIcon, QImage, QPixmap, qGray
from PySide6.QtMultimedia import QSoundEffect
from PySide6.QtWidgets import (
    QApplication, QDialog, QGraphicsDropShadowEffect, QInputDialog, QLabel, QMenu,
    QMessageBox, QPushButton, QSystemTrayIcon, QVBoxLayout, QWidget,
)

from promemoria import (
    MASSIMO_MINUTI, MILLISECONDI_AL_MINUTO, RADICE, RISORSE, leggi_intervallo, prossima_vignetta,
    TOOLTIP_SOSPESO, tooltip_prossima_bevuta,
)


NOME = "Bevi, eroe!"
LIMITE_QTIMER = 2**31 - 1
STILE = """
#fumetto {
    background: #fff3cc;
    border: 3px solid #172541;
    border-radius: 17px;
}
#fumetto QLabel, #fumetto QPushButton {
    color: #172541;
    font-family: 'DejaVu Sans';
    font-weight: bold;
}
#titolo { font-size: 25pt; }
#illustrazione { border: 2px solid #172541; background: #172541; }
#battuta { font-size: 12pt; }
#fumetto QPushButton {
    background: #79e7eb;
    border: 2px solid #172541;
    border-radius: 11px;
    padding: 8px 26px;
    font-size: 13pt;
}
#fumetto QPushButton:hover { background: #a8f3f5; }
#fumetto QPushButton:pressed { background: #56d4dc; }
"""


def salva_intervallo(percorso, minuti):
    try:
        percorso.parent.mkdir(parents=True, exist_ok=True)
    except OSError:
        return False
    file = QSaveFile(str(percorso))
    dati = f"{minuti}\n".encode("ascii")
    return file.open(QIODevice.OpenModeFlag.WriteOnly) and file.write(dati) == len(dati) and file.commit()


class Promemoria:
    def __init__(self, preferenze):
        self.preferenze = preferenze
        self.minuti = leggi_intervallo(preferenze)
        self.vignette_rimanenti = []
        self.ultima_vignetta = None
        self.dialogo = None
        self.sospeso = False
        percorso_icona = str(RISORSE / "goccia-tray.png")
        self.icona = QIcon(percorso_icona)
        immagine = QImage(percorso_icona).convertToFormat(QImage.Format.Format_ARGB32)
        for y in range(immagine.height()):
            for x in range(immagine.width()):
                colore = immagine.pixelColor(x, y)
                grigio = qGray(colore.rgb())
                colore.setRgb(grigio, grigio, grigio, colore.alpha())
                immagine.setPixelColor(x, y, colore)
        self.icona_sospesa = QIcon(QPixmap.fromImage(immagine))

        self.finestra = QDialog(None, Qt.WindowType.Tool | Qt.WindowType.FramelessWindowHint
                                | Qt.WindowType.WindowStaysOnTopHint)
        self.finestra.setWindowTitle(NOME)
        self.finestra.setWindowIcon(self.icona)
        self.finestra.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        if sys.platform == "darwin":
            self.finestra.setAttribute(Qt.WidgetAttribute.WA_MacAlwaysShowToolWindow)
        bordo = QVBoxLayout(self.finestra)
        bordo.setContentsMargins(0, 0, 0, 0)
        fumetto = QWidget()
        fumetto.setObjectName("fumetto")
        fumetto.setAttribute(Qt.WidgetAttribute.WA_StyledBackground)
        fumetto.setStyleSheet(STILE)
        bordo.addWidget(fumetto)

        contenuto = QVBoxLayout(fumetto)
        contenuto.setContentsMargins(19, 19, 19, 24)
        contenuto.setSpacing(11)
        titolo = QLabel("È l’ora di bere!")
        titolo.setObjectName("titolo")
        self.vignetta = QLabel()
        self.vignetta.setObjectName("illustrazione")
        self.vignetta.setFixedSize(384, 256)
        self.didascalia = QLabel()
        self.didascalia.setObjectName("battuta")
        self.didascalia.setWordWrap(True)
        self.pulsante = QPushButton("ok bevo")
        self.pulsante.clicked.connect(self.finestra.hide)
        ombra = QGraphicsDropShadowEffect(self.pulsante)
        ombra.setColor(QColor("#172541"))
        ombra.setBlurRadius(0)
        ombra.setOffset(3, 4)
        self.pulsante.setGraphicsEffect(ombra)
        for etichetta in (titolo, self.vignetta, self.didascalia):
            etichetta.setAlignment(Qt.AlignmentFlag.AlignCenter)
            contenuto.addWidget(etichetta)
        contenuto.addWidget(self.pulsante, alignment=Qt.AlignmentFlag.AlignHCenter)

        self.menu = QMenu()
        self.menu.setWindowFlag(Qt.WindowType.FramelessWindowHint)
        self.voce_intervallo = self.menu.addAction("", self.modifica_intervallo)
        self.menu.addAction("Mostra vignetta", self.avvisa)
        self.voce_pausa = self.menu.addAction("Sospendi", self.sospendi_o_riprendi)
        self.menu.addAction("Esci", QApplication.quit)
        self.tray = QSystemTrayIcon(self.icona)
        self.tray.setContextMenu(self.menu)
        if sys.platform != "darwin":
            self.tray.activated.connect(self.mostra_menu)

        self.suono = QSoundEffect()
        self.suono.setSource(QUrl.fromLocalFile(str(RADICE / "risorse" / "promemoria.wav")))
        self.timer = QTimer()
        self.timer.setSingleShot(True)
        self.timer.setTimerType(Qt.TimerType.PreciseTimer)
        self.timer.timeout.connect(self.scadenza)
        self.reimposta_timer()
        self.timer_tooltip = QTimer()
        self.timer_tooltip.timeout.connect(self.aggiorna_tooltip)
        self.timer_tooltip.start(1000)

    def mostra_menu(self, motivo):
        if motivo == QSystemTrayIcon.ActivationReason.Trigger:
            self.menu.popup(QCursor.pos())

    def modifica_intervallo(self):
        if self.dialogo is None:
            self.dialogo = QInputDialog()
            self.dialogo.setWindowIcon(self.icona)
            self.dialogo.setWindowTitle("Intervallo dei promemoria")
            self.dialogo.setLabelText("Intervallo in minuti")
            self.dialogo.setInputMode(QInputDialog.InputMode.IntInput)
            self.dialogo.setIntRange(1, MASSIMO_MINUTI)
            self.dialogo.setOkButtonText("Salva")
            self.dialogo.setCancelButtonText("Annulla")
            self.dialogo.intValueSelected.connect(self.imposta_intervallo)
        if not self.dialogo.isVisible():
            self.dialogo.setIntValue(self.minuti)
            self.dialogo.show()
        self.dialogo.activateWindow()

    def imposta_intervallo(self, minuti):
        if minuti != self.minuti:
            if not salva_intervallo(self.preferenze, minuti):
                QMessageBox.warning(self.dialogo, NOME, "Impossibile salvare l’intervallo.")
                return
            self.minuti = minuti
            self.reimposta_timer()

    def reimposta_timer(self):
        self.voce_intervallo.setText(f"Intervallo · {self.minuti} min…")
        self.tempo_rimanente = self.minuti * MILLISECONDI_AL_MINUTO
        if not self.sospeso:
            self.attendi()
        self.aggiorna_tooltip()

    def sospendi_o_riprendi(self):
        if self.sospeso:
            self.sospeso = False
            self.attendi()
            self.voce_pausa.setText("Sospendi")
            self.tray.setIcon(self.icona)
        else:
            self.tempo_rimanente += max(0, self.timer.remainingTime())
            self.sospeso = True
            self.timer.stop()
            self.voce_pausa.setText("Riprendi")
            self.tray.setIcon(self.icona_sospesa)
        self.aggiorna_tooltip()

    def aggiorna_tooltip(self):
        if self.sospeso:
            self.tray.setToolTip(TOOLTIP_SOSPESO)
            return
        millisecondi = self.tempo_rimanente + max(0, self.timer.remainingTime())
        secondi = (millisecondi + 999) // 1000
        self.tray.setToolTip(tooltip_prossima_bevuta(secondi))

    def attendi(self):
        durata = min(self.tempo_rimanente, LIMITE_QTIMER)
        self.tempo_rimanente -= durata
        self.timer.start(durata)

    def scadenza(self):
        if self.sospeso:
            return
        if self.tempo_rimanente:
            self.attendi()
        else:
            self.reimposta_timer()
            self.avvisa()

    def avvisa(self):
        self.ultima_vignetta = prossima_vignetta(self.vignette_rimanenti, self.ultima_vignetta)
        file, battuta = self.ultima_vignetta
        self.vignetta.setPixmap(QPixmap(str(RISORSE / file)))
        self.didascalia.setText(battuta)
        self.finestra.adjustSize()
        if sys.platform in ("win32", "darwin"):
            schermo = QApplication.screenAt(QCursor.pos()) or QApplication.primaryScreen()
            self.finestra.move(schermo.availableGeometry().center() - self.finestra.rect().center())
        self.finestra.show()
        self.finestra.activateWindow()
        self.pulsante.setFocus()
        self.suono.play()


def main():
    app = QApplication(sys.argv)
    app.setApplicationName(NOME)
    app.setDesktopFileName("io.github.vroby65.BeviEroe")
    app.setQuitOnLastWindowClosed(False)
    QFontDatabase.addApplicationFont(str(RADICE / "risorse" / "DejaVuSans-Bold.ttf"))

    config = QStandardPaths.writableLocation(QStandardPaths.StandardLocation.GenericConfigLocation)
    preferenze = Path(config) / "bevi-eroe" / "intervallo"
    try:
        preferenze.parent.mkdir(parents=True, exist_ok=True)
    except OSError:
        QMessageBox.warning(None, NOME, "Impossibile accedere alle impostazioni.")
        return 1
    blocco = QLockFile(str(preferenze.with_name("istanza.lock")))
    blocco.setStaleLockTime(0)
    if not blocco.tryLock(0):
        if blocco.error() == QLockFile.LockError.LockFailedError:
            return 0
        QMessageBox.warning(None, NOME, "Impossibile avviare il promemoria.")
        return 1

    promemoria = Promemoria(preferenze)
    promemoria.tray.show()
    app.setWindowIcon(promemoria.icona)

    riserva = QDialog()
    riserva.setWindowTitle(NOME)
    contenuto = QVBoxLayout(riserva)
    pulsante = QPushButton(promemoria.icona, NOME)
    pulsante.setMenu(promemoria.menu)
    promemoria.voce_pausa.triggered.connect(lambda: pulsante.setIcon(promemoria.tray.icon()))
    contenuto.addWidget(pulsante)
    riserva.finished.connect(app.quit)

    def aggiorna_disponibilita_tray():
        riserva.setVisible(not promemoria.tray.isSystemTrayAvailable())

    verifica_tray = QTimer()
    verifica_tray.timeout.connect(aggiorna_disponibilita_tray)
    verifica_tray.start(2000)
    aggiorna_disponibilita_tray()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
