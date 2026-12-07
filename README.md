# Bevi, eroe!

> La tua missione, se l’accetti, è finire quel bicchiere. 💧

<p align="center">
  <img src="illustrazioni/goccia.png" width="380" alt="Una goccia con il mantello rosso vola sopra la scrivania portando un bicchiere d’acqua">
</p>

**Bevi, eroe!** è il promemoria per chi si siede al computer «solo cinque minuti» e ritrova il bicchiere ancora pieno due ore dopo. Ogni **15 minuti** suona e fa comparire una delle dieci vignette, in ordine casuale e senza ripetizioni consecutive.

## Prova la beta su Windows, macOS e Linux Wayland

Scarica il pacchetto per il tuo sistema dalla [pagina delle versioni su GitHub](https://github.com/vroby65/bevi-eroe/releases). I pacchetti sono portatili e includono Python e Qt.

| Sistema | Pacchetto | Come avviarlo |
| --- | --- | --- |
| Windows a 64 bit | `Bevi-Eroe-Windows-x64.zip` | Estrai tutto lo ZIP e apri `Bevi-Eroe.exe` nella cartella estratta. |
| macOS con chip Apple (serie M) | `Bevi-Eroe-macOS-Apple-Silicon.zip` | Estrai lo ZIP e apri `Bevi-Eroe.app`. |
| macOS con processore Intel | `Bevi-Eroe-macOS-Intel.zip` | Estrai lo ZIP e apri `Bevi-Eroe.app`. |
| Linux x86_64 con Wayland | `Bevi-Eroe-Linux-x86_64.tar.gz` | Estrai l’archivio e avvia l’eseguibile `Bevi-Eroe` dalla cartella estratta. |

**Windows.** Cerca la goccia nell’area di notifica accanto all’orologio. Se non è visibile, apri il riquadro delle icone nascoste con la freccia verso l’alto.

**macOS.** Cerca la goccia nella barra dei menu in alto. Per scegliere il pacchetto, controlla il chip o il processore in ** → Informazioni su questo Mac**. La beta ha una firma locale e può mostrare un avviso al primo avvio, perché manca la notarizzazione Apple. Se hai scaricato l’app da questa pagina e vuoi aprirla, trovi **Apri comunque** in **Impostazioni di Sistema → Privacy e sicurezza** dopo il primo tentativo. [Guida Apple all’apertura delle app su Mac](https://support.apple.com/it-it/102445)

**Wayland.** Su KDE Plasma cerca la goccia nel vassoio di sistema. Su GNOME serve l’estensione [AppIndicator e KStatusNotifierItem](https://extensions.gnome.org/extension/615/appindicator-support/). Sugli altri desktop il pannello deve supportare StatusNotifierItem. Se il pannello non ha un’area di notifica compatibile, l’app mostra una piccola finestra con il menu della goccia. Il desktop decide dove mostrare il promemoria e quando portarlo in primo piano.

La beta si avvia manualmente. Se usi già l’edizione X11, chiudila dal menu della goccia prima di provare la beta, così ricevi un solo promemoria. Su Linux la beta ritrova l’intervallo già salvato dall’edizione X11.

### Cosa provare

1. Apri **Mostra vignetta** dal menu della goccia. Controlla che l’illustrazione e la battuta siano leggibili, ascolta il suono e chiudi il promemoria con **ok bevo**.
2. Dal menu scegli **Sospendi**: passa da «Prossima bevuta» a «Promemoria sospesi». Con **Riprendi** torna il conto alla rovescia.
3. Imposta un intervallo di **1 minuto** e aspetta il promemoria. Chiudi l’app con **Esci**, riaprila e verifica che abbia ricordato l’intervallo.

Se trovi un problema, [apri una segnalazione su GitHub](https://github.com/vroby65/bevi-eroe/issues/new). Indica la versione di Bevi, eroe!, il sistema operativo e, su Linux, l’ambiente desktop. Aggiungi i passaggi per riprodurlo e, se serve, una schermata.

## Installa l’edizione X11

Usa una sessione X11 con un’area di notifica compatibile con XEmbed, come MATE o Openbox con AI Bar. Lo script è pensato per Linux Mint, Ubuntu e Debian.

```sh
git clone https://github.com/vroby65/bevi-eroe.git
cd bevi-eroe
./installa
```

Lo script usa `sudo` per installare eventuali dipendenze di sistema e installa l’app nel tuo account. Bevi, eroe! si avvia al prossimo accesso. Per avviarlo subito, esegui `~/.local/bin/bevi-eroe`.

## Il menu della goccia

Fai clic sulla goccia nell’area di notifica.

- **Intervallo** cambia il tempo tra un sorso e l’altro e ricorda la tua scelta.
- **Sospendi / Riprendi** ferma i promemoria automatici senza chiudere l’app e riparte dal tempo che mancava. Durante la pausa la goccia diventa grigia. Se cambi l’intervallo durante la pausa, alla ripresa parte un conto alla rovescia nuovo. La pausa vale fino a quando chiudi l’app.
- **Mostra vignetta** chiama subito un rinforzo, anche in pausa.
- **Esci** manda la goccia a riposo.

Quando arriva il promemoria, prendi il bicchiere e premi **ok bevo** per chiudere la vignetta. Nessuno ti interroga. A parte il gatto, forse.

## Quattro rinforzi in azione

<table>
  <tr>
    <td align="center">
      <img src="illustrazioni/gatto.png" width="300" alt="Un gatto in toga batte il martelletto e indica un bicchiere pieno"><br>
      <strong>Il giudice baffuto</strong><br>
      <em>«Obiezione! Quel bicchiere è ancora pieno.»</em>
    </td>
    <td align="center">
      <img src="illustrazioni/cactus.png" width="300" alt="Un cactus con gli occhiali da sole brinda dalla sua sdraio"><br>
      <strong>Il cactus in vacanza</strong><br>
      <em>«Bevo anche io. E sono un cactus!»</em>
    </td>
  </tr>
  <tr>
    <td align="center">
      <img src="illustrazioni/polpo.png" width="300" alt="Un polpo d’ufficio alle prese con telefono e scartoffie tiene un bicchiere d’acqua in primo piano"><br>
      <strong>Il collega tuttofare</strong><br>
      <em>«Otto braccia, zero scuse.»</em>
    </td>
    <td align="center">
      <img src="illustrazioni/drago.png" width="300" alt="Un draghetto beve accanto al toast che ha appena bruciato"><br>
      <strong>Il drago ai fornelli</strong><br>
      <em>«Il toast è cotto. Anch’io, quasi.»</em>
    </td>
  </tr>
</table>

## Aggiornamenti

Per aggiornare l’edizione X11, esegui `git pull` e poi `./installa` dalla cartella del progetto. Se l’app è aperta, esci dal menu della goccia e avviala di nuovo.

Per aggiornare la beta, chiudila dal menu della goccia e scarica il pacchetto della nuova versione. I pacchetti includono Qt e PySide6. Consulta le [licenze dei componenti inclusi](LICENZE.md).
