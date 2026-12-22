# Aḥwāl ar-riǧāl — Le condizioni degli uomini

Sito statico in italiano con schede su persone di scienza: ciò che risulta dalle fonti, con il grado di attendibilità di ogni affermazione (D documentato, A attribuito, P di parte). Nessun verdetto del sito. Criteri in [/metodo/](https://ahwal-ar-rijal.github.io/metodo/).

Pubblicato su https://ahwal-ar-rijal.github.io con Hugo e GitHub Pages. Animazioni solo in CSS (spente con «riduci movimento»), nessun JavaScript sulle pagine di contenuto (solo `/cerca/` carica Pagefind), nessuna richiesta a domini esterni, nessun tracker né cookie.

## Comandi

```sh
hugo server                  # anteprima locale su http://localhost:1313
hugo --minify --gc           # build in public/
bash scripts/budget.sh       # controllo del budget sull'output (lo stesso del CI)
pagefind --site public       # indice di ricerca (facoltativo in locale)
```

Hugo 0.172.4 (versione fissata in `.github/workflows/pages.yml`). Ogni push su `main` ricostruisce e pubblica il sito.

## Struttura

```
content/
  _index.md              home: elenco alfabetico con filtro per iniziale
  metodo.md              criteri e legenda dei gradi
  cerca.md               ricerca Pagefind
  persone/<slug>.md      una scheda per file
layouts/
  baseof.html, home.html, page.html, cerca.html, 404.html
  persone/page.html      layout della scheda
  _partials/             head (CSS inline, canonical, Open Graph), testata, piede
  _shortcodes/           grado, ar, fonte
  _markup/               render dei titoli
assets/css/main.css      unico foglio di stile, minificato e inserito inline
static/fonts/            Noto Serif e Amiri in woff2 (sottoinsiemi) con licenze OFL
scripts/
  budget.sh              fa fallire il build se si superano i limiti
  sottoinsiemi.py        rigenera i woff2 (fonttools, solo in sviluppo)
  logo.py                rigenera logo e favicon dalla ر di Amiri (fonttools)
archetypes/persone.md    modello di scheda
.github/workflows/       build e pubblicazione
```

## Una scheda

Nuova scheda: `hugo new persone/nome-cognome.md` crea il file dal modello `archetypes/persone.md`.

Front matter: `title` (DIN 31635), `title_ar`, `ricerca` (forma senza diacritici), `alias`, `ruolo`, `aggiornata`, `fonti` (elenco di `testo` in Markdown e `url` facoltativo), `chiusa` facoltativa.

```md
### Titolo della voce {{< grado "A" >}}
Testo con {{< ar >}}نص عربي{{< /ar >}} e {{< fonte url="https://…" >}}la fonte{{< /fonte >}}.
```

## Budget

Scheda ≤ 14 KB compressi tra HTML e CSS; CSS inline ≤ 10 KB; nessun `<script>` fuori da `/cerca/`; nessuna risorsa da altri domini. Il controllo è in `scripts/budget.sh` e gira nel CI prima della pubblicazione.

## Dominio personalizzato (non attivo)

Per usare un dominio proprio: configurare il DNS, impostare il dominio in Settings → Pages → Custom domain, aggiornare `baseURL` in `hugo.toml` e `ORIGINE` in `scripts/budget.sh`. Con la pubblicazione da GitHub Actions è l'impostazione in Settings a contare: il file `CNAME` viene ignorato, e lo si può tenere solo come promemoria.

```
# static/CNAME — non creato; contenuto previsto, una sola riga:
# www.esempio.it
```
