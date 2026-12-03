#!/usr/bin/python3
from pathlib import Path
import random
import sys

import gi

gi.require_version("GdkPixbuf", "2.0")
gi.require_version("Gtk", "3.0")
from gi.repository import GdkPixbuf, Gio, GLib, Gtk


RISORSE = Path(__file__).resolve().parent / "illustrazioni"
SUONO = "/usr/share/sounds/freedesktop/stereo/message-new-instant.oga"
PREFERENZE = Path(GLib.get_user_config_dir()) / "bevi-eroe" / "intervallo"
MILLISECONDI_AL_MINUTO = 60 * 1000
MASSIMO_MINUTI = GLib.MAXUINT // MILLISECONDI_AL_MINUTO
VIGNETTE = (
    ("gatto.png", "Obiezione! Quel bicchiere è ancora pieno."),
    ("cactus.png", "Bevo anche io. E sono un cactus!"),
    ("goccia.png", "Il mio superpotere? Ricordarmi di bere."),
    ("polpo.png", "Otto braccia, zero scuse."),
    ("pinguino.png", "Acqua della casa. La casa è un igloo."),
    ("drago.png", "Il toast è cotto. Anch’io, quasi."),
    ("bradipo.png", "Sto arrivando. Il bicchiere mi aspetta."),
    ("robot.png", "Batteria all’1%. Inserire un sorso."),
    ("anatra.png", "Capitano, bicchiere a dritta!"),
    ("aliena.png", "Portatemi dal vostro rubinetto."),
)
STILE = b"""
#promemoria { background: transparent; }
#fumetto {
    background: #fff3cc;
    color: #172541;
    border: 3px solid #172541;
    border-radius: 17px;
    padding: 16px;
}
#titolo { font: 900 25pt 'DejaVu Sans'; }
#illustrazione { border: 2px solid #172541; background: #172541; }
#battuta { font: bold 12pt 'DejaVu Sans'; }
#fumetto button {
    background: #79e7eb;
    color: #172541;
    border: 2px solid #172541;
    border-radius: 11px;
    box-shadow: 3px 4px 0 #172541;
    margin: 0 4px 5px 0;
    padding: 8px 26px;
    font: bold 13pt 'DejaVu Sans';
}
#fumetto button:hover { background: #a8f3f5; }
#fumetto button:active { background: #56d4dc; }
"""


class Promemoria(Gtk.Application):
    def __init__(self):
        super().__init__(application_id="io.github.vroby65.BeviEroe")
        self.finestra = None
        self.dialogo = None
        self.vignette_rimanenti = []
        self.ultima_vignetta = None
        self.timer = None
        self.minuti = 15
        try:
            minuti = int(PREFERENZE.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            pass
        else:
            if 1 <= minuti <= MASSIMO_MINUTI:
                self.minuti = minuti

    def do_activate(self):
        if self.finestra is not None:
            return

        icona = str(RISORSE / "goccia-tray.png")
        self.finestra = Gtk.ApplicationWindow(
            application=self, title="Bevi, eroe!", decorated=False,
            resizable=False, skip_taskbar_hint=True, skip_pager_hint=True,
            window_position=Gtk.WindowPosition.CENTER_ALWAYS,
        )
        self.finestra.set_name("promemoria")
        self.finestra.set_icon_from_file(icona)
        self.finestra.set_keep_above(True)
        self.finestra.connect("delete-event", lambda finestra, _: finestra.hide_on_delete())

        contenuto = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=11)
        contenuto.set_name("fumetto")
        titolo = Gtk.Label(label="È l’ora di bere!")
        titolo.set_name("titolo")
        self.vignetta = Gtk.Image()
        bordo = Gtk.Box()
        bordo.set_name("illustrazione")
        bordo.add(self.vignetta)
        self.didascalia = Gtk.Label(wrap=True, max_width_chars=36, justify=Gtk.Justification.CENTER)
        self.didascalia.set_name("battuta")
        self.pulsante = Gtk.Button(label="ok bevo", halign=Gtk.Align.CENTER)
        self.pulsante.connect("clicked", lambda _: self.finestra.hide())
        for elemento in (titolo, bordo, self.didascalia, self.pulsante):
            contenuto.add(elemento)
        self.finestra.add(contenuto)

        stile = Gtk.CssProvider()
        stile.load_from_data(STILE)
        Gtk.StyleContext.add_provider_for_screen(
            self.finestra.get_screen(), stile, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION,
        )
        contenuto.show_all()

        self.tray = Gtk.StatusIcon.new_from_file(icona)
        self.tray.set_title("Bevi, eroe!")
        self.tray.connect("activate", self.mostra_menu)
        self.tray.connect("popup-menu", self.mostra_menu)
        self.menu = Gtk.Menu()
        self.voce_intervallo = Gtk.MenuItem()
        self.voce_intervallo.connect("activate", self.modifica_intervallo)
        prova = Gtk.MenuItem(label="Mostra vignetta")
        prova.connect("activate", self.avvisa)
        esci = Gtk.MenuItem(label="Esci")
        esci.connect("activate", lambda _: self.quit())
        for voce in (self.voce_intervallo, prova, esci):
            self.menu.append(voce)
        self.menu.show_all()
        self.reimposta_timer()

    def mostra_menu(self, icona, tasto=0, ora=0):
        self.menu.popup(None, None, Gtk.StatusIcon.position_menu, icona,
                        tasto, ora or Gtk.get_current_event_time())

    def modifica_intervallo(self, _voce):
        if self.dialogo is not None:
            self.dialogo.present()
            return

        self.dialogo = Gtk.Dialog(application=self, title="Intervallo dei promemoria",
                                  resizable=False, window_position=Gtk.WindowPosition.MOUSE)
        self.dialogo.add_button("Annulla", Gtk.ResponseType.CANCEL)
        self.dialogo.add_button("Salva", Gtk.ResponseType.OK)
        self.dialogo.set_default_response(Gtk.ResponseType.OK)

        campo = Gtk.SpinButton.new_with_range(1, MASSIMO_MINUTI, 1)
        campo.set_numeric(True)
        campo.set_value(self.minuti)
        campo.set_activates_default(True)
        etichetta = Gtk.Label.new_with_mnemonic("Intervallo in _minuti")
        etichetta.set_mnemonic_widget(campo)
        errore = Gtk.Label(label="Impossibile salvare l’intervallo.", no_show_all=True)
        area = self.dialogo.get_content_area()
        area.set_border_width(14)
        area.set_spacing(8)
        for elemento in (etichetta, campo, errore):
            area.add(elemento)
        self.dialogo.connect("response", self.salva_intervallo, campo, errore)
        self.dialogo.show_all()
        campo.grab_focus()

    def salva_intervallo(self, dialogo, risposta, campo, errore):
        if risposta == Gtk.ResponseType.OK:
            campo.update()
            minuti = campo.get_value_as_int()
            if minuti != self.minuti:
                try:
                    PREFERENZE.parent.mkdir(parents=True, exist_ok=True)
                    GLib.file_set_contents(str(PREFERENZE), f"{minuti}\n".encode("ascii"))
                except (OSError, GLib.Error):
                    errore.show()
                    return
                self.minuti = minuti
                self.reimposta_timer()

        dialogo.destroy()
        self.dialogo = None

    def reimposta_timer(self):
        if self.timer is not None:
            GLib.source_remove(self.timer)
        self.timer = GLib.timeout_add(self.minuti * MILLISECONDI_AL_MINUTO, self.avvisa)
        self.voce_intervallo.set_label(f"Intervallo · {self.minuti} min…")
        self.tray.set_tooltip_text(f"Bevi, eroe! · Ogni {self.minuti} min")

    def avvisa(self, _voce=None):
        if not self.vignette_rimanenti:
            self.vignette_rimanenti = list(VIGNETTE)
            random.shuffle(self.vignette_rimanenti)
            if self.vignette_rimanenti[-1] == self.ultima_vignetta:
                indice = random.randrange(len(self.vignette_rimanenti) - 1)
                self.vignette_rimanenti[-1], self.vignette_rimanenti[indice] = (
                    self.vignette_rimanenti[indice], self.vignette_rimanenti[-1]
                )
        self.ultima_vignetta = self.vignette_rimanenti.pop()
        file, battuta = self.ultima_vignetta
        self.vignetta.set_from_pixbuf(GdkPixbuf.Pixbuf.new_from_file(str(RISORSE / file)))
        self.didascalia.set_text(battuta)
        self.finestra.present()
        self.pulsante.grab_focus()
        Gio.Subprocess.new(("/usr/bin/paplay", SUONO), Gio.SubprocessFlags.NONE)
        return GLib.SOURCE_CONTINUE


if __name__ == "__main__":
    sys.exit(Promemoria().run(sys.argv))
