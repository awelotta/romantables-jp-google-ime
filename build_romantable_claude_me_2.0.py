#!/usr/bin/env python3
"""
Make your own romantable.
Does not accept input.

    python3 modify_romantable.py [out.txt]   build the table
    python3 modify_romantable.py --test      build in memory and run self-tests
"""
import re
import sys
from functools import reduce
from itertools import product
from unicodedata import normalize

# keys
# ------------------------------------------------------------------------------------------------
# After changing one, run --test: it lists new ambiguities and the original keys whose
# meaning changed. Moving a row onto an occupied key stops the build with an error.
class Key:
    # SMALL = "q"          # after a kana: its small form (あq = ぁ); before a vowel: qa = ぁ
    N = "g"              # ん
    DAKUTEN = "v"         # shows ゛ while pending (vka = が)
    HANDAKUTEN = "p"     # shows ゜ while pending (pka = か゚)
    CHOONPU = "f"
KEY = Key

# preview
# -------------------------------------------------------------------------------------------------
# chars to show to indicate the following consonant will be small and/or
class Prefix:
    SMALL = "・"
    SMALL_IY = "Ь"  # や・い・ゆ・え・よ, used after -i as in きゃきぃきゅきぇきょ
PREFIX = Prefix
# Unicode, by name
# ------------------------------------------------------------------------------------------------
class Unicode:
    DAKUTEN_FULL = "\u309b"              # ゛ KATAKANA-HIRAGANA VOICED SOUND MARK (full size)
    HANDAKUTEN_FULL = "\u309c"          # ゜ KATAKANA-HIRAGANA SEMI-VOICED SOUND MARK (full size)
    DAKUTEN_COMBINING = "\u3099"        # combining ゙  (the preview z゛ after v + s; not the full-size ゛)
    HANDAKUTEN_COMBINING = "\u309a"     # combining ゚  (か゚ and small pu ㇷ゚)
    SMALL_KO = "\U0001B155"             # KATAKANA LETTER SMALL KO
    SMALL_WI = "\U0001B164"             # KATAKANA LETTER SMALL WI  (small ヰ)
    SMALL_WE = "\U0001B165"             # KATAKANA LETTER SMALL WE  (small ヱ)
    SMALL_WO = "\U0001B166"             # KATAKANA LETTER SMALL WO  (small ヲ, Taiwanese kana)
    SMALL_N = "\U0001B167"              # KATAKANA LETTER SMALL N
    AINU_SMALL_KANA = "ㇰㇱㇲㇳㇴㇵㇶㇷㇸㇹㇺㇻㇼㇽㇾㇿ"     # Katakana Phonetic Extensions
    SMALL_PU = "ㇷ" + HANDAKUTEN_COMBINING             # two code points, so not in the zip below
U = Unicode # watch out for conflicts!

# kana relationships data
# ------------------------------------------------------------------ 
# A kana followed by KEY_SMALL becomes its small form. Same position = same kana.
# TODO: jumps between katakana and hiragana... that's fine I guess.
SMALL_FORM_OF = dict(zip(
    "あいうえおやゆよわつかけ" + "くしすとぬはひふへほむらりるれろ" + "こゐゑをん",
    "ぁぃぅぇぉゃゅょゎっヵヶ" + U.AINU_SMALL_KANA               + U.SMALL_KO + U.SMALL_WI + U.SMALL_WE + U.SMALL_WO + U.SMALL_N,
))
SMALL_FORM_OF["ぷ"] = U.SMALL_PU
SMALL_KANA = set("ぁぃぅぇぉゃゅょゎっヵヶ" + U.AINU_SMALL_KANA + U.SMALL_KO + U.SMALL_WI + U.SMALL_WE + U.SMALL_WO + U.SMALL_N)

VOICED_FORM_OF = dict(zip(
    "かきくけこさしすせそたちつてとはひふへほ",
    "がぎぐげござじずぜぞだぢづでどばびぶべぼ",
))
SEMIVOICED_FORM_OF = dict(zip("はひふへほ", "ぱぴぷぺぽ"))
# after the v key, the next consonant letter previews as the voiced letter + combining ゛
VOICED_LATIN_OF = dict(zip(
    "ksthc",
    "gzdbj",
))

# excludes some y w gyou because it's irregular 
# TODO: there are a few other single code point kana, such as ヷ (but the hiragana one isn't)
KANA_GRID = \
"あかがさざただなはばぱまら\n" + \
"いきぎしじちぢにひびぴみり\n" +  \
"うくぐすずつづぬふぶぷむる\n" + \
"えけげせぜてでねへべぺめえ\n" + \
"おこごそぞとどのほぼぽもよ"


CONSONANTS_LATIN = "kgsztdnhbpmr"
CONSONANT_OF = (
	reduce(lambda x, y: x | y, 
    (dict(zip(段[1:], CONSONANTS_LATIN)) 
    for 段 in KANA_GRID.splitlines())) 
    | {kana: "" for kana in "あいうえお"} 
    | {kana: "y" for kana in "やゆよ"} 
    | {kana: "w" for kana in "わゐゑを"}
)

CONSONANTS_LATIN = list("kgsztdnhbpmwyr")

def vowel_of(kana_string):
    """The vowel kana that ends a kana string (きゃ -> a, か゚ -> a), or None. (TODO incomplete)"""
    KANA_BY_VOWEL = {
        "a": "あかがさざただなはばぱまやらわぁゃゎヵ",
        "i": "いきぎしじちぢにひびぴみりゐぃ𛅤",
        "u": "うくぐすずつづぬふぶぷむゆるぅゅゔㇰ",
        "e": "えけげせぜてでねへべぺめれゑぇヶ𛅥",
        "o": "おこごそぞとどのほぼぽもよろをぉょ𛅦𛅕",
    }
    VOWEL_OF = {kana: vowel for vowel, kanas in KANA_BY_VOWEL.items() for kana in kanas}
    letters = kana_string.replace(U.HANDAKUTEN_COMBINING, "")
    letters = letters.replace(U.DAKUTEN_COMBINING, "")
    # surely I should use a filter for "syllabic" characters...????
    return VOWEL_OF.get(letters[-1])

def small(kana_string: str):
    """Shrink every kana in a string. If no small form exists, no change is made (correct behavior for dakuten)"""
    return "".join(SMALL_FORM_OF.get(k, k) for k in kana_string)
# todo put this in a class later/never
# Consonant preview values


def build(table: dict[str, tuple[str, str]]):
    def put(key, output, pending=""):
        table[key] = (output, pending)

    PLAIN_CONSONANTS_LATIN = [''] + list('kstnhmyrw') # Latin
    VOWELS_LATIN = list('aiueo')
    DIACRITICS_COMBINING = ['', U.DAKUTEN_COMBINING, U.HANDAKUTEN_COMBINING]
    DIACRITICS_FULL = ['', U.DAKUTEN_FULL, U.HANDAKUTEN_FULL]
    あかさ = \
    "あかさたなはまやらわ" + \
    "いきしちにひみ　りゐ" +  \
    "うくすつぬふむゆる　" + \
    "えけせてねへめ　れゑ" + \
    "おこそとのほもよろを"
    AKASA = [c + v for v in VOWELS_LATIN for c in PLAIN_CONSONANTS_LATIN]
    PLAIN_ROMAJI_TO_KANA = dict(zip(AKASA, あかさ))
    del PLAIN_ROMAJI_TO_KANA['yi']
    del PLAIN_ROMAJI_TO_KANA['wu']
    del PLAIN_ROMAJI_TO_KANA['ye']

    
    def kanafy(romaji, diacritic: str):
        """Accepts any full or combining diacritics"""
        combining = dict(zip(DIACRITICS_FULL, DIACRITICS_COMBINING)).get(diacritic, diacritic)
        return normalize('NFC', PLAIN_ROMAJI_TO_KANA[romaji] + combining)


    # case: empty buffer
    # vowel
    put('a', '', 'あ')
    put('i', '', 'い')
    put('u', '', 'う')
    put('e', '', 'え')
    put('o', '', 'お')
    # start with a plain consonant that doesn't convert
    put('ya', '', 'や')
    put('yu', '', 'ゆ')
    put('yo', '', 'よ')
    put('wa', '', 'わ')
    put('wi', '', 'ゐ')
    put('we', '', 'ゑ')
    put('wo', '', 'を')
    # default consonant behavior
    # wait I think I need to do this manually.
    put(KEY.DAKUTEN,    '', U.DAKUTEN_FULL)
    put(KEY.HANDAKUTEN, '', U.HANDAKUTEN_FULL)
    for (c, ㇱ), (全角点, 結合点) in product(
            zip('kstnhmr', 'ㇰㇲっㇴㇷㇺㇽ'), 
            zip(DIACRITICS_FULL, DIACRITICS_COMBINING)):
        put(全角点    + c, '', ㇱ + 結合点) # TODO figure handakuten behavior later


    # --- ん on KEY_N and via some cluster simplification rules
    put(KEY.N, "ん")
    put("ㇽn", "ん", "ㇴ")
    put("ㇴ", "ん") # yeah it's okay if it doesn't convert word finally.
    put("ㇺ", "ん") # why doesn't it convert?
    # gemination
    # put("t", "っ") # already handled elsewhere
    put("っr", "っ", "っ")
    put("ㇽr", "っ", "ㇽ")

    # 長音符
    put(KEY.CHOONPU, 'ー')



    # 2) extended kana
    # consonant + small vowel: `kw` gives く and leaves KEY_SMALL, so kwa = く + qa (ぁ),
    #     kwwa = く + qwa (ゎ), hwyu = ふ + qyu (ゅ). Replaces the per-vowel rows.

    ## -y-

    put("ㇰy", "き", PREFIX.SMALL_IY)
    put("ㇰ" + U.DAKUTEN_COMBINING + "y", "ぎ", PREFIX.SMALL_IY)
    put("ㇲy", "し", PREFIX.SMALL_IY) # スィ is swi
    put("ㇲ" + U.DAKUTEN_COMBINING + "y", "じ", PREFIX.SMALL_IY)
    put("っy", "", "ち" + PREFIX.SMALL_IY) # tyi = てぃ
    put("っ" + U.DAKUTEN_COMBINING + "y", "", "ぢ" + PREFIX.SMALL_IY) 
    put("ㇴy", "に", PREFIX.SMALL_IY)
    put("ㇷy", "ひ", PREFIX.SMALL_IY)
    put("ㇷ" + U.DAKUTEN_COMBINING + "y", "び", PREFIX.SMALL_IY)
    put("゜y", "ぴ", PREFIX.SMALL_IY)
    put("ㇺy", "み", PREFIX.SMALL_IY)
    put("ㇽy", "り", PREFIX.SMALL_IY)
    put("wy", "う", PREFIX.SMALL + "y")
    ### allophone exceptions
    #### ti
    put("ち" + PREFIX.SMALL_IY + "i", "てぃ") # tyi = てぃ # todo do this more programatically since the definition is interdependent
    put("ぢ" + PREFIX.SMALL_IY + "i", "でぃ") # tyi = てぃ
    put("ち" + PREFIX.SMALL_IY + "y", "て", PREFIX.SMALL + "y") # tyi = てぃ
    put("ぢ" + PREFIX.SMALL_IY + "y", "で", PREFIX.SMALL + "y") # tyi = てぃ
    put("ち" + PREFIX.SMALL_IY, "ち", PREFIX.SMALL_IY) # tyi = てぃ
    put("ぢ" + PREFIX.SMALL_IY, "ぢ", PREFIX.SMALL_IY)

    ## -w-
    put("ㇰw", "く", PREFIX.SMALL)
    put("ㇰ" + U.DAKUTEN_COMBINING + "w", "ぐ", PREFIX.SMALL)
    put("ㇲw", "す", PREFIX.SMALL)
    put("ㇲ" + U.DAKUTEN_COMBINING + "w", "ず", PREFIX.SMALL)
    put("っw", "", "つ" + PREFIX.SMALL) # twu = とぅ
    put("っ" + U.DAKUTEN_COMBINING + "w", "", "づ" + PREFIX.SMALL) # dwu = とぅ
    put("ㇴw", "ぬ", PREFIX.SMALL)
    put("ㇷw", "", "ふ" + PREFIX.SMALL)
    put("ㇷ" + U.DAKUTEN_COMBINING + "w", "ぶ", PREFIX.SMALL)
    put("゜w", "ぷ", PREFIX.SMALL)
    put("ㇺw", "む", PREFIX.SMALL)
    put("ㇽw", "る", PREFIX.SMALL)
    put("ww", "う", PREFIX.SMALL)
    put("yw", "ゆ", PREFIX.SMALL)

    ### allophone exceptions
    #### とぅ
    put("つ" + PREFIX.SMALL + "u", "とぅ")
    put("づ" + PREFIX.SMALL + "u", "どぅ")
    put("つ" + PREFIX.SMALL + "w", "と", PREFIX.SMALL)
    put("づ" + PREFIX.SMALL + "w", "ど", PREFIX.SMALL)
    put("つ" + PREFIX.SMALL, "つ", PREFIX.SMALL)
    put("づ" + PREFIX.SMALL, "づ", PREFIX.SMALL)

    #### ほぅ
    put("ふ" + PREFIX.SMALL + "u", "ほぅ")
    put("ふ" + PREFIX.SMALL + "w", "ほ", PREFIX.SMALL)
    put("ふ" + PREFIX.SMALL, "ふ", PREFIX.SMALL)

    #### ゔ # This is gonna be so annoying when it becomes the dakuten key
    put("゛", "", "ゔ" + PREFIX.SMALL) # v-gyou # this assumes we use the same key for v and dakuten...ぷぁぷぁぷぁぴぇ
    put("ゔ" + PREFIX.SMALL + "u", "ゔ")
    put("ゔ" + PREFIX.SMALL + "w", "", "ゔぅ" + PREFIX.SMALL) # TODO prefix issue, can't type ゔぅぁ (vwa); though in practice that would be voiced wa, so may be obviated
    put("ゔ" + PREFIX.SMALL, "ゔ", PREFIX.SMALL)
    put("ゔぅ" + PREFIX.SMALL + "u", "ゔぅ")
    put("ゔぅ" + PREFIX.SMALL + 'a', '', 'ヷ') # ヷgyou is precomposed but わ゙gyou is not... 
    put("ゔぅ" + PREFIX.SMALL + 'i', '', "ヸ")
    put("ゔぅ" + PREFIX.SMALL + 'e', '', "ヹ")
    put("ゔぅ" + PREFIX.SMALL + 'o', '', "ヺ")
    # it's so dumb the way I'm doing this.
    # clearly I have LATIN codes and then it automatically like... turns the substrings into what I want.
    # except when I have merging behavior

    #### ㇷ゚ gyou I guess can go here.
    for v, kana in zip("aiueo", "ぱぴぷぺぽ"):
        put("゜" + v, '', kana, )


    put(PREFIX.SMALL_IY + "a", "ゃ")
    put(PREFIX.SMALL_IY + "i", "ぃ")
    put(PREFIX.SMALL_IY + "u", "ゅ")
    put(PREFIX.SMALL_IY + "e", "ぇ")
    put(PREFIX.SMALL_IY + "o", "ょ")
    put(PREFIX.SMALL_IY + "y", "ぃ", PREFIX.SMALL_IY)
    put(PREFIX.SMALL_IY + "w", "ゅ", PREFIX.SMALL)



    put(PREFIX.SMALL + "a", "ぁ")
    put(PREFIX.SMALL + "i", "ぃ")
    put(PREFIX.SMALL + "u", "ぅ")
    put(PREFIX.SMALL + "e", "ぇ")
    put(PREFIX.SMALL + "o", "ぉ")

    put(PREFIX.SMALL + "ya", "ゃ")
    put(PREFIX.SMALL + "yu", "ゅ")
    put(PREFIX.SMALL + "yo", "ょ")
    put(PREFIX.SMALL + "y", "ぃ", PREFIX.SMALL_IY) # interesting... but yeah the other will be covered by the magic scriptso kwka -> くヵ because wow

    put(PREFIX.SMALL + "wa", "ゎ")
    # put(PREFIX_SMALL + "wi", "𛅤")
    # put(PREFIX_SMALL + "we", "𛅥")
    # put(PREFIX_SMALL + "wo", "𛅦")
    put(PREFIX.SMALL + "w", "ぅ", PREFIX.SMALL)

    put(PREFIX.SMALL + "yw", "ゅ", PREFIX.SMALL)

    # misc sutegana
    put("y", "い", PREFIX.SMALL_IY)
    put("w", "う", PREFIX.SMALL)
    # case: double consonant sequence (goes after everything) TODO
    # case: other base consonant TODO
    
    
    # case: buffer contains one kana
    # type a vowel: flush buffer (automatic)
    # type a diacritic-consonant combo: match vowel (if possible, otherwise automatically flush buffer)
    # type a diacritic: grow and wait



    # case: buffer contains one small kana (consonant), receive a vowel
    # collapse kana to unified representation bare consonant version
    # then chain conversion of UR + vowel
    # collapse to consonant_complex to UR
    for ㇱ, ㇲ in zip('ヵㇰヶ𛅕ㇱㇲっㇳㇴㇵㇶㇷㇸㇹㇺㇻㇼㇽㇾㇿ',
                      'ㇰㇰㇰㇰㇲㇲっっㇴㇷㇷㇷㇷㇷㇺㇽㇽㇽㇽㇽ'):
        if ㇱ == ㇲ: continue
        for 点 in DIACRITICS_COMBINING:
            put(normalize('NFC', ㇱ + 点), '', normalize('NFC', ㇲ + 点)) # confused How was it working before?
    # UR + vowel convert to syllable
    for (全角点, 結合点), (ㇲ, c), v in product(
            zip(DIACRITICS_FULL, DIACRITICS_COMBINING), 
            zip('ㇰㇲっㇴㇷㇺㇽ', 'kstnhmr'), 
            'aiueo'):
        put(normalize('NFC', ㇲ + 結合点) + v, '', kanafy(c+v, 結合点))

    # get extant buffers and their vowels
    # assumes only voweled consonants have been added so far...
    kanas_so_far = {next_input for _, next_input in table.values()}
    # I think this accidentally picks up ゛ too, and makes more stuff for that.
    for prev_kana in kanas_so_far:
        if prev_kana == "": continue
        vowel = vowel_of(prev_kana)
        if vowel is None:
            print("vowel is None for " + prev_kana)
            continue
        for (全角点, 結合点), c in product(
                zip(DIACRITICS_FULL, DIACRITICS_COMBINING), 
                'kstnhmr'):
            子 = kanafy(c + vowel, 結合点)
            ㇱ = small(子)
            if ㇱ == 子:
                """No small form, skip it"""
                continue
            put(prev_kana + 全角点 + c, prev_kana, ㇱ)
        put(prev_kana + 'ー' + KEY.CHOONPU, prev_kana, small(kanafy(vowel, ''))) # yay double my shit.
    
    return table


# ------------------------------------------------------------------ files
def load(path):
    with open(path, encoding="utf-8", newline="\n") as file:
        text = file.read()
    table = {}
    for line in text.splitlines():
        if line.strip():
            fields = line.split("\t")
            table[fields[0]] = (fields[1], fields[2] if len(fields) > 2 else "")
    return table, ("\r\n" if "\r\n" in text else "\n")


def save(table, path, newline):
    with open(path, "w", encoding="utf-8", newline="\n") as file:
        for key, (output, pending) in table.items():
            fields = [key, output, pending] if pending else [key, output]
            file.write("\t".join(fields) + newline)


# ------------------------------------------------------------------ tests
def simulate(table, typed):
    """Model of the IME's pending buffer. A key that is also a prefix of a longer key waits;
    any other complete key fires and its next input goes back into the buffer. If the next
    key fits nothing, the longest complete key is used and the rest is retyped; failing that,
    the pending text is stuck as typed (so letters absorbed after a kana are NOT given back)."""
    keys = list(table)
    is_prefix = lambda text: any(key != text and key.startswith(text) for key in keys)
    result, buffer = [], ""

    def fire(length):
        nonlocal buffer
        output, pending = table[buffer[:length]]
        result.append(output)
        buffer = pending + buffer[length:]

    def settle(final):
        nonlocal buffer
        while buffer:
            if buffer in table and (final or not is_prefix(buffer)):
                fire(len(buffer))
            elif not final and is_prefix(buffer):
                return
            elif (length := next((n for n in range(len(buffer) - 1, 0, -1) if buffer[:n] in table), 0)):
                fire(length)
            elif final or len(buffer) == 1:
                result.append(buffer)
                buffer = ""
            else:
                result.append(buffer[:-1])
                buffer = buffer[-1]

    for char in typed:
        buffer += char
        settle(final=False)
    settle(final=True)
    return "".join(result)


TESTS = """
kawte かって|katre かって|kakte かいて|oyogte およいで|yomte よんで|asobta あそんだ|hanaste はなして
shinzte しんじて|shinvste しんじて|konnichiha こんにちは|orenti おれんち|kon'ya こんや|kanji かんじ
sanda さんだ|saxka さんか|hoxya ほんや|dexwa でんわ|xa んあ|xi んい|kaki かき|l を|wo を|lo をお
kawa かわ|kuwa くわ|shiwa しわ|iwa いわ|awa あわ|watasiwa わたしわ|yowai よわい|kawo かを|kawi かうぃ
qa ぁ|qya ゃ|qwa ゎ|qka ヵ|qtu っ|qtsu っ|qqa っぁ|aq ぁ|kaq ヵ|keq ヶ|tuq っ|kuq ㇰ|shiq ㇱ|puq ㇷ゚
xq 𛅧|lq 𛅦|wyiq 𛅤|wyeq 𛅥|koq 𛅕
sa'q さぁ|ka'q かぁ|ki'q きぃ|kya'q きゃぁ|tuaq つぁ|tuiq つぃ|tueq つぇ|tuoq つぉ|tu つ|tuki つき
tsu っす|tsa っさ|zatsi ざっし|jitsai じっさい|ketka けっか|itpo いっぽ|gakkou がっこう|kaksi かっし|nikpon にっぽん
gawkou がっこう|hawpa はっぱ|hawta はった|hawsa はっさ
v ゛|p ゜|vs z\u3099|vk g\u3099|vt d\u3099|vh b\u3099|vc j\u3099|vkt いd|vhwa ぶぁ|vfa ぶぁ|vfi ぶぃ|vfe ぶぇ|vfo ぶぉ|vfu ぶぅ|vfya ぶゃ|vfyu ぶゅ|vha ば|vka が|vsa ざ|vtu づ|vkya ぎゃ|vsha じゃ|vhu ぶ|va ゔぁ|vu ゔ|vtwa どぁ|vva っゔぁ|vste じて
pka か゚|pki き゚|ptu つ゚|pa ぱ|pya ぴゃ|ppa っぱ|kyou きょう|kakko かっこ
ga' があ|kya' きゃあ|ki' きい|shi' しい|tu' つう|a' ああ|ti' ちい|du' づう|ni' にい|na' なあ|vha' ばあ|pka' か゚あ
fa' ふぁあ|t'i てぃ|t'u とぅ|d'i でぃ|n'a んあ|n' ん
kwa くぁ|kwu くぅ|swi すぃ|zwi ずぃ|twu とぅ|dwu どぅ|gwo ぐぉ|hwa ふぁ|hwu ふぅ|hwyu ふゅ|wha うぁ|who うぉ
whu うぅ|whyu うゅ|thi てぃ|thu てゅ|dhu でゅ|vyu ゔゅ|vwu ゔぅ|kwwa くゎ|gwwa ぐゎ|yi いぃ|fyie ふぃぇ
she しぇ|che ちぇ|fa ふぁ|fo ふぉ|je じぇ|ye いぇ|wi うぃ|we うぇ
vi ゔぃ|fyu ふゅ|kye きぇ|nye にぇ|hye ひぇ|fyo ふょ|vyo ゔょ
""".replace("\n", "|").strip("|").split("|")


def run_tests(table):
    failures = 0
    for case in TESTS:
        typed, expected = case.split(" ")
        got = simulate(table, typed)
        if got != expected:
            failures += 1
            print(f"FAIL {typed!r}: got {got!r}, want {expected!r}")
    print(f"{len(TESTS) - failures}/{len(TESTS)} tests passed")
    ambiguous = lambda rows: {key for key in rows if any(other != key and other.startswith(key) for other in rows)}
    # print("newly ambiguous keys:", sorted(ambiguous(table) - ambiguous(original)))
    # changed = [key for key, (output, pending) in original.items()
    #            if not pending and simulate(table, key) != output]
    # print(f"original keys that now type something else ({len(changed)}):", " ".join(changed))
    return failures == 0


if __name__ == "__main__":
    print("hi")
    args = sys.argv[1:]
    assert(len(args) == 1) # should be just "out" or "--test"
    
    arg = args[0]
    new_table = build(dict())
    if arg == "--test":
        sys.exit(0 if run_tests(new_table) else 1)

    destination = arg
    newline = "\n"
    save(new_table, destination, "\n")
    print(f"{destination}: {len(new_table)} rows")
