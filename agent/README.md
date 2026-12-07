# Bevi, eroe!

Promemoria per Openbox con AI Bar e MATE su X11, Windows, macOS e Linux Wayland. L’edizione X11 usa Python di sistema, GTK 3 tramite PyGObject, il vassoio XEmbed e `paplay` con il segnale di sistema `message-new-instant.oga`. La beta usa PySide6 e la riproduzione audio di Qt. La goccia usa il vassoio nativo di Windows, la barra dei menu di macOS o StatusNotifierItem su Linux.

- `bevi_eroe.py` è il punto di ingresso dell’edizione X11. `bevi_eroe_qt.py` avvia la beta dalla cartella del progetto con `python bevi_eroe_qt.py` dopo aver installato `requirements-qt.txt` in un ambiente virtuale.
- `promemoria.py` contiene il catalogo delle vignette, la loro rotazione e la lettura delle preferenze, condivisi dalle due edizioni.
- `illustrazioni/` contiene i dieci pannelli e l’icona della goccia. I pannelli hanno la stessa dimensione per mantenere stabile il layout.
- `risorse/` contiene il segnale audio della beta, il carattere del popup, le icone per i pacchetti Windows e macOS e i testi delle licenze.
- `test_bevi_eroe.py` verifica il timer predefinito, il cambio di intervallo dal menu, il salvataggio, l’ordine casuale delle vignette senza ripetizioni consecutive, la richiesta di riproduzione audio e la chiusura del popup con «ok bevo».
- `installa` copia lo script e le immagini in `~/.local/share/bevi-eroe` o nell’equivalente percorso XDG. Il collegamento `~/.local/bin/bevi-eroe` punta allo script installato. L’avvio al login usa `~/.config/autostart/bevi-eroe.desktop` o l’equivalente percorso XDG, con quel collegamento come `Exec`.

L’identificatore D-Bus di `Gtk.Application` mantiene una sola istanza nella sessione. Il timer parte al login e continua mentre il popup è chiuso. Entrambi i clic sulla goccia aprono il menu con «Intervallo», «Mostra vignetta», «Sospendi»/«Riprendi» ed «Esci». La scelta dell’intervallo in minuti si salva in `~/.config/bevi-eroe/intervallo` o nell’equivalente percorso XDG. L’intervallo iniziale è 15 minuti. Una modifica salvata reimposta il conto alla rovescia, che non riparte finché la pausa è attiva. La goccia diventa grigia durante la pausa, conservando la trasparenza, e torna a colori alla ripresa. In entrambe le edizioni la pausa congela il tempo rimanente, non si salva al riavvio e non blocca «Mostra vignetta».

Esegui il test dalla radice del progetto.

```sh
PYTHONDONTWRITEBYTECODE=1 NO_AT_BRIDGE=1 GIO_USE_VFS=local xvfb-run -a dbus-run-session -- /usr/bin/python3 -m unittest -v test_bevi_eroe
QT_QPA_PLATFORM=offscreen python -m unittest -v test_bevi_eroe_qt
```

Nella sessione grafica, verifica che sia visibile la goccia nella tray. Fai clic e scegli «Intervallo» per controllare i minuti. Seleziona «Mostra vignetta» per sentire il segnale e verificare «ok bevo». Su Openbox usa `/usr/lib/x86_64-linux-gnu/openbox-xdg-autostart --list Openbox` per verificare la voce abilitata «Bevi, eroe!».

La beta si avvia manualmente. L’edizione Qt usa un blocco per account e condivide il file dell’intervallo con l’edizione GTK su Linux. Durante le prove va tenuta aperta una sola edizione. Il flusso GitHub Actions `Pacchetti beta` esegue i test Qt e crea gli archivi portatili ai tag `v*-beta.*`.

Su macOS, il menu della goccia è gestito da Cocoa e il pacchetto `.app` imposta `LSUIElement` per l’avvio nella barra dei menu. Il flusso verifica l’architettura, la firma locale e l’avvio dopo l’estrazione per Apple Silicon e Intel. Per pubblicare, prepara una prerelease in bozza per il tag prima di inviarlo. Il flusso allega i pacchetti e pubblica la bozza quando tutte le verifiche passano.

Aggiorna questa guida quando cambiano dipendenze, punti di ingresso, risorse o comandi di verifica.

## Illustrazioni

Le dieci vignette sono state create con ImageGen integrato. Di seguito è riportata la traduzione del testo comune, in cui veniva inserita la descrizione della scena.

> Disegna una singola vignetta umoristica da giornale in formato orizzontale 3:2 per un piccolo promemoria da scrivania chiamato Bevi, eroe. [Scena] Vignetta originale inchiostrata a mano, con contorni molto spessi blu notte, forme grandi ed espressive, sfondi semplici, colori piatti e vivaci e una leggera retinatura d’epoca. Centra il soggetto lasciando spazio intorno, così che rimanga leggibile a 380 pixel di larghezza. Estendi l’illustrazione fino ai bordi. Evita parole, scritte, nuvolette, cornici, loghi e filigrane.

- `gatto.png` — Un gatto rosso e tondo, indignato, con una minuscola parrucca da giudice e una toga nera, batte il martelletto sulla scrivania e indica severo un bicchiere trasparente pieno d’acqua. Il suo viso è assurdamente serio. Sfondo crema e giallo calendula, acqua ciano brillante.
- `cactus.png` — Un minuscolo cactus in vaso con occhiali da sole neri si rilassa su una sdraio in miniatura e brinda sfrontato a chi lo guarda con un bicchiere d’acqua sproporzionatamente grande. Sfondo turchese solare e vaso color albicocca.
- `goccia.png` — Una coraggiosa goccia azzurra con un mantello rosso acceso trasporta eroicamente un grande bicchiere d’acqua sopra una città fatta di articoli da ufficio. Posa di volo esagerata, sfondo crema e celeste con raggi di sole.
- `polpo.png` — Un polpo viola d’ufficio, trafelato, si destreggia con otto braccia tra telefono, scartoffie e una sveglia da scrivania che squilla. Tiene il grande bicchiere d’acqua in primo piano. Occhi buffi e spalancati, ufficio corallo e lavanda chiaro.
- `pinguino.png` — Un cameriere pinguino rotondo con papillon e monocolo presenta un bicchiere d’acqua scintillante su un vassoio d’argento in un ristorante igloo assurdamente elegante. Espressione impassibile e fiera, colori blu ghiaccio e giallo burro.
- `drago.png` — Un draghetto verde lime con piccole corna e un’aria imbarazzata si scola un alto bicchiere d’acqua dopo aver bruciato per sbaglio il toast con una fiammella. Cucina color pesca con tocchi blu e verdi. Il toast annerito è su un piatto.
- `bradipo.png` — Un allegro bradipo peloso allunga il braccio con comica lentezza verso un grande bicchiere d’acqua proprio davanti a lui. Si vede un solo braccio lungo e un sorriso esageratamente determinato. Salotto verde menta con tocchi giallo oro.
- `robot.png` — Un simpatico robot rétro squadrato, con un simbolo rosso di batteria scarica sul petto, indica con insistenza un grande bicchiere d’acqua accanto a una piccola base di ricarica vuota. Sopracciglia alzate, viso amichevole e officina azzurro polvere e arancione.
- `anatra.png` — Una fiera paperella di gomma gialla con un minuscolo cappello da ammiraglio galleggia in una bacinella blu e punta un cannocchiale giocattolo verso un grande bicchiere d’acqua su un ripiano asciutto. La paperella è comicamente seria. Bagno blu marino e rosa pallido, con schizzi e linee di movimento.
- `aliena.png` — Una minuscola aliena verde menta con due antenne corte, a bordo di un disco volante rosso, osserva meravigliata un grande bicchiere d’acqua sul piano della cucina e lo studia con una lente d’ingrandimento. Sorride incuriosita. Dalla finestra si vede il cielo notturno blu viola, con tocchi ciano elettrico e rosa.
