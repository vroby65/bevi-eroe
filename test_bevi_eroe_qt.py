from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

try:
    from PySide6.QtCore import QCoreApplication, Qt
    from PySide6.QtWidgets import QApplication, QSystemTrayIcon
except ModuleNotFoundError as errore:
    if errore.name != "PySide6":
        raise
    raise unittest.SkipTest("Questo test richiede PySide6") from errore

from bevi_eroe_qt import Promemoria, salva_intervallo
from promemoria import VIGNETTE


class PromemoriaQtTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.qt = QApplication([])
        cls.qt.setQuitOnLastWindowClosed(False)

    def setUp(self):
        directory = Path(self.enterContext(TemporaryDirectory()))
        self.preferenze = directory / "bevi-eroe" / "intervallo"
        self.app = Promemoria(self.preferenze)
        self.addCleanup(self.app.finestra.close)
        self.addCleanup(self.app.timer.stop)
        self.addCleanup(self.app.timer_tooltip.stop)
        self.addCleanup(self.app.tray.hide)
        self.suono = self.enterContext(patch.object(self.app.suono, "play"))

    def test_menu_popup_e_rotazione_delle_vignette(self):
        self.assertEqual(self.app.timer.interval(), 15 * 60 * 1000)
        self.assertFalse(self.app.finestra.isVisible())
        self.assertEqual(self.app.pulsante.text(), "ok bevo")
        self.assertFalse(self.app.tray.icon().isNull())
        self.assertIn("Prossima bevuta tra 15 min 00 s", self.app.tray.toolTip())
        with patch.object(self.app.menu, "popup") as popup:
            self.app.tray.activated.emit(QSystemTrayIcon.ActivationReason.Trigger)
            if sys.platform == "darwin":
                popup.assert_not_called()
            else:
                popup.assert_called_once()

        ordine = VIGNETTE[1:] + VIGNETTE[:1]
        ordini = iter((ordine[::-1], ordine))
        didascalie = []

        def mescola(vignette):
            vignette[:] = next(ordini)

        with (
            patch("random.shuffle", side_effect=mescola),
            patch("random.randrange", return_value=0),
        ):
            self.app.menu.actions()[1].trigger()
            for indice in range(len(VIGNETTE) + 1):
                if indice:
                    self.app.timer.timeout.emit()
                self.assertTrue(self.app.finestra.isVisible())
                immagine = self.app.vignetta.pixmap()
                self.assertEqual((immagine.width(), immagine.height()), (380, 252))
                didascalie.append(self.app.didascalia.text())
                self.app.pulsante.click()
                self.assertFalse(self.app.finestra.isVisible())

        self.assertEqual(didascalie[:-1], [battuta for _, battuta in ordine])
        self.assertEqual(didascalie[-1], ordine[0][1])
        self.assertEqual(self.suono.call_count, len(VIGNETTE) + 1)

    def test_su_macos_usa_il_menu_nativo_e_mostra_la_vignetta_in_background(self):
        with patch("bevi_eroe_qt.sys.platform", "darwin"):
            app = Promemoria(self.preferenze)
            self.addCleanup(app.timer.stop)
            self.addCleanup(app.timer_tooltip.stop)
            self.addCleanup(app.tray.hide)
            self.assertIs(app.tray.contextMenu(), app.menu)
            with patch.object(app.menu, "popup") as popup:
                app.tray.activated.emit(QSystemTrayIcon.ActivationReason.Trigger)
                popup.assert_not_called()
            self.assertTrue(app.finestra.testAttribute(Qt.WidgetAttribute.WA_MacAlwaysShowToolWindow))

        if self.qt.platformName() == "cocoa":
            self.assertTrue(app.tray.isSystemTrayAvailable())
            app.tray.show()
            QCoreApplication.processEvents()
            self.assertTrue(app.tray.isVisible())

    def test_intervallo_salvato_e_compatibile_con_le_preferenze_x11(self):
        imposta = self.app.menu.actions()[0]
        imposta.trigger()
        self.assertEqual(self.app.dialogo.intValue(), 15)
        self.app.dialogo.setIntValue(7)
        self.app.dialogo.accept()
        self.assertEqual(self.preferenze.read_text(encoding="utf-8"), "7\n")
        self.assertEqual(self.app.timer.interval(), 7 * 60 * 1000)
        self.assertIn("7 min", imposta.text())
        self.assertIn("Prossima bevuta tra 7 min 00 s", self.app.tray.toolTip())

        imposta.trigger()
        self.assertEqual(self.app.dialogo.intValue(), 7)
        self.app.dialogo.setIntValue(10)
        self.app.dialogo.reject()
        self.assertEqual(self.preferenze.read_text(encoding="utf-8"), "7\n")
        QCoreApplication.processEvents()

    def test_intervallo_lungo_non_sfora_il_limite_di_qtimer(self):
        self.assertTrue(salva_intervallo(self.preferenze, 71582))
        with patch.object(self.app, "avvisa") as avvisa:
            self.app.minuti = 71582
            self.app.reimposta_timer()
            self.assertEqual(self.app.timer.interval(), 2**31 - 1)
            self.assertIn("Prossima bevuta tra 71582 min 00 s", self.app.tray.toolTip())
            self.app.timer.timeout.emit()
            self.assertEqual(self.app.timer.interval(), 71582 * 60 * 1000 - (2**31 - 1))
            avvisa.assert_not_called()
            self.app.timer.timeout.emit()
            avvisa.assert_called_once()

    def test_tooltip_si_aggiorna_con_il_tempo_rimanente(self):
        with patch.object(self.app.timer, "remainingTime", return_value=248_500):
            self.app.timer_tooltip.timeout.emit()
            self.assertIn("Prossima bevuta tra 4 min 09 s", self.app.tray.toolTip())

        self.app.timer.timeout.emit()
        self.assertIn("Prossima bevuta tra 15 min 00 s", self.app.tray.toolTip())


    def test_sospendi_e_riprendi_senza_bloccare_la_vignetta_manuale(self):
        intervallo, anteprima, pausa, _ = self.app.menu.actions()
        self.assertIs(pausa, self.app.voce_pausa)
        chiave_icona = self.app.tray.icon().cacheKey()
        originale = self.app.tray.icon().pixmap(96, 96).toImage()
        with patch.object(self.app.timer, "remainingTime", return_value=248_500):
            pausa.trigger()
        self.assertEqual(pausa.text(), "Riprendi")
        self.assertNotEqual(self.app.tray.icon().cacheKey(), chiave_icona)
        grigia = self.app.tray.icon().pixmap(96, 96).toImage()
        self.assertEqual(grigia.size(), originale.size())
        for y in range(grigia.height()):
            for x in range(grigia.width()):
                r, g, b, alfa = grigia.pixelColor(x, y).getRgb()
                self.assertEqual((r, g, b), (r, r, r))
                self.assertEqual(alfa, originale.pixelColor(x, y).alpha())
        self.assertFalse(self.app.timer.isActive())
        self.assertIn("Promemoria sospesi", self.app.tray.toolTip())
        self.app.timer.timeout.emit()
        self.assertFalse(self.app.finestra.isVisible())
        self.suono.assert_not_called()

        anteprima.trigger()
        self.assertTrue(self.app.finestra.isVisible())
        self.suono.assert_called_once()
        self.app.pulsante.click()
        pausa.trigger()
        self.assertEqual(pausa.text(), "Sospendi")
        self.assertEqual(self.app.tray.icon().cacheKey(), chiave_icona)
        self.assertEqual(self.app.timer.interval(), 248_500)
        self.assertIn("tra 4 min 09 s", self.app.tray.toolTip())
        self.app.timer.timeout.emit()
        self.assertEqual(self.app.timer.interval(), 15 * 60 * 1000)
        self.assertEqual(self.suono.call_count, 2)

        pausa.trigger()
        intervallo.trigger()
        self.app.dialogo.setIntValue(7)
        self.app.dialogo.accept()
        self.assertFalse(self.app.timer.isActive())
        self.assertEqual(self.preferenze.read_text(encoding="utf-8"), "7\n")
        pausa.trigger()
        self.assertEqual(self.app.timer.interval(), 7 * 60 * 1000)


if __name__ == "__main__":
    unittest.main()
