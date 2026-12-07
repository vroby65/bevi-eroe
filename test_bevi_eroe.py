from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from bevi_eroe import GLib, Gtk, Promemoria
from promemoria import VIGNETTE


class PromemoriaTest(unittest.TestCase):
    def test_promemoria_e_cambio_intervallo_dal_tray(self):
        directory = self.enterContext(TemporaryDirectory())
        preferenze = Path(directory) / "bevi-eroe" / "intervallo"
        self.enterContext(patch("bevi_eroe.PREFERENZE", preferenze))
        app = Promemoria()
        self.assertTrue(app.register())
        ordine = VIGNETTE[1:] + VIGNETTE[:1]
        ordini = iter((ordine[::-1], ordine))

        def mescola(vignette):
            vignette[:] = next(ordini)

        with (
            patch("bevi_eroe.GLib.timeout_add", wraps=GLib.timeout_add) as timer,
            patch("bevi_eroe.GLib.timeout_add_seconds") as timer_tooltip,
            patch("bevi_eroe.GLib.source_remove", wraps=GLib.source_remove) as rimuovi_timer,
            patch.object(app, "mostra_menu") as mostra_menu,
            patch("bevi_eroe.Gio.Subprocess.new") as suono,
            patch("random.shuffle", side_effect=mescola) as mescolamenti,
            patch("random.randrange", return_value=0),
        ):
            app.activate()
            app.activate()
            self.addCleanup(app.finestra.destroy)
            self.addCleanup(app.tray.set_visible, False)
            self.addCleanup(app.ferma_timer)
            timer.assert_called_once_with(15 * 60 * 1000, app.avvisa)
            self.assertIn("Prossima bevuta tra 15 min 00 s", app.tray.get_tooltip_text())
            timer_tooltip.assert_called_once()
            secondi, aggiorna_tooltip = timer_tooltip.call_args.args
            self.assertEqual(secondi, 1)
            timer_iniziale = app.timer
            fonte = GLib.MainContext.default().find_source_by_id(timer_iniziale)
            fonte.set_ready_time(GLib.get_monotonic_time() + 248_500_000)
            self.assertEqual(aggiorna_tooltip(), GLib.SOURCE_CONTINUE)
            self.assertIn("Prossima bevuta tra 4 min 09 s", app.tray.get_tooltip_text())
            self.assertTrue(app.tray.get_visible())
            self.assertFalse(app.finestra.get_visible())
            self.assertEqual(app.pulsante.get_label(), "ok bevo")
            self.assertEqual(len(VIGNETTE), 10)

            app.tray.emit("activate")
            mostra_menu.assert_called_once_with(app.tray)
            voce, anteprima, _, _ = app.menu.get_children()
            self.assertIn("15 min", voce.get_label())
            anteprima.activate()
            self.assertTrue(app.finestra.get_visible())
            aggiorna_tooltip()
            self.assertIn("Prossima bevuta tra 4 min", app.tray.get_tooltip_text())
            didascalie = [app.didascalia.get_text()]
            app.pulsante.clicked()

            voce.activate()
            campo = next(w for w in app.dialogo.get_content_area().get_children()
                         if isinstance(w, Gtk.SpinButton))
            self.assertEqual(campo.get_value_as_int(), 15)
            campo.set_text("7")
            app.dialogo.response(Gtk.ResponseType.OK)
            rimuovi_timer.assert_called_once_with(timer_iniziale)
            self.assertEqual(timer.call_count, 2)
            timer.assert_called_with(7 * 60 * 1000, app.avvisa)
            self.assertEqual(preferenze.read_text(encoding="utf-8"), "7\n")
            self.assertEqual(Promemoria().minuti, 7)
            self.assertIn("Prossima bevuta tra 7 min 00 s", app.tray.get_tooltip_text())

            voce.activate()
            app.dialogo.response(Gtk.ResponseType.CANCEL)
            self.assertEqual(timer.call_count, 2)

            avvisa = timer.call_args.args[1]
            for _ in VIGNETTE:
                self.assertEqual(avvisa(), GLib.SOURCE_CONTINUE)
                self.assertTrue(app.finestra.get_visible())
                pannello = app.vignetta.get_pixbuf()
                self.assertEqual((pannello.get_width(), pannello.get_height()), (380, 252))
                didascalie.append(app.didascalia.get_text())
                app.pulsante.clicked()
                self.assertFalse(app.finestra.get_visible())
            self.assertEqual(suono.call_count, len(VIGNETTE) + 1)
            self.assertEqual(mescolamenti.call_count, 2)

        self.assertEqual(didascalie[:-1], [battuta for _, battuta in ordine])
        self.assertEqual(didascalie[-1], ordine[0][1])

        self.verifica_pausa(app)

    def verifica_pausa(self, app):
        suono = self.enterContext(patch("bevi_eroe.Gio.Subprocess.new"))
        app.minuti = 15
        app.reimposta_timer()

        _, anteprima, pausa, _ = app.menu.get_children()
        timer_iniziale = app.timer
        app.fonte_timer().set_ready_time(GLib.get_monotonic_time() + 248_500_000)
        originale = app.tray.get_pixbuf()
        pausa.activate()
        self.assertEqual(pausa.get_label(), "Riprendi")
        grigia = app.tray.get_pixbuf()
        self.assertNotEqual(grigia.get_pixels(), originale.get_pixels())
        colorati = originale.get_pixels()
        grigi = grigia.get_pixels()
        for y in range(grigia.get_height()):
            for x in range(grigia.get_width()):
                i = y * grigia.get_rowstride() + 4 * x
                r, g, b, alfa = grigi[i:i+4]
                self.assertEqual((r, g, b), (r, r, r))
                self.assertEqual(alfa, colorati[y * originale.get_rowstride() + 4 * x + 3])
        self.assertIsNone(app.timer)
        self.assertIsNone(GLib.MainContext.default().find_source_by_id(timer_iniziale))
        self.assertIn("Promemoria sospesi", app.tray.get_tooltip_text())
        self.assertFalse(app.finestra.get_visible())

        anteprima.activate()
        self.assertTrue(app.finestra.get_visible())
        app.pulsante.clicked()
        suono.assert_called_once()

        pausa.activate()
        self.assertEqual(pausa.get_label(), "Sospendi")
        self.assertEqual(app.tray.get_pixbuf().get_pixels(), originale.get_pixels())
        self.assertIn("tra 4 min 09 s", app.tray.get_tooltip_text())
        self.assertNotEqual(app.timer, timer_iniziale)
        app.fonte_timer().set_ready_time(0)
        contesto = GLib.MainContext.default()
        while suono.call_count == 1 and contesto.pending():
            contesto.iteration(False)
        self.assertEqual(suono.call_count, 2)
        app.aggiorna_tooltip()
        self.assertIn("tra 15 min 00 s", app.tray.get_tooltip_text())

        pausa.activate()
        app.minuti = 7
        app.reimposta_timer()
        self.assertIsNone(app.timer)
        pausa.activate()
        self.assertIn("tra 7 min 00 s", app.tray.get_tooltip_text())


if __name__ == "__main__":
    unittest.main()
