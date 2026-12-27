# romantables-jp-google-ime
Romanization tables for use with Google Japanese IME.

## `rom_ainu_gairaigo`
Features:
- only uses plain consonant keys (kstnhpyrw)
- dakuten  is prefixed `v` (eg が = `vka`), except ゔぁ行 is `va` etc.
- handakuten is prefixed `p` (eg か゚ = `pka`), except パ行 is `pa` etc.
- moraic nasal (ん) is `g`, or `n` or `m` before a consonant (ie おれんち = `orenti`), or `r` before a nasal (eg してんの = `siterno`)
- sokuon (っ) is `t` before a consonant, not doubled consonant. Except `った` can also be typed as `tr` (eg しゅったい = syutrai)
- choonpu (ー) is `f` and not `-`
- "Ainu": standalone consonants preview as small kana eg モシㇼ = `mosir`. The vowel of the small kana matches the preceding vowel. If the corresponding small kana doesn't exist, -u is used. This is technically incorrect ([see Wikipedia's chart for spelling rules](https://en.wikipedia.org/wiki/Ainu_language#Basic_syllables)), eg `itak` incorrectly produces イタヵ rather than イタㇰ. The reason for this is that I was planning to add epenthetic vowels, eg はかせ = `hakse`. Also because it's kind of neat and then I can obviate the decision of whether to use ㇲ or ㇱ.
- "Gairaigo": yōon patterns are extended to `w`. For example ファ is typed as `hwa` (and not `fa`). In general, `w` and `y` select the base consonant and then insert a consonant sound. For example `twywa` produces ツュァ: the first `w` selects ツ, the medial `yw` represents medial ュ, and the vowel `a` completes the syllable
  - a dot (・) is shown for a pending small kana (eg `tw` produces つ・)
  - [the cyrillic soft sign (Ь)](https://en.wikipedia.org/wiki/Soft_sign) is shown for a pending small kana for `y` sounds, eg `ty` produces ちЬ. This is because the `-ye` sound is variably represented as ィェ or ェ (eg `twye` ツィェ vs `tye` チェ)
  - `hwu` and `twu` map to ホゥ and トゥ
  - Consequently `hwwa` and `twwa` map to ホァ and トァ, etc.
  - Similarly, `tyi` maps to ティ, and `tyya` maps to テャ, etc.
- ワヰヱヲ is `wawiwewo`. Use `ww` for stuff like ウァウィウェウォ (`wwawwiwwewwo`)

## `build_romantable_claude_me_2.0.py`
This is the script that I had Claude write and then I subsequently rewrote to generate all 1500 lines of this romantable ! :) May be useful for generating your own and changing rules.

## ``rom_toweruty.txt``
```
とｗｅｒｔｙｕｉｏｐ
ａｓかんーｈてｋた゛
きのはっ小ｎｍ,.に
```
- ゛ is prefix dakuten
- 小 is postfix small kana (todo: doesn't work for all kanas)
- "u" is inserted in consonant clusters (for example `sru` becomes する), except `y`. double consonants don't geminate

## Installation
Assuming you already have Google JP IME. Download the `rom_ainu_gairaigo.txt` file. Right click on the IME icon in the taskbar and click on Properties. On the window that pops up, click on "Customize..." next to "Romaji Table" > Edit > Import from file..., and then select the `rom_ainu_gairaigo.txt` file.
