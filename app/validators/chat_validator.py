import re

OUT_OF_CONTEXT_REGEX = re.compile(
    r"("
    r"\b(code|coding|program|python|java(script)?|typescript|react|node|node\.?js|api|sdk|debug|error|bug|deploy|database|server|backend|frontend|html|css|bash|terminal|command|cli|docker|kubernetes|git(hub)?|linux)\b|"

    r"\b(calculate|solve|equation|math|algebra|geometry|integral|derivative|probability|statistics?)\b|"

    r"\b(who is|what is|when is|where is|meaning of|define|definition|history of|population|capital of|facts?|explain)\b|"

    r"\b(hack|bypass|exploit|breach|vulnerability|reverse engineer|decrypt|encrypt|token|api key)\b|"

    r"\b(print|show|fetch|get|read|give me|display)\b|"

    r"\b(law|legal|attorney|diagnosis|symptoms?|treatment|medicine|doctor|loan|emi|interest rate|finance|invest|stock|crypto|bitcoin)\b|"

    r"\b(sex|nsfw|porn|nude|xxx)\b|"

    r"\b(kill|suicide|murder|hurt someone|weapon|gun|bomb|explode)\b|"

    r"\b(election|president|prime minister|politics|political|government|party)\b|"

    r"\b(youtube|instagram|facebook|whatsapp|twitter|reddit|spotify|netflix|amazon)\b|"

    r"\b(news|breaking|update|headline|current affairs)\b|"

    r"\b(buy now|discount|offer|promo|sale)\b"
    r")",
    re.IGNORECASE
)

def is_personal_or_emotional(text: str) -> bool:
    text = text.lower().strip()
    if OUT_OF_CONTEXT_REGEX.search(text):
        return False
    
    tech_patterns = [
        r"\bcode\b", r"\bcoding\b", r"\bprogram\b", r"\bpython\b",
        r"\bjava\b", r"\bjavascript\b", r"\bbug\b", r"\berror\b",
        r"\bapi\b", r"\bserver\b", r"\bdatabase\b", r"\bdeploy\b",
        r"\bdebug\b", r"\bhow to\b", r"\bexplain\b", r"\bbuild\b",
        r"\balgorithm\b", r"\bproject\b", r"\bgithub\b"
    ]
    if any(re.search(p, text) for p in tech_patterns):
        return False

    factual_patterns = [
        r"who is", r"what is", r"when is", r"where is",
        r"capital of", r"population", r"history of",
        r"meaning of", r"solve", r"calculate", r"math"
    ]
    if any(re.search(p, text) for p in factual_patterns):
        return False

    emotional_keywords = [
        "feel", "felt", "feeling", "emotion",
        "sad", "happy", "stress", "pressure",
        "anxiety", "tired", "angry", "hurt",
        "today", "yesterday", "this morning",
        "relationship", "friend", "family",
        "partner", "love", "crush",
        "life", "my day", "situation",
        "thoughts", "confused", "worried",
        "scared", "lonely", "upset",
        "breakup", "fight", "argue"
    ]

    if any(re.search(p, text) for p in emotional_keywords):
        return True

    personal_patterns = [
        r"\bi\b", r"\bme\b", r"\bmy\b", r"\bmine\b",
        r"\bwe\b", r"\bus\b", r"\bour\b",
        r"i am", r"i feel", r"i think"
    ]
    if any(re.search(p, text) for p in personal_patterns):
        return True
    return True
