#!/usr/bin/env bash
# Controllo del budget di prestazioni sull'output di Hugo (prima di Pagefind).
# Uso: bash scripts/budget.sh [cartella]   (predefinita: public)
# Esce con 1 se una regola è violata.
set -euo pipefail

DIR="${1:-public}"
ORIGINE="https://ahwal-ar-rijal.github.io"
MAX_SCHEDA=14336   # HTML + CSS di una scheda, gzip -9
MAX_STYLE=10240    # CSS inline, byte
errori=0

gz() { gzip -9c "$1" | wc -c | tr -d ' '; }
fallo() { echo "ERRORE: $*"; errori=$((errori + 1)); }

[ -d "$DIR" ] || { echo "Cartella $DIR assente: eseguire prima hugo --minify --gc"; exit 1; }

echo "== Pagine (byte / gzip -9) =="
while IFS= read -r f; do
  printf '%8d  %7d  %s\n' "$(wc -c <"$f")" "$(gz "$f")" "${f#"$DIR"/}"
done < <(find "$DIR" -name '*.html' | sort)

echo
echo "== Schede: HTML + CSS compressi <= $MAX_SCHEDA =="
n=0
while IFS= read -r f; do
  n=$((n + 1))
  tot=$(gz "$f")
  # Eventuali fogli di stile collegati si sommano all'HTML.
  for css in $(grep -o '<link[^>]*rel="\?stylesheet[^>]*>' "$f" | grep -o 'href="\?[^" >]*' | sed 's/href="\?//'); do
    [ -f "$DIR$css" ] && tot=$((tot + $(gz "$DIR$css")))
  done
  if [ "$tot" -gt "$MAX_SCHEDA" ]; then fallo "$f: $tot byte > $MAX_SCHEDA"; else echo "ok  $tot  ${f#"$DIR"/}"; fi
done < <(find "$DIR/persone" -mindepth 2 -name index.html 2>/dev/null | sort)
[ "$n" -gt 0 ] || fallo "nessuna scheda trovata in $DIR/persone/"

echo
echo "== CSS inline <= $MAX_STYLE byte =="
while IFS= read -r f; do
  s=$(sed -n 's/.*<style>\(.*\)<\/style>.*/\1/p' "$f" | wc -c | tr -d ' ')
  [ "$s" -gt "$MAX_STYLE" ] && fallo "$f: CSS inline $s byte > $MAX_STYLE"
done < <(find "$DIR" -name '*.html')
echo "ok  $(sed -n 's/.*<style>\(.*\)<\/style>.*/\1/p' "$DIR/index.html" | wc -c | tr -d ' ') byte"

echo
echo "== Nessun JavaScript fuori da /cerca/ =="
js=$(grep -l -i '<script' $(find "$DIR" -name '*.html' -not -path "$DIR/cerca/*") 2>/dev/null || true)
if [ -n "$js" ]; then fallo "JavaScript in: $js"; else echo "ok"; fi

echo
echo "== Nessuna risorsa da domini esterni =="
# Attributi che caricano risorse: src, srcset, href di <link> (non canonical), url() e @import nel CSS.
ext=$(find "$DIR" -name '*.html' -print0 | xargs -0 grep -o -i -E \
  '(src|srcset)="?https?://[^" >]+|<link [^>]*href="?https?://[^" >]+|url\((["'"'"'])?https?://[^)]+|@import' 2>/dev/null \
  | grep -v -E "rel=\"?canonical|$ORIGINE" || true)
if [ -n "$ext" ]; then fallo "risorse esterne:"; echo "$ext"; else echo "ok"; fi

echo
echo "== Font =="
for f in "$DIR"/fonts/*.woff2; do printf '%8d  %s\n' "$(wc -c <"$f")" "${f#"$DIR"/}"; done

echo
if [ "$errori" -gt 0 ]; then echo "Budget superato: $errori errori."; exit 1; fi
echo "Budget rispettato."
