"""Korean particles, joins and endings for the adapted roadmap lessons (standard library only).

    final_sound(word)      the last sound of a word as it is read: "" (vowel), "ㄹ" or "x" (any other consonant)
    josa(word, particle)   the form of the particle that fits the word: josa("정책", "를") -> "을"
    attach(word, tail)     word plus a tail that starts with a particle: attach("정책", "를") -> "정책을"
    is_tail(tail)          can this Korean token hang on a foreign word (a particle, an ending, 하다, a counter)?
    join(text)             "policy 를" -> "policy를", "30 번" -> "30번", "0.5 m" -> "0.5m"
    polite(sentence)       plain endings to polite ones: "넘는다" -> "넘습니다", "크다" -> "큽니다"

The lessons of the Robotics Roadmap put a space between a foreign word and its particle; ours do not. When a foreign
word becomes a Korean one, its last sound changes, and so does the particle (policy 를 -> 정책을).
"""
import re
import unicodedata

HANGUL = re.compile(r"[가-힣]")
RIEUL, NONE = 8, 0                                   # jongseong numbers of ㄹ and of an open syllable

# How foreign words are read when a particle follows. Only words whose spelling misleads need a line: the rule
# below (read_latin) covers the rest. "" open, "ㄹ", "x" closed.
READ = {
    "policy": "", "state": "", "reward": "", "episode": "", "step": "x", "network": "", "head": "", "encoder": "",
    "decoder": "", "feature": "", "layer": "", "mode": "", "rollout": "x", "freeze": "", "update": "", "style": "ㄹ",
    "batch": "", "dataset": "x", "servo": "", "token": "x", "chunk": "", "mask": "", "shift": "", "robot": "x",
    "expert": "", "agent": "", "gradient": "", "weight": "", "transformer": "", "resnet": "x", "lerobot": "x",
    "dagger": "", "simulator": "", "gripper": "", "noise": "", "torque": "", "module": "ㄹ", "sample": "ㄹ", "model": "ㄹ",
    "pixel": "ㄹ", "label": "ㄹ", "table": "ㄹ", "goal": "ㄹ", "control": "ㄹ", "cube": "", "lerp": "", "slerp": "", "frame": "x",
    "cost": "", "unit": "x", "bias": "", "loss": "", "bin": "x", "prior": "", "bus": "", "octo": "", "gemma": "",
    "multimodal": "ㄹ", "unimodal": "ㄹ", "ε": "x", "θ": "", "π": "", "λ": "", "σ": "", "μ": "", "γ": "", "η": "", "α": "", "β": "",  # noqa: RUF001
}
# letters read one by one (MSE, CNN, ACT as letters): L ㄹ, M and N ㅁ/ㄴ, R 알/아르, others open
LETTER = {"L": "ㄹ", "M": "x", "N": "x", "R": "ㄹ"}
READ_AS_WORD = {"SAM": "x", "CLIP": "x", "DART": "", "ALOHA": "", "LoRA": "", "SLAM": "x", "SERL": "ㄹ", "ANYmal": "ㄹ"}
DIGIT = {"0": "x", "1": "ㄹ", "2": "", "3": "x", "4": "", "5": "", "6": "x", "7": "ㄹ", "8": "ㄹ", "9": ""}
UNITS = {"%": "", "°": "", "℃": "", "m": "", "cm": "", "mm": "", "km": "", "kg": "x", "g": "x", "s": "", "ms": "", "Hz": "", "N": "x", "rad": "x",
         "GB": "", "MB": "", "fps": "", "V": "", "A": "", "W": ""}

# particle pairs: (after a consonant, after a vowel). 로 and its family treat ㄹ like a vowel.
PAIRS = [("은", "는"), ("이", "가"), ("을", "를"), ("과", "와"), ("아", "야"), ("이여", "여"), ("이랑", "랑"), ("이나", "나"),
         ("이든", "든"), ("이란", "란"), ("이라", "라"), ("이야", "야"), ("이에요", "예요"), ("이었", "였")]
RO = ("으로", "로")
# After an open syllable these stand with or without 이 (에피소드이고, 에피소드고): they stay as written, and a word
# that ends in a consonant gets the 이 it needs.
OPTIONAL = ("고", "며", "면", "지만", "므로", "니", "자")
KEEP_I = ("입니다", "인", "일", "임", "입니까")

# endings of 하다 and 되다 on a foreign word: "freeze 하면" -> "freeze하면". 하나 and 한 번 are words of their own.
HADA = (r"(?:하(?:고|지|면|는|여|기|도록|려|던|므로|지만|게|며|거나|니|다|자|더라도|ㄴ|시|라)|한(?:다|\b)|할|해(?:서|도|야|\b|\s)|했|합니|함|"
        r"되(?:고|지|면|는|어|기|도록|려|던|므로|지만|게|며|거나|니|다|자)|된|될|돼|됐|됩니|됨|시(?:키|켜|킨|킬|킵)|시켰)")
# particles and endings that may follow a foreign word directly
PARTICLE = (r"(?:은|는|이|가|을|를|과|와|의|에|에서|에게|에는|에도|에만|에서는|에서도|에서만|에서의|에게는|에게서|에의|께|도|만|만의|만을|만이|만으로|만으로는|까지|까지의|까지는|부터|마다|보다|처럼|"
            r"뿐|뿐이|밖에|조차|마저|대로|만큼|만큼은|들|들이|들을|들은|들의|들과|별|별로|당|째|쯤|씩|용|형|로|으로|로는|로도|로만|으로는|으로도|으로만|로서|으로서|로써|으로써|로부터|으로부터|로의|으로의|"
            r"와의|과의|와는|과는|와도|과도|하고|랑|이랑|나|이나|든|이든|라도|이라도|란|이란|라|이라|라고|이라고|라는|이라는|라면|이라면|라서|이라서|라도|이라도|며|이며|고|이고|면|이면|지만|이지만|므로|이므로|"
            r"입니다|입니까|이다|다|인|인데|인지|인가|일|일지|임|이었습니다|였습니다|이었던|였던|이었고|였고|이어서|여서|이자|자|니|이니|이기|이던|이에요|예요|이거나|거나|식)")
SUFFIX = r"(?:째|쯤|씩|별|들|끼리|짜리|용|형|급|개짜리)"          # may carry a particle of its own: 두 걸음째에, 프레임끼리는
TAIL = re.compile(rf"(?:{PARTICLE}(?:은|는|도|만|요)?|{SUFFIX}{PARTICLE}?|{HADA}[가-힣]*)")
# words that look like a tail but stand alone after a foreign word
ALONE = {"이", "하나", "하나의", "한", "할", "일", "인", "만", "도", "자", "나", "로", "식", "별", "용", "당", "들"}
COUNTER = (r"(?:개|번|년|시간|초|분|대|장|가지|배|도|쪽|절|명|곳|줄|칸|단계|걸음|층|종|회|차시|교시|일|월|주|점|벌|쌍|묶음|덩어리|자리|만|억|천|백|조|바퀴|사람|차원|비트|바이트|축|행|열|권|편|건|"
           r"마디|세대|달|주기|구간|프레임|에피소드|픽셀|토큰|위|등|세|마리|자유도|축|방향|종류|군데|채널|조각|갈래|판|호)")
NUMERAL_NEXT = re.compile(rf"\s*{COUNTER}")


def jong(syllable: str) -> int:
    """The jongseong number of a Hangul syllable (0 none, 8 ㄹ)."""
    return (ord(syllable) - 0xAC00) % 28


def bare(word: str) -> str:
    """The word that decides the particle: without closing marks, and without a bracket that explains it."""
    word = word.rstrip()
    while True:
        cut = re.sub(r"\s*\([^()]*\)$", "", word)
        cut = re.sub(r"[*\"'”’」』\])>]+$", "", cut)  # noqa: RUF001
        if cut == word or not cut:
            return cut or word
        word = cut


def read_latin(word: str) -> str:
    """The last sound of a Latin word read in Korean: a table first, then letters or a spelling rule."""
    if word in READ_AS_WORD:
        return READ_AS_WORD[word]
    if word.lower() in READ and not re.fullmatch(r"[A-Z]{2,}", word):
        return READ[word.lower()]
    if re.fullmatch(r"[A-Z]+", word):
        return LETTER.get(word[-1], "")
    low = word.lower()
    if re.search(r"(?:l|le)$", low):
        return "ㄹ"
    if re.search(r"(?:[mn]|me|ne|ng|[aeiou][bpkgt]|ck)$", low) and not re.search(r"(?:ate|ute|ite|ote|ete)$", low):
        return "x"
    return ""


def final_sound(word: str) -> str:
    """"" when the word ends in a vowel, "ㄹ" when in ㄹ, "x" for any other final consonant."""
    core = re.sub("[①-⑳]", lambda m: str(int(unicodedata.numeric(m.group(0)))), bare(word))      # ② is read like 2
    last = core[-1:]
    if not last:
        return ""
    if HANGUL.match(last):
        number = jong(last)
        return "" if number == NONE else "ㄹ" if number == RIEUL else "x"
    unit = re.search(r"\d ?(%|°|℃|[A-Za-z]+)$", core)
    if unit and unit.group(1) in UNITS:
        return UNITS[unit.group(1)]
    if last.isdigit():
        if re.search(r"(?<!\d)[1-9]\d*0$", core.replace(",", "")) and "." not in core.split()[-1]:
            plain = core.replace(",", "")
            zeros = len(plain) - len(plain.rstrip("0"))
            return "x" if zeros < 12 else ""                       # 십, 백, 천, 만, 억 end in a consonant, 조 does not
        return DIGIT[last]
    letters = re.search(r"[A-Za-zα-ωΑ-Ω]+$", core)  # noqa: RUF001
    if letters:
        return READ.get(letters.group(0)) if len(letters.group(0)) == 1 and letters.group(0) in READ else read_latin(letters.group(0))
    return ""


def josa(word: str, particle: str) -> str:
    """The form of `particle` that fits `word`. A particle without two forms comes back unchanged."""
    sound = final_sound(word)
    closed = sound != ""
    for form in RO:
        if particle.startswith(form):
            return (RO[0] if sound == "x" else RO[1]) + particle[len(form):]
    if particle.startswith(KEEP_I):
        return particle
    for form in OPTIONAL:
        if particle.startswith(("이" + form, form)):
            return "이" + particle if closed and not particle.startswith("이") else particle
    for after_consonant, after_vowel in sorted(PAIRS, key=lambda p: -max(len(p[0]), len(p[1]))):
        for form in (after_consonant, after_vowel):
            if particle.startswith(form):
                rest = particle[len(form):]
                if len(form) == 1 and rest and not known_rest(form, rest):
                    continue
                return (after_consonant if closed else after_vowel) + rest
    return particle


def known_rest(form: str, rest: str) -> bool:
    """A one-letter particle followed by more letters is a particle only for these combinations (과의, 와는, 라고 ...)."""
    if form in ("과", "와"):
        return rest in ("의", "는", "도", "만")
    return form in ("라", "든", "란", "나", "야", "여", "랑", "였")


def attach(word: str, tail: str) -> str:
    """`word` followed directly by `tail`, whose particle is changed to the form that fits the word."""
    return word + (josa(word, tail) if tail else "")


def is_tail(tail: str) -> bool:
    """Does this Korean token belong to the foreign word before it?"""
    return bool(TAIL.fullmatch(tail))


FOREIGN = r"[A-Za-z0-9%°)\]’'\"”*$\uE001α-ωΑ-Ω²³①-⑳]"  # noqa: RUF001


def join(text: str) -> str:
    """Write particles, counters and units together with the word or number before them."""
    text = re.sub(rf"(?<=\d) (?={COUNTER}(?![가-힣]*[A-Za-z]))", "", text)            # 30 번 -> 30번
    text = re.sub(r"(?<=\d) (?=(?:m|cm|mm|km|kg|g|s|ms|Hz|N|rad|GB|MB|V|fps|DoF)(?![A-Za-z]))", "", text)   # 0.5 m -> 0.5m

    def one(m: re.Match) -> str:
        tail, after = m.group(2), text[m.end():]
        if not is_tail(tail) or re.search(r"[.?:]\*\*$", text[:m.start() + 1]):          # **확인 문제.** 이 표에서
            return m.group(0)
        if tail in ALONE:
            if tail == "한" and NUMERAL_NEXT.match(after):
                return m.group(0)                                     # network 한 개
            if tail == "일" and not re.match(r" (?:때|수|뿐|것|경우|가능성)", after):
                return m.group(0)
            if tail in ("하나", "하나의", "자", "할") and tail != "할":
                return m.group(0)
            if tail == "이" and re.match(r" [가-힣]+(?:은|는|이|가|을|를|에서|에)\b", after) and m.group(1) in ")":
                return m.group(0)
        return m.group(1) + tail
    text = re.sub(rf"({FOREIGN}) ([가-힣]+)", one, text)
    # a closing bracket or a formula before a counter: \(240\) 개 -> \(240\)개
    return re.sub(rf"(?<=\uE001) (?={COUNTER})", "", text)


# ------------------------------------------------------------------ plain to polite endings
def polite(sentence: str) -> str:
    """Every plain sentence ending ("...다" before a stop or at the end) in the polite style."""
    sentence = re.sub(r"(?<=[0-9°%)\]])다(?=[.\"”)]|\s*$|\s*\n)", "입니다", sentence)            # 90°)다, 0.5다
    return re.sub(r"([가-힣]+)다(?=[.\"”)]|\s*$|\s*\n)", lambda m: polite_word(m.group(1)), sentence)


# Stems with an open last syllable that are verbs or adjectives. Any other open syllable before 다 is a noun (11개다).
OPEN_STEMS = re.compile(r"(?:크|르|프|쁘|느리|흐리|어리|아니|세|희|싸|차|짜|시|쓰|이|하|되|지|가|오|보|주|두|나|내|서)$")


def is_polite(stem: str) -> bool:
    """Is the word before 다 polite already: 합니, 입니, 해 봅시?"""
    return (stem.endswith("니") and not stem.endswith("아니")) or (len(stem) > 1 and stem.endswith("시") and jong(stem[-2]) == 17)


def polite_word(stem: str) -> str:
    """The word before 다: 넘는 -> 넘습니다, 한 -> 합니다, 크 -> 큽니다, 있 -> 있습니다, 이 -> 입니다."""
    if is_polite(stem) or stem.endswith("마"):                          # 합니다; 10ms마다: the particle 마다, no ending
        return stem + "다"
    last = stem[-1]
    if last == "는" and len(stem) > 1 and jong(stem[-2]) not in (NONE,):
        return stem[:-1] + "습니다"                                    # 넘는다, 않는다
    number = jong(last)
    if number == NONE and not OPEN_STEMS.search(stem):
        return stem + "입니다"                                         # 11개다, 두 자리다
    if number in (4, RIEUL, NONE):                                    # 한다, 만든다 / 길다 / 크다, 이다
        return stem[:-1] + chr(ord(last) - number + 17) + "니다"       # 17 is ㅂ
    return stem + "습니다"                                             # 있다, 같다, 했다


def plain_endings(text: str) -> list[str]:
    """Sentences that end in the plain style (한다, 이다). Polite endings (합니다, 봅시다) are fine."""
    ends = re.finditer(r"([가-힣]+)다(?=\.(?:\s|$|\)|\"|”|<)|\s*$)", text, flags=re.MULTILINE)
    return [text[max(0, m.start() - 25):m.end() + 1].replace("\n", " ") for m in ends if not is_polite(m.group(1))]
