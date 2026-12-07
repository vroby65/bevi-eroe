#!/usr/bin/python3
from pathlib import Path
import sys

import gi

from promemoria import (
    MASSIMO_MINUTI, MILLISECONDI_AL_MINUTO, RISORSE, leggi_intervallo, prossima_vignetta,
    TOOLTIP_SOSPESO, tooltip_prossima_bevuta,
)

gi.require_version("GdkPixbuf", "2.0")
gi.require_version("Gtk", "3.0")
from gi.repository import GdkPixbuf, Gio, GLib, Gtk


SUONO = "/usr/share/sounds/freedesktop/stereo/message-new-instant.oga"
PREFERENZE = Path(GLib.get_user_config_dir()) / "bevi-eroe" / "intervallo"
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
        self.microsecondi_in_pausa = None
        self.minuti = leggi_intervallo(PREFERENZE)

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

        self.icona_tray = GdkPixbuf.Pixbuf.new_from_file(icona)
        self.icona_tray_sospesa = self.icona_tray.copy()
        self.icona_tray.saturate_and_pixelate(self.icona_tray_sospesa, 0, False)
        self.tray = Gtk.StatusIcon.new_from_pixbuf(self.icona_tray)
        self.tray.set_title("Bevi, eroe!")
        self.tray.connect("activate", self.mostra_menu)
        self.tray.connect("popup-menu", self.mostra_menu)
        self.menu = Gtk.Menu()
        self.voce_intervallo = Gtk.MenuItem()
        self.voce_intervallo.connect("activate", self.modifica_intervallo)
        prova = Gtk.MenuItem(label="Mostra vignetta")
        prova.connect("activate", self.avvisa)
        self.voce_pausa = Gtk.MenuItem(label="Sospendi")
        self.voce_pausa.connect("activate", self.sospendi_o_riprendi)
        esci = Gtk.MenuItem(label="Esci")
        esci.connect("activate", lambda _: self.quit())
        for voce in (self.voce_intervallo, prova, self.voce_pausa, esci):
            self.menu.append(voce)
        self.menu.show_all()
        self.reimposta_timer()
        GLib.timeout_add_seconds(1, self.aggiorna_tooltip)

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

    def ferma_timer(self):
        if self.timer is not None:
            GLib.source_remove(self.timer)
            self.timer = None

    def avvia_timer(self):
        self.timer = GLib.timeout_add(self.minuti * MILLISECONDI_AL_MINUTO, self.avvisa)

    def reimposta_timer(self):
        self.ferma_timer()
        if self.microsecondi_in_pausa is None:
            self.avvia_timer()
        else:
            self.microsecondi_in_pausa = self.minuti * MILLISECONDI_AL_MINUTO * 1000
        self.voce_intervallo.set_label(f"Intervallo · {self.minuti} min…")
        self.aggiorna_tooltip()

    def fonte_timer(self):
        return GLib.MainContext.default().find_source_by_id(self.timer)

    def sospendi_o_riprendi(self, _voce):
        if self.microsecondi_in_pausa is None:
            self.microsecondi_in_pausa = max(0, self.fonte_timer().get_ready_time()
                                               - GLib.get_monotonic_time())
            self.ferma_timer()
            self.voce_pausa.set_label("Riprendi")
            self.tray.set_from_pixbuf(self.icona_tray_sospesa)
        else:
            self.avvia_timer()
            # Solo la prima scadenza usa il tempo congelato.
            self.fonte_timer().set_ready_time(
                GLib.get_monotonic_time() + self.microsecondi_in_pausa
            )
            self.microsecondi_in_pausa = None
            self.voce_pausa.set_label("Sospendi")
            self.tray.set_from_pixbuf(self.icona_tray)
        self.aggiorna_tooltip()

    def aggiorna_tooltip(self):
        if self.microsecondi_in_pausa is not None:
            self.tray.set_tooltip_text(TOOLTIP_SOSPESO)
        else:
            microsecondi = self.fonte_timer().get_ready_time() - GLib.get_monotonic_time()
            secondi = (microsecondi + 999_999) // 1_000_000
            self.tray.set_tooltip_text(tooltip_prossima_bevuta(secondi))
        return GLib.SOURCE_CONTINUE

    def avvisa(self, _voce=None):
        self.ultima_vignetta = prossima_vignetta(self.vignette_rimanenti, self.ultima_vignetta)
        file, battuta = self.ultima_vignetta
        self.vignetta.set_from_pixbuf(GdkPixbuf.Pixbuf.new_from_file(str(RISORSE / file)))
        self.didascalia.set_text(battuta)
        self.finestra.present()
        self.pulsante.grab_focus()
        Gio.Subprocess.new(("/usr/bin/paplay", SUONO), Gio.SubprocessFlags.NONE)
        return GLib.SOURCE_CONTINUE


if __name__ == "__main__":
    sys.exit(Promemoria().run(sys.argv))
