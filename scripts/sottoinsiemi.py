"""Genera i sottoinsiemi woff2 dei font del sito.

Strumento di sviluppo, non usato dal build: i file prodotti sono committati in
static/fonts/. Richiede fonttools e brotli (pip install --user fonttools brotli).

Uso: python scripts/sottoinsiemi.py <cartella con i ttf originali> [georgia.ttf]

Attesi nella cartella: NotoSerif.ttf, NotoSerif-Italic.ttf (variabili wdth,wght,
da google/fonts ofl/notoserif) e Amiri-Regular.ttf (aliftype/amiri 1.003).
Se si passa anche Georgia, stampa i valori per il font di ripiego metrico.
"""
import io
import sys
from pathlib import Path

from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from fontTools import subset

OUT = Path(__file__).resolve().parent.parent / "static" / "fonts"

# Latino di base, Latin-1, Latin Extended-A, punteggiatura, più i segni della DIN 31635.
LATINO = (
    list(range(0x20, 0x7F)) + list(range(0xA0, 0x100)) + list(range(0x100, 0x180))
    + [0x1E6, 0x1E7]                      # Ǧ ǧ
    + list(range(0x2BB, 0x2C0)) + [0x2C6, 0x2DC]  # ʻ ʼ ʽ ʾ ʿ ˆ ˜
    + [0x300, 0x301, 0x302, 0x303, 0x304, 0x306, 0x307, 0x308, 0x323, 0x32E, 0x331]
    + [0x1E0C, 0x1E0D, 0x1E0E, 0x1E0F,   # Ḍ ḍ Ḏ ḏ
       0x1E24, 0x1E25, 0x1E2A, 0x1E2B,   # Ḥ ḥ Ḫ ḫ
       0x1E62, 0x1E63, 0x1E6C, 0x1E6D,   # Ṣ ṣ Ṭ ṭ
       0x1E6E, 0x1E6F, 0x1E92, 0x1E93]   # Ṯ ṯ Ẓ ẓ
    + list(range(0x2010, 0x2027)) + [0x2030, 0x2039, 0x203A, 0x20AC, 0x2122, 0x2212]
)
DIN = "āīūĀĪŪḥṣḍṭẓġḫšṯḏǧḤṢḌṬẒĠḪŠṮḎǦʿʾ"

ARABO = (
    [0x20, 0xA0, 0xFDFA] + list(range(0x600, 0x700))  # ﷺ incluso
    + list(range(0x200C, 0x2010)) + [0x2018, 0x2019, 0x201C, 0x201D, 0x2026, 0x25CC]
)


# Feature necessarie alla forma delle lettere arabe e alla vocalizzazione.
FEATURE_ARABE = ["ccmp", "locl", "isol", "init", "medi", "fina", "rlig", "calt", "liga",
                 "mark", "mkmk", "curs", "kern"]


def sottoinsieme(font, unicodes, nome, feature=None):
    opz = subset.Options()
    opz.flavor = "woff2"
    opz.hinting = False
    opz.desubroutinize = True
    opz.name_IDs = [0, 1, 2, 3, 4, 5, 6]
    opz.notdef_outline = True
    opz.layout_features = feature or ["kern", "liga", "ccmp", "locl", "mark", "mkmk", "calt"]
    s = subset.Subsetter(options=opz)
    s.populate(unicodes=unicodes)
    s.subset(font)
    dest = OUT / nome
    font.flavor = "woff2"
    font.save(dest)
    return dest


def noto(src, nome):
    f = TTFont(src)
    f = instancer.instantiateVariableFont(f, {"wdth": 100, "wght": (400, 700)})
    buf = io.BytesIO()
    f.save(buf)  # ricarica: il gvar istanziato non si sottopone bene in memoria
    buf.seek(0)
    return sottoinsieme(TTFont(buf), LATINO, nome)


def verifica(path, testo):
    cmap = TTFont(path).getBestCmap()
    manca = [c for c in testo if ord(c) not in cmap]
    print(f"{path.name}: {path.stat().st_size} byte, glifi DIN mancanti: {manca or 'nessuno'}")
    return not manca


def ripiego(noto_src, georgia_src):
    """Valori per @font-face di ripiego su Georgia con le metriche di Noto Serif."""
    campione = "Abū Yaḥyā ʿAbd Allāh al-Idrīsī supervisore della Dār al-Ḥadīṯ di Fès"
    def larghezza(f):
        cmap, hmtx = f.getBestCmap(), f["hmtx"]
        return sum(hmtx[cmap[ord(c)]][0] for c in comuni) / f["head"].unitsPerEm
    n, g = TTFont(noto_src), TTFont(georgia_src)
    comuni = [c for c in campione if ord(c) in n.getBestCmap() and ord(c) in g.getBestCmap()]
    adj = larghezza(n) / larghezza(g)
    upm, hhea = n["head"].unitsPerEm, n["hhea"]
    print(f"size-adjust:{adj*100:.1f}%;ascent-override:{hhea.ascent/upm/adj*100:.1f}%;"
          f"descent-override:{-hhea.descent/upm/adj*100:.1f}%;line-gap-override:0%")


def main():
    src = Path(sys.argv[1])
    OUT.mkdir(parents=True, exist_ok=True)
    ok = verifica(noto(src / "NotoSerif.ttf", "noto-serif.woff2"), DIN)
    ok &= verifica(noto(src / "NotoSerif-Italic.ttf", "noto-serif-italic.woff2"), DIN)
    a = sottoinsieme(TTFont(src / "Amiri-Regular.ttf"), ARABO, "amiri.woff2", FEATURE_ARABE)
    ok &= verifica(a, "أبو يحيى عبد الله الإدريسي الفاسي يُجلَس ﷺ")
    if len(sys.argv) > 2:
        ripiego(src / "NotoSerif.ttf", sys.argv[2])
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
