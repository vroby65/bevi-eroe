# Bevi, eroe!

Un promemoria per bere acqua sul desktop Linux. Ogni 15 minuti mostra una vignetta e riproduce un breve suono. Le dieci vignette compaiono in ordine casuale, senza ripetizioni consecutive.

## Installazione

Usa una sessione X11 con un’area di notifica compatibile con XEmbed, come MATE o Openbox con AI Bar. Lo script è pensato per Linux Mint, Ubuntu e Debian.

```sh
git clone https://github.com/vroby65/bevi-eroe.git
cd bevi-eroe
./installa
```

Lo script usa `sudo` per installare eventuali dipendenze di sistema e installa l’app nel tuo account. Bevi, eroe! si avvia al prossimo accesso. Per avviarlo subito, esegui `~/.local/bin/bevi-eroe`.

## Uso

Fai clic sulla goccia nell’area di notifica e scegli **Intervallo** per cambiare i minuti tra un promemoria e l’altro. La scelta resta salvata anche dopo un riavvio. Dal menu puoi anche scegliere **Mostra vignetta** o **Esci**. Per chiudere una vignetta, premi **ok bevo**.

Per aggiornare l’app, esegui `git pull` e poi `./installa` dalla cartella del progetto. Se l’app è aperta, esci dal menu della goccia e avviala di nuovo.
