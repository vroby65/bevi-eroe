# Bevi, eroe!

> La tua missione, se l’accetti, è finire quel bicchiere. 💧

<p align="center">
  <img src="illustrazioni/goccia.png" width="380" alt="Una goccia con il mantello rosso vola sopra la scrivania portando un bicchiere d’acqua">
</p>

**Bevi, eroe!** è il promemoria per chi si siede al computer «solo cinque minuti» e ritrova il bicchiere ancora pieno due ore dopo. Ogni **15 minuti** suona e fa comparire una delle dieci vignette, in ordine casuale e senza ripetizioni consecutive.

## 🚀 Installa il promemoria

Usa una sessione X11 con un’area di notifica compatibile con XEmbed, come MATE o Openbox con AI Bar. Lo script è pensato per Linux Mint, Ubuntu e Debian.

```sh
git clone https://github.com/vroby65/bevi-eroe.git
cd bevi-eroe
./installa
```

Lo script usa `sudo` per installare eventuali dipendenze di sistema e installa l’app nel tuo account. Bevi, eroe! si avvia al prossimo accesso. Per avviarlo subito, esegui `~/.local/bin/bevi-eroe`.

## 💧 La goccia è il tuo quartier generale

Fai clic sulla goccia nell’area di notifica.

- **Intervallo** cambia il tempo tra un sorso e l’altro e ricorda la tua scelta.
- **Mostra vignetta** chiama subito un rinforzo.
- **Esci** manda la goccia a riposo.

Quando arriva il promemoria, prendi il bicchiere e premi **ok bevo** per chiudere la vignetta. Nessuno ti interroga. A parte il gatto, forse.

## 🎭 Quattro rinforzi in azione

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

## Aggiornamento

Esegui `git pull` e poi `./installa` dalla cartella del progetto. Se l’app è aperta, esci dal menu della goccia e avviala di nuovo.
