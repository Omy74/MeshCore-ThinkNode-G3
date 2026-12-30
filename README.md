# MeshCore repeater per Elecrow ThinkNode G3 / MeshCore repeater for Elecrow ThinkNode G3

Firmware **repeater MeshCore** per l'Elecrow **ThinkNode G3** (ILM13103D, ESP32-S3 + SX1262), con un workflow per compilarlo online.
**MeshCore repeater** firmware for the Elecrow **ThinkNode G3** (ILM13103D, ESP32-S3 + SX1262), with a workflow to compile it online.

La variante hardware G3 non è ancora nel ramo principale di MeshCore: viene presa dalla pull request [#3570](https://github.com/meshcore-dev/MeshCore/pull/3570). Testata su un G3 reale: si avvia, il nodo è visibile e raggiungibile dagli altri dispositivi, LED e interfaccia web funzionano. Ethernet (DHCP, 100 Mbps), modo Wi-Fi automatico, room server e pagina messaggi funzionano. **Non testata:** la portata radio.
The G3 hardware variant is not yet in MeshCore's main branch: it comes from pull request [#3570](https://github.com/meshcore-dev/MeshCore/pull/3570). Tested on a real G3: it boots, the node is visible and reachable from other devices, LEDs and web interface work. Ethernet (DHCP, 100 Mbps), automatic Wi-Fi mode, room server and messages page work. **Not tested:** radio range.

## Cosa aggiunge / What it adds

- **Coding rate 8** come predefinito (preset EU/UK Narrow 869.618 MHz, SF8, BW 62.5, CR8). / **Coding rate 8** as default (EU/UK Narrow preset).
- **LED:** il LED blu (LoRa) si accende quando il nodo trasmette, il LED LINK quando riceve un pacchetto. / **LEDs:** the blue (LoRa) LED lights up on transmit, the LINK LED on receive.
- **Risparmio energetico:** il G3 repeater (alimentato dalla rete, con interfaccia web) resta sempre acceso; Heltec V3 e V4 OLED conservano il light sleep originale dell’ESP32 con risveglio su ricezione LoRa, attivabile via CLI. / **Power saving:** the mains-powered G3 repeater (with web UI) stays awake; Heltec V3 and V4 OLED retain the upstream ESP32 light sleep with LoRa RX wakeup, selectable via CLI.
- **Ethernet** reale sul G3 (CH390, DHCP), **modo Wi-Fi** (sempre acceso / spento / automatico), **sincronizzazione dell'ora via NTP**, **nomi dei vicini**. / Real **Ethernet** on the G3 (CH390, DHCP), **Wi-Fi mode** (always on / off / automatic), **NTP clock sync**, **neighbor names**.
- **Room Server** per il G3 con **pagina web dei messaggi** (leggere e scrivere), opzionale. / **Room Server** build for the G3 with an optional **web messages page** (read and write).
- **Interfaccia web** (opzionale, solo G3) per stato e configurazione. / **Web interface** (optional, G3 only) for status and configuration.
- **Filtro gruppi Secure** sui repeater G3, V3 e V4 OLED, configurabile da CLI LoRa o seriale e dalla web UI del G3. / **Secure group filter** on G3, V3 and V4 OLED repeaters, configurable through LoRa or serial CLI and the G3 web UI.

## Attenzione: password / Warning: password

Scegli una **password admin tua** in fase di compilazione e **cambiala** se necessario (comando `password NuovaPassword`, controlla con `help`).
Choose **your own admin password** at build time and **change it** if needed (`password NewPassword` command, check with `help`).

## Compila il tuo firmware / Build your own firmware

Non vengono distribuiti binari: il firmware si compila online dal proprio fork. / No binaries are distributed: you build the firmware online from your own fork.

1. Fai un **Fork** di questo repository (devi avere nella radice anche `G3Web.h` e `G3Web.cpp`). / **Fork** this repository (`G3Web.h` and `G3Web.cpp` must stay in the repository root).
2. **Actions → Build repeater → Run workflow**.
3. Scegli la **scheda** (`ThinkNode G3`, `ThinkNode G3 Room Server`, `Heltec V3` o `Heltec V4 OLED`), scrivi **una tua password admin** (solo lettere e numeri) e un nome (vuoto = nome predefinito), poi avvia. / Pick the **board** (`ThinkNode G3`, `ThinkNode G3 Room Server`, `Heltec V3` or `Heltec V4 OLED`), enter **your own admin password** (letters and numbers only) and a name (empty = default name), then run.
   - `link_led_level`: solo G3, polarità del LED LINK, **LOW** (predefinito). / G3 only, LINK LED polarity, **LOW** (default).
   - `web_ui`: includi l'interfaccia web (solo G3, predefinito: sì; ignorato su V3/V4). / include the web interface (G3 only, default: yes; ignored on V3/V4).
   - Solo Room Server / Room Server only: `room_password` (password per entrare nella stanza dall'app; vuota = `hello`), `messages_port` (porta della pagina messaggi, predefinita `8080`, non 80) e `messages_password` (obbligatoria con `web_ui`: 4–32 lettere/numeri, **diversa** dalla password admin e da quella della stanza). / `room_password` (password to join the room from the app; empty = `hello`), `messages_port` (messages page port, default `8080`, not 80) and `messages_password` (required with `web_ui`: 4–32 letters/numbers, **different** from the admin and room passwords).
   - Con `web_ui` disattivato si ottiene un room server semplice, senza Wi-Fi né pagine. / With `web_ui` off you get a plain room server with no Wi-Fi or pages.
4. Con la spunta verde scarica `g3-repeater`, `g3-room-server` (o `v3-repeater`, `v4-repeater`) da *Artifacts*. / When it is green, download `g3-repeater`, `g3-room-server` (or `v3-repeater`, `v4-repeater`) from *Artifacts*.
5. **Cancella l'esecuzione** dal tuo fork: la password resta visibile e finisce nel firmware. / **Delete the run** from your fork: the password stays visible and is embedded in the firmware.

### Heltec V3 (sperimentale / experimental)

Scegliendo `Heltec V3` si compila il ripetitore con coding rate 8, senza WebUI, con risparmio energetico opzionale e ricevitore LoRa attivo, e con filtro gruppi Secure via CLI. Il LED LINK e la polarità sono solo per il G3. **La nuova versione è da collaudare su hardware.** Il flash usa gli stessi indirizzi (`0x0`, `0x8000`, `0x10000`).
Choosing `Heltec V3` builds the repeater with coding rate 8, no WebUI, optional power saving with LoRa reception maintained, and CLI-controlled Secure group filtering. The LINK LED and polarity are G3 only. **The new version requires hardware testing.** Flashing uses the same addresses (`0x0`, `0x8000`, `0x10000`).

### Heltec V4 OLED (sperimentale / experimental)

Scegli `Heltec V4 OLED` per il target nativo MeshCore `heltec_v4_repeater` (non TFT). Stesse funzionalità della V3; il driver radio, l'amplificatore RF e la potenza predefinita della scheda restano invariati. **Da compilare e collaudare su hardware.** Prima del flash verifica dimensione flash e layout della scheda.
Select `Heltec V4 OLED` for the upstream MeshCore target `heltec_v4_repeater` (not TFT). Same features as V3; the board-specific radio driver, RF amplifier and default TX power remain unchanged. **Build and hardware testing pending.** Check the board's flash size and layout before flashing.

## Risparmio energetico Heltec V3/V4 / Heltec V3/V4 power saving

Il G3 repeater resta sempre acceso; il Room Server non cambia. Per i repeater Heltec, i comandi MeshCore originali abilitano il light sleep dell’ESP32 (non deep sleep) quando non c’è lavoro in coda, dopo i primi due minuti dall’avvio. Il SX1262 resta in ricezione: il suo IRQ risveglia l’ESP32 quando arriva un pacchetto; un timer lo risveglia periodicamente per le attività programmate. Il firmware conserva le preferenze esistenti: per attivarlo usa `powersaving on`. Il comportamento va verificato su hardware.
The G3 repeater remains awake; the Room Server is unchanged. For Heltec repeaters, the upstream MeshCore commands enable ESP32 light sleep (not deep sleep) when there is no pending work, after the first two minutes from boot. SX1262 stays in RX: its IRQ wakes the ESP32 on packet reception, and a timer wakes it periodically for scheduled tasks. Existing preferences are preserved; enable with `powersaving on`. Hardware validation is required.

```text
powersaving
powersaving on
powersaving off
```

## Modalità Secure / Secure mode

Solo i repeater G3, Heltec V3 e V4 OLED; il Room Server non cambia. / G3, Heltec V3 and V4 OLED repeaters only; the Room Server is unchanged.

La versione dei repeater conserva il numero MeshCore upstream e aggiunge il suffisso `c` (es. `v1.19.0c`); la data è quella della compilazione (UTC) visibile con `ver`, sul display se presente e nella WebUI G3. / Repeater builds retain the upstream MeshCore version with a `c` suffix (e.g. `v1.19.0c`); the build date (UTC) is shown by `ver`, on the display where present, and in the G3 WebUI.

| Traffico / traffic | Normal | Secure Only |
|---|---|---|
| Gruppi standard / standard groups | ✓ | — |
| Gruppi MeshCore-Secure 1.19.0c / Secure groups | ✓ | ✓ |
| ADVERT (propri e inoltrati) / local and forwarded ADVERT | ✓ | ✓ |
| Messaggi diretti, login, CLI LoRa e risposte / DMs, login, LoRa CLI and replies | ✓ | ✓ |
| Scoperta e diagnostica percorso / discovery and path diagnostics | ✓ | ✓ |

Da seriale o dalla console dell'app ufficiale, dopo il normale login admin remoto / From serial or the official app console after normal remote admin login:

```text
get secure
set secure true
set secure false
```

- `true` = Secure Only; `false` = Normal (default). Nessun riavvio richiesto; scelta salvata in NVS (separata dal filesystem). Per tornare alla modalità predefinita usa `set secure false`. / No restart required; stored in NVS (separate from filesystem). Use `set secure false` to restore the default.
- Sul G3 con web UI, **Configurazione → Filtro gruppi** mostra lo stato e consente di cambiarlo. / On G3 with web UI, **Configuration → Filtro gruppi** shows and switches the mode.
- Gli ADVERT e i limiti di salto/regione, il rilevamento dei loop e il comando `set repeat off` conservano le regole originali. Se si disattiva la ripetizione, non è garantito il transito attraverso quel nodo. / ADVERT, hop/region limits, loop detection and `set repeat off` retain their upstream rules. Turning repeating off disables transit through that node.
- La modalità Secure Only riconosce il **formato** dei pacchetti di gruppo Secure, non verifica autenticità o appartenenza a un canale: il ripetitore non ha le chiavi. I messaggi diretti standard possono transitare, perché indistinguibili dai comandi CLI cifrati; gli altri tipi non necessari (es. raw custom/multipart) sono esclusi. / Secure Only recognizes Secure group **framing**, not authenticity or channel membership: the relay has no keys. Ordinary DMs can transit because they are indistinguishable from encrypted CLI commands; unrelated types (e.g. raw custom/multipart) are excluded.
- Il filtro si applica ai nuovi inoltri; eventuali pacchetti già accodati possono terminare la trasmissione. / The filter applies to new forwarding decisions; previously queued packets may finish transmitting.

## Flash (Windows, esptool)

**Fai prima il backup del firmware originale / Back up the original firmware first:**

```
py -3.12 -m esptool --chip esp32s3 -p COM5 -b 460800 read_flash 0 0x800000 g3_backup.bin
```

Il file deve pesare 8.388.608 byte. / The file must be 8,388,608 bytes.

Poi / Then:

```
py -3.12 -m esptool --chip esp32s3 -p COM5 erase_flash
py -3.12 -m esptool --chip esp32s3 -p COM5 -b 460800 write_flash 0x0 bootloader.bin 0x8000 partitions.bin 0x10000 firmware.bin
```

Cambia `COM5` con la tua porta. Se compare "Failed to connect": tieni premuto BOOT, tocca RST, rilascia BOOT. / Replace `COM5` with your port. If you see "Failed to connect": hold BOOT, tap RST, release BOOT.

Su Python 3.15 esptool non si installa (PyYAML senza pacchetti precompilati): usa Python 3.12. / On Python 3.15 esptool fails to install (no prebuilt PyYAML): use Python 3.12.

Ripristino dell'originale / Restore the original: `write_flash 0 g3_backup.bin`.

## Interfaccia web / Web interface

Solo G3, inclusa se `web_ui` è attivo. Si usa solo in **HTTP sulla rete locale**: non esporla su Internet. / G3 only, included when `web_ui` is on. **HTTP on the local network only**: do not expose it to the Internet.

**Primo avvio / First start**
1. Collegati alla rete Wi-Fi aperta **`Repeater-setup`** e apri `http://192.168.4.1/`. / Join the open Wi-Fi **`Repeater-setup`** and open `http://192.168.4.1/`.
2. Accedi con utente **`admin`** e la password admin del repeater. / Log in as **`admin`** with the repeater admin password.
3. Nella sezione *Wi-Fi* inserisci la tua rete e premi *Salva e riavvia*. / In the *Wi-Fi* section enter your network and press *Salva e riavvia*.
4. Poi la pagina è su `http://meshcore-repeater.local/` (solo Wi-Fi) o all'IP assegnato dal router. / Then the page is at `http://meshcore-repeater.local/` (Wi-Fi only) or the IP your router assigned.

**Cosa si può fare / Features**
- Stato: nome, versione, orologio, radio, potenza, ripetizione, posizione, Wi-Fi, Ethernet, memoria, statistiche e vicini, con **grafici in tempo reale** (rumore di fondo, RSSI, SNR, pacchetti). I grafici non vengono salvati: ripartono a ogni apertura della pagina. / Status: name, version, clock, radio, power, repeat mode, position, Wi-Fi, Ethernet, memory, stats and neighbors, with **live charts** (noise floor, RSSI, SNR, packets). Charts are not stored: they restart each time the page is opened.
- **Ripetizione on/off:** il pulsante *Disattiva/Attiva ripetizione* spegne l'inoltro dei messaggi; il nodo resta attivo, ma non ripete (equivale a `set repeat off`). / **Repeat on/off:** the *Disattiva/Attiva ripetizione* button turns message forwarding off; the node stays up but does not repeat (same as `set repeat off`).
- Configurazione: nome, **radio con menu a tendina** (preset delle regioni come nell'app, frequenza, larghezza di banda, SF, CR, dimensione hash del percorso 1/2/3 byte), potenza TX, posizione, password admin, advert, sincronizzazione dell'ora, riavvio. / Configuration: name, **radio with drop-down menus** (regional presets as in the app, frequency, bandwidth, SF, CR, path hash size 1/2/3 bytes), TX power, position, admin password, advert, clock sync, reboot.
- Console per gli altri comandi (alcuni, come la chiave privata, restano solo da seriale). / Console for other commands (some, like the private key, stay serial-only).
- I parametri radio si applicano dopo il riavvio. / Radio settings apply after a reboot.

**Rete cablata (Ethernet), solo ThinkNode G3 / Wired network (Ethernet), ThinkNode G3 only**
- Il G3 ha un chip Ethernet (CH390) sul connettore RJ45: collega il cavo e il nodo prende un indirizzo con il DHCP. Il led verde del connettore indica 100 Mbps. / The G3 has an Ethernet chip (CH390) on the RJ45 jack: plug the cable and the node gets an address via DHCP. The green LED on the jack means 100 Mbps.
- L'indirizzo si legge nella riga *Ethernet* della pagina, nel router o sulla seriale (`[G3Web] Ethernet: http://...`). Sul cavo il nome `meshcore-repeater.local` non è disponibile: usa l'IP. / Read the address from the *Ethernet* row, from your router or from the serial console (`[G3Web] Ethernet: http://...`). `meshcore-repeater.local` is not available over the cable: use the IP.
- Con il cavo attivo non compare più la rete `Repeater-setup`. / With the cable active the `Repeater-setup` network no longer appears.

**Modo Wi-Fi / Wi-Fi mode**
Nella sezione *Wi-Fi* il menu offre: / The *Wi-Fi* section has a menu with:
- **Sempre acceso / Always on**
- **Sempre spento / Always off**: la pagina resta raggiungibile solo dal cavo (sul G3). Per riattivare il Wi-Fi: reset da 5 secondi. / the page is reachable only over the cable (G3). To bring Wi-Fi back: 5-second reset.
- **Automatico / Automatic** (solo G3 / G3 only): il Wi-Fi si spegne circa 10 s dopo che il cavo ha un IP e si riaccende circa 5 s dopo che lo scolleghi. / Wi-Fi turns off about 10 s after the cable gets an IP and comes back about 5 s after you unplug it.
La scelta resta salvata dopo il riavvio. / The choice is kept across reboots.

**Reset del Wi-Fi / Wi-Fi reset**
- Tieni premuto **Reload** per **5 secondi**: il nodo cancella il Wi-Fi salvato e ricrea `Repeater-setup`. / Hold **Reload** for **5 seconds**: the node clears the saved Wi-Fi and brings `Repeater-setup` back.
- Se la rete salvata non risponde per 45 secondi, `Repeater-setup` riappare da solo. / If the saved network does not answer for 45 seconds, `Repeater-setup` comes back by itself.

**Sicurezza / Security**: accesso con password (blocco temporaneo dopo 5 tentativi sbagliati), protezione contro richieste da altre pagine, HTTP non cifrato. / password login (temporary lockout after 5 wrong attempts), protection against cross-site requests, unencrypted HTTP.

**Ora (NTP) / Clock (NTP)**
- Il nodo non ha batteria per l'orologio: dopo ogni riavvio l'ora è sbagliata. Con Wi-Fi o cavo attivi si sincronizza via **NTP**. Nella sezione *Ora* puoi attivarlo/disattivarlo e indicare **il tuo server NTP** (es. il router di casa). Serve la UDP 123 verso il server. / The node has no clock battery: the time is wrong after each reboot. With Wi-Fi or cable up it syncs via **NTP**. In the *Ora* section you can enable/disable it and set **your own NTP server** (e.g. your home router). UDP 123 to the server is needed.
- L'ora viene solo portata avanti; ricontrollo ogni 6 ore. *Sincronizza ora* usa l'ora del browser. / The time is only moved forward; rechecked every 6 hours. *Sincronizza ora* uses the browser's time.

**Nomi dei vicini / Neighbor names**
- Nell'elenco dei vicini il nome compare quando il nodo ne riceve l'advert. I nomi stanno in RAM e si perdono al riavvio. / The neighbor list shows a name once the node hears its advert. Names are kept in RAM and lost on reboot.
- Le colonne dei vicini: ID del nodo, secondi dall'ultimo ascolto, SNR. / Neighbor columns: node ID, seconds since last heard, SNR.

## Room Server e pagina messaggi / Room Server and messages page

Scegliendo `ThinkNode G3 Room Server` il G3 diventa una stanza MeshCore (nella stessa app si entra con la `room_password`). Con `web_ui` attivo ci sono due pagine **separate**: / Choosing `ThinkNode G3 Room Server` turns the G3 into a MeshCore room (join it from the app with the `room_password`). With `web_ui` on there are two **separate** pages:
- porta **80**: gestione (utente `admin`, password admin), da tenere solo in rete locale. / port **80**: management (user `admin`, admin password), keep it on the local network only.
- porta **`messages_port`** (8080): messaggi (utente `stanza`, password messaggi). Si leggono e si **inviano** messaggi; quelli inviati dal web appaiono scritti dalla stanza, con il nome davanti. Massimo 151 byte. / port **`messages_port`** (8080): messages (user `stanza`, messages password). You can read and **send** messages; web posts appear as written by the room, with the name in front. Max 151 bytes.
- La password dei messaggi si cambia dalla pagina sulla porta 80. / The messages password can be changed from the port-80 page.
- Sono mantenuti gli ultimi 32 messaggi, **solo in RAM**: si perdono al riavvio. / The last 32 messages are kept **in RAM only**: lost on reboot.
- HTTP non cifrato: se la esponi, pubblica solo la porta messaggi, dietro un reverse proxy HTTPS. / Unencrypted HTTP: if you expose it, publish only the messages port, behind an HTTPS reverse proxy.
- Impostazioni già salvate da un firmware precedente prevalgono sulla `room_password` di compilazione: da seriale usa `set guest.password NuovaPassword`. / Settings saved by a previous firmware override the build-time `room_password`: over serial use `set guest.password NewPassword`.
- I messaggi arrivano all'app solo se l'orologio è corretto (vedi NTP). / Messages reach the app only if the clock is right (see NTP).

## Dopo il flash / After flashing

Nome, frequenza e parametri LoRa si cambiano senza ricompilare, dall'interfaccia web, dall'app o dalla console seriale (115200 baud, comando `help`). La seriale resta sempre disponibile per recuperare un nodo configurato male.
Name, frequency and LoRa settings can be changed without rebuilding, from the web interface, the app or the serial console (115200 baud, `help` command). The serial console is always available to recover a misconfigured node.

Uso a tuo rischio. / Use at your own risk.
