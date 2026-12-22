# Aḥwāl ar-riǧāl — sito statico

## Scopo
Sito in italiano con schede su persone di scienza: ciò che risulta dalle fonti, con grado di attendibilità. Nessun verdetto del sito.

## Stack
Hugo (Go), senza Node. HTML e CSS scritti a mano. Zero JavaScript sulle pagine di contenuto. Nessuna richiesta a domini esterni. Deploy: GitHub Actions → GitHub Pages.

## Design
- Direzione «edizione manoscritta»: carta e inchiostro, rubricatura, stella a otto punte; logo ر in `scripts/logo.py`.
- Animazioni solo in CSS, tutte spente con `prefers-reduced-motion: reduce`; nessuna sull'elemento LCP al primo caricamento.
- Il nome del sito alterna DIN 31635 e arabo solo nella pagina (CSS); il `<title>` resta fisso.

## Regole di contenuto
- Italiano di registro alto; trascrizione dell'arabo in DIN 31635, uniforme in tutto il sito.
- Passi coranici e ḥadīṯ solo in arabo, senza traduzione a fianco. Le fatāwá in arabo con il senso in italiano.
- Ogni affermazione porta un grado: D documentato, A attribuito (da didascalia, titolo o screenshot), P di parte. Ciò che non è stato trovato non si scrive.
- Ogni voce ha il link alla fonte.
- Giudizi nominativi solo se il testo nomina la persona; un responso condizionato porta la domanda accanto.

## Budget di prestazioni (da non superare)
- Pagina scheda: HTML + CSS ≤ 14 KB compressi; CSS critico inline ≤ 10 KB.
- Font: solo woff2 propri, sottoinsieme latino esteso + arabo, `font-display: swap`; stack di sistema come ripiego.
- Nessun tracker, nessun CDN, nessuna immagine non necessaria.

## Repository e deploy
- `ahwal-ar-rijal/ahwal-ar-rijal.github.io`, branch `main`; sito: https://ahwal-ar-rijal.github.io (alla radice).
- Pages Source = GitHub Actions (già impostato). Il deploy parte solo dal workflow.

## Convenzioni
- Una scheda = un file `content/persone/<slug>.md`, creato con `hugo new persone/<slug>.md` (modello in `archetypes/persone.md`).
- Commit piccoli, uno per traguardo. Non toccare `.github/workflows/` senza dirlo.
- Prima di aggiungere una dipendenza, chiedere.