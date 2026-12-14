import re
from dataclasses import dataclass, field
from typing import Any

from tailored.matching.keywords import strip_accents
from tailored.resumes.catalog import ALIASES, SKILL_CATEGORIES

SECTION_TITLES = {
    "summary": (
        "resumo",
        "resumo profissional",
        "sobre",
        "sobre mim",
        "perfil",
        "perfil profissional",
        "objetivo",
        "objetivo profissional",
        "apresentacao",
        "summary",
        "professional summary",
        "profile",
        "about",
        "about me",
        "objective",
    ),
    "experiences": (
        "experiencia",
        "experiencias",
        "experiencia profissional",
        "experiencias profissionais",
        "historico profissional",
        "atuacao profissional",
        "experience",
        "work experience",
        "professional experience",
        "employment",
        "employment history",
        "work history",
    ),
    "education": (
        "formacao",
        "formacao academica",
        "educacao",
        "escolaridade",
        "education",
        "academic background",
    ),
    "skills": (
        "habilidades",
        "habilidades tecnicas",
        "competencias",
        "competencias tecnicas",
        "conhecimentos",
        "conhecimentos tecnicos",
        "tecnologias",
        "stack",
        "stack tecnica",
        "ferramentas e tecnologias",
        "hard skills",
        "skills",
        "technical skills",
        "tech stack",
        "technologies",
    ),
    "languages": ("idiomas", "linguas", "languages"),
    "certifications": (
        "certificacoes",
        "certificados",
        "certificacoes e cursos",
        "cursos e certificacoes",
        "cursos",
        "cursos complementares",
        "certifications",
        "licenses and certifications",
        "licenses e certifications",
        "courses",
        "certificates",
    ),
    "projects": (
        "projetos",
        "projetos pessoais",
        "projetos relevantes",
        "portfolio de projetos",
        "projects",
        "personal projects",
        "side projects",
    ),
    "championships": (
        "campeonatos",
        "campeonatos e competicoes",
        "competicoes",
        "hackathons",
        "premios",
        "premios e competicoes",
        "premiacoes",
        "conquistas",
        "awards",
        "competitions",
        "honors and awards",
        "awards and competitions",
    ),
    "ignored": (
        "soft skills",
        "interesses",
        "hobbies",
        "voluntariado",
        "trabalho voluntario",
        "informacoes adicionais",
        "referencias",
        "publicacoes",
        "additional information",
        "interests",
        "volunteering",
        "references",
        "publications",
    ),
}

SECTION_LABELS = {
    "contact": "contato",
    "summary": "resumo",
    "experiences": "experiências",
    "education": "formação",
    "skills": "habilidades",
    "languages": "idiomas",
    "certifications": "certificações",
    "projects": "projetos",
    "championships": "campeonatos",
}

STATES = [
    "AC",
    "AL",
    "AP",
    "AM",
    "BA",
    "CE",
    "DF",
    "ES",
    "GO",
    "MA",
    "MT",
    "MS",
    "MG",
    "PA",
    "PB",
    "PR",
    "PE",
    "PI",
    "RJ",
    "RN",
    "RS",
    "RO",
    "RR",
    "SC",
    "SP",
    "SE",
    "TO",
]

MONTH = (
    r"(?:jan(?:eiro|uary)?|fev(?:ereiro)?|feb(?:ruary)?|mar(?:co|ço|ch)?|abr(?:il)?|apr(?:il)?|"
    r"mai(?:o)?|may|jun(?:ho|e)?|jul(?:ho|y)?|ago(?:sto)?|aug(?:ust)?|set(?:embro)?|sep(?:tember)?|"
    r"out(?:ubro)?|oct(?:ober)?|nov(?:embro|ember)?|dez(?:embro)?|dec(?:ember)?)"
)
DATE = rf"(?:{MONTH}\.?\s*(?:de\s+)?\d{{4}}|\d{{1,2}}/\d{{4}}|\d{{4}}-\d{{2}}|(?:19|20)\d{{2}})"
PRESENT = r"(?:atual(?:mente)?|presente|o momento|hoje|present|current|now|em andamento|cursando|in progress)"
DATE_RANGE = re.compile(rf"({DATE})\s*(?:-|\u2013|\u2014|a|até|ate|to)\s*({DATE}|{PRESENT})", re.IGNORECASE)
SINGLE_DATE = re.compile(rf"^\(?({DATE}|{PRESENT})\)?$", re.IGNORECASE)
YEAR = re.compile(r"\b(?:19|20)\d{2}\b")

EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
PHONE = re.compile(r"(?:\+?\d{2}\s?)?\(?\d{2}\)?\s?9?\d{4}[-\s]?\d{4}|\+\d[\d\s().-]{8,}\d")
URL = re.compile(
    r"(?<![@\w.])(?:https?://)?(?:www\.)?[a-z0-9-]+(?:\.[a-z0-9-]+)*"
    r"\.(?:com\.br|com|dev|io|me|br|net|org|app|tech|site|xyz|page|co|pro|info)\b(?:/[^\s|•,;()]*)?",
    re.IGNORECASE,
)
BULLET = re.compile(r"^[•●▪◦‣∙·*\-\u2013]\s+")
HEADER_SEPARATORS = re.compile(r"\s+(?:\||·|•)\s+")
SEPARATORS = re.compile(r"\s+(?:\||\u2013|\u2014|-|@|·|•|at)\s+")
STATE_NAMES = (
    "Acre|Alagoas|Amapá|Amazonas|Bahia|Ceará|Distrito Federal|Espírito Santo|Goiás|Maranhão|"
    "Mato Grosso do Sul|Mato Grosso|Minas Gerais|Pará|Paraíba|Paraná|Pernambuco|Piauí|Rio de Janeiro|"
    "Rio Grande do Norte|Rio Grande do Sul|Rondônia|Roraima|Santa Catarina|São Paulo|Sergipe|Tocantins"
)
REGION = rf"(?:{'|'.join(STATES)}|{STATE_NAMES}|Brasil|Brazil)"
LOCATION = re.compile(rf"^([A-Za-zÀ-ÿ.' ]+?)\s*(?:,|-|\u2013|/)\s*({REGION})$")
CITY_PREFIX = (
    r"(?:São|Santo|Santa|Porto|Rio|Belo|Campo|Campina|Juiz|Ribeirão|Foz|Feira|Boa|Mogi|Nova|Vila|Duque)"
)
TRAILING_LOCATION = re.compile(
    rf"^(.*?)\s+((?:{CITY_PREFIX}\s(?:d[aeo]s?\s)?)?[A-ZÀ-Ú][\wÀ-ÿ'-]+,\s*{REGION}|"
    r"remoto|remote|h[ií]brido|hybrid|presencial)$",
    re.IGNORECASE,
)
LONE_BULLET = re.compile(r"^[•●▪◦‣∙·*]$")
REMOTE = re.compile(r"^(?:remoto|remote|h[ií]brido|hybrid|presencial|on-site)$", re.IGNORECASE)
COUNTRY = re.compile(r"^[A-Za-zÀ-ÿ.' ]+,\s*(?:brasil|brazil)$", re.IGNORECASE)
RESULT = re.compile(
    r"\d+\s*[ºo°]\s*lugar|\d+(?:st|nd|rd|th)\s+place|finalista|finalist|campe[aã]o|campeã|vencedora?|"
    r"winner|men[cç][aã]o honrosa|honorable mention|top\s+\d+",
    re.IGNORECASE,
)
TECH_LINE = re.compile(
    r"^(?:tecnologias|stack|technologies|tech stack|ferramentas|tools)\s*:\s*(.+)$", re.IGNORECASE
)
LABELED_LIST = re.compile(r"^([^:]{2,40}):\s*(.+)$")

ROLE = re.compile(
    r"\b(?:desenvolvedor|desenvolvedora|developer|engenheir|engineer|analista|analyst|estagi|intern|arquitet|"
    r"architect|programador|designer|gerente|manager|coordenador|consultor|consultant|suporte|support|tecnico|"
    r"technician|lead|lider|head|cto|ceo|founder|fundador|freelance|auxiliar|assistente|assistant|especialista|"
    r"specialist|cientista|scientist|qa|tester|devops|sre|product|scrum master|trainee|aprendiz|monitor|"
    r"professor|instrutor|teacher|administrador|administrator|dba)",
)
INSTITUTION = re.compile(
    r"\b(?:universidade|faculdade|instituto|centro universitario|escola|colegio|fatec|etec|senai|senac|"
    r"university|college|institute|school|academy|academia|puc|usp|unicamp|unesp|fgv|fiap|mackenzie|"
    r"uninter|unopar|anhanguera|estacio)\b",
)
ACRONYM = re.compile(r"\b(?:UF[A-Z]{1,4}|U[A-Z]{2,5}|IF[A-Z]{1,4})\b")
ISSUERS = (
    "amazon",
    "aws",
    "microsoft",
    "google",
    "oracle",
    "alura",
    "udemy",
    "coursera",
    "certiprof",
    "scrum.org",
    "cisco",
    "ibm",
    "linux foundation",
    "cncf",
    "hashicorp",
    "rocketseat",
    "dio",
    "fiap",
    "fundacao bradesco",
    "red hat",
    "salesforce",
    "meta",
    "freecodecamp",
    "edx",
    "senai",
    "sebrae",
    "platzi",
    "comptia",
    "isc2",
)

LANGUAGE_NAMES = {
    "portugues": "Português",
    "portuguese": "Português",
    "ingles": "Inglês",
    "english": "Inglês",
    "espanhol": "Espanhol",
    "spanish": "Espanhol",
    "frances": "Francês",
    "french": "Francês",
    "alemao": "Alemão",
    "german": "Alemão",
    "italiano": "Italiano",
    "italian": "Italiano",
    "japones": "Japonês",
    "japanese": "Japonês",
    "mandarim": "Mandarim",
    "chines": "Mandarim",
    "chinese": "Mandarim",
    "mandarin": "Mandarim",
    "coreano": "Coreano",
    "korean": "Coreano",
    "russo": "Russo",
    "russian": "Russo",
    "arabe": "Árabe",
    "arabic": "Árabe",
    "libras": "Libras",
}
LEVEL_WORDS = (
    ("nativ", "native"),
    ("materna", "native"),
    ("mother tongue", "native"),
    ("proficien", "C2"),
    ("fluente", "C1"),
    ("fluent", "C1"),
    ("intermediario avancado", "B2"),
    ("intermediario superior", "B2"),
    ("upper intermediate", "B2"),
    ("avancado", "C1"),
    ("advanced", "C1"),
    ("intermediario", "B1"),
    ("intermediate", "B1"),
    ("basico", "A2"),
    ("basic", "A2"),
    ("elementary", "A2"),
    ("iniciante", "A1"),
    ("beginner", "A1"),
)
CEFR = re.compile(r"\b([ABC][12])\b")

SKILL_LABELS = (
    ("linguage", "languages"),
    ("language", "languages"),
    ("framework", "frameworks"),
    ("bibliotec", "frameworks"),
    ("librar", "frameworks"),
    ("banco", "databases"),
    ("database", "databases"),
    ("cloud", "cloud"),
    ("devops", "cloud"),
    ("infra", "cloud"),
    ("ferrament", "tools"),
    ("tool", "tools"),
    ("metodolog", "practices"),
    ("pratica", "practices"),
    ("practice", "practices"),
)
LOWER_PARTICLES = {"da", "de", "do", "das", "dos", "e"}


def normalize(text: str) -> str:
    plain = strip_accents(text).lower().replace("&", " e ")
    plain = re.sub(r"[^\w\s/]", " ", plain)
    return re.sub(r"\s+", " ", plain).strip()


def section_of(line: str) -> str | None:
    if len(line) > 60:
        return None
    title = normalize(line)
    for section, titles in SECTION_TITLES.items():
        if title in titles:
            return section
    return None


def clean(text: str) -> str:
    return re.sub(
        r"^[\s|•·,;:\u2013\u2014-]+|[\s|•·,;:\u2013\u2014-]+$", "", re.sub(r"\(\s*\)", "", text)
    ).strip()


def parts_of(text: str) -> list[str]:
    return [part for part in (clean(piece) for piece in SEPARATORS.split(text)) if part]


def location_of(text: str) -> str | None:
    value = clean(text)
    match = LOCATION.match(value)
    if match and len(match.group(1).split()) <= 4:
        return f"{match.group(1).strip()}, {match.group(2)}"
    if REMOTE.match(value) or COUNTRY.match(value):
        return value
    return None


def split_location(text: str) -> tuple[str, str | None]:
    place = location_of(text)
    if place:
        return "", place
    match = TRAILING_LOCATION.match(clean(text))
    if match and clean(match.group(1)):
        return clean(match.group(1)), location_of(match.group(2)) or match.group(2)
    return text, None


def merge_lone_bullets(lines: list[str]) -> list[str]:
    merged: list[str] = []
    index = 0
    while index < len(lines):
        line = lines[index]
        if LONE_BULLET.match(line) and merged and index + 1 < len(lines):
            merged[-1] = f"• {unbullet(merged[-1])} {lines[index + 1]}"
            index += 2
            continue
        merged.append(line)
        index += 1
    return merged


def nice_name(text: str) -> str:
    if text != text.upper():
        return text
    words = text.lower().split()
    return " ".join(
        word if word in LOWER_PARTICLES and index else word.capitalize() for index, word in enumerate(words)
    )


def short_url(url: str) -> str:
    return re.sub(r"^(?:https?://)?(?:www\.)?", "", url).rstrip("/.")


def link_kind(url: str) -> str:
    lower = url.lower()
    for domain, kind in (("github.com", "github"), ("gitlab.com", "gitlab"), ("linkedin.com", "linkedin")):
        if domain in lower:
            return kind
    if any(word in lower for word in ("portfolio", "portifolio", "vercel.app", "netlify.app", "github.io")):
        return "portfolio"
    return "website"


def find_dates(line: str) -> tuple[str | None, str | None, str] | None:
    match = DATE_RANGE.search(line)
    if match:
        end = match.group(2)
        is_present = re.fullmatch(PRESENT, end, re.IGNORECASE) is not None
        rest = line[: match.start()] + " " + line[match.end() :]
        return match.group(1), None if is_present else end, clean(rest)
    single = SINGLE_DATE.match(line.strip())
    if single:
        return None, single.group(1), ""
    return None


def is_bullet(line: str) -> bool:
    return BULLET.match(line) is not None


def unbullet(line: str) -> str:
    return BULLET.sub("", line).strip()


def is_continuation(line: str) -> bool:
    return line[:1].islower()


def is_sentence(line: str) -> bool:
    return line.endswith(".") or len(line.split()) > 14


@dataclass
class Block:
    headers: list[str] = field(default_factory=list)
    start: str | None = None
    end: str | None = None
    has_dates: bool = False
    location: str | None = None
    details: list[str] = field(default_factory=list)
    technologies: list[str] = field(default_factory=list)

    def empty(self) -> bool:
        return not (self.headers or self.has_dates or self.details or self.technologies)


def dated_blocks(lines: list[str]) -> list[Block]:
    blocks = [Block()]
    last_was_detail = False
    first_dates = find_dates(lines[0]) if lines else None
    anchored = first_dates is not None and bool(first_dates[2])
    for line in lines:
        current = blocks[-1]
        if is_bullet(line):
            current.details.append(unbullet(line))
            last_was_detail = True
            continue
        if last_was_detail and is_continuation(line) and current.details:
            current.details[-1] = f"{current.details[-1]} {line}"
            continue
        dates = find_dates(line)
        if dates:
            if current.has_dates or current.details:
                current = Block()
                blocks.append(current)
            current.start, current.end, rest = dates
            current.has_dates = True
            for part in parts_of(rest):
                remainder, place = split_location(part)
                if place:
                    current.location = place
                if remainder:
                    current.headers.append(remainder)
            last_was_detail = False
            continue
        if is_sentence(line):
            current.details.append(line)
            last_was_detail = True
            continue
        if not anchored and (current.details or (current.has_dates and current.headers)):
            current = Block()
            blocks.append(current)
        current.headers.append(line)
        last_was_detail = False
    return [block for block in blocks if not block.empty()]


def named_blocks(lines: list[str]) -> list[Block]:
    blocks = [Block()]
    last_was_detail = False
    for line in lines:
        current = blocks[-1]
        if is_bullet(line):
            current.details.append(unbullet(line))
            last_was_detail = True
            continue
        if last_was_detail and is_continuation(line) and current.details:
            current.details[-1] = f"{current.details[-1]} {line}"
            continue
        tech = TECH_LINE.match(line)
        if tech:
            current.technologies.extend(
                item.strip() for item in re.split(r"[,;|]", tech.group(1)) if item.strip()
            )
            last_was_detail = False
            continue
        if is_sentence(line):
            current.details.append(line)
            last_was_detail = True
            continue
        if current.headers and (current.details or current.technologies or not result_line(line)):
            current = Block()
            blocks.append(current)
        current.headers.append(line)
        last_was_detail = False
    return [block for block in blocks if not block.empty()]


def result_line(line: str) -> bool:
    remainder = YEAR.sub("", RESULT.sub("", line))
    return RESULT.search(line) is not None and not clean(remainder)


def header_parts(block: Block) -> list[str]:
    parts: list[str] = []
    for header in block.headers:
        for part in parts_of(header):
            remainder, place = split_location(part)
            if place and block.location is None:
                block.location = place
            if remainder:
                parts.append(remainder)
    return parts


def experience_of(block: Block) -> dict[str, Any]:
    parts = header_parts(block)
    roles = [part for part in parts if ROLE.search(strip_accents(part).lower())]
    title = roles[0] if roles else (parts[0] if parts else "")
    others = [part for part in parts if part != title]
    return {
        "title": title,
        "company": others[0] if others else "",
        "location": block.location,
        "start": block.start or "",
        "end": block.end,
        "highlights": block.details,
    }


def is_institution(text: str) -> bool:
    return INSTITUTION.search(strip_accents(text).lower()) is not None or ACRONYM.search(text) is not None


def education_of(block: Block) -> dict[str, Any]:
    parts = header_parts(block)
    institutions = [part for part in parts if is_institution(part)]
    institution = institutions[-1] if institutions else (parts[1] if len(parts) > 1 else "")
    degrees = [part for part in parts if part != institution]
    return {
        "degree": degrees[0] if degrees else "",
        "institution": institution,
        "start": block.start,
        "end": block.end,
    }


def project_of(block: Block, skills: "SkillMatcher") -> dict[str, Any]:
    text = " ".join(block.headers)
    urls = [short_url(match.group()) for match in URL.finditer(" ".join([text, *block.details]))]
    name_parts = parts_of(URL.sub("", block.headers[0])) if block.headers else []
    details = [*parts_of_rest(block.headers[1:]), *block.details]
    technologies = block.technologies or skills.names(URL.sub(" ", " ".join([text, *block.details])))
    return {
        "name": name_parts[0] if name_parts else "",
        "url": urls[0] if urls else None,
        "technologies": technologies,
        "highlights": details,
    }


def parts_of_rest(headers: list[str]) -> list[str]:
    return [clean(URL.sub("", header)) for header in headers if clean(URL.sub("", header))]


def championship_of(block: Block) -> dict[str, Any]:
    text = " | ".join(block.headers)
    result = RESULT.search(text)
    year = YEAR.search(text)
    remainder = RESULT.sub("", text)
    parts = [part for part in parts_of(remainder.replace("|", " | ")) if YEAR.fullmatch(part) is None]
    return {
        "name": parts[0] if parts else "",
        "organizer": parts[1] if len(parts) > 1 else None,
        "date": year.group() if year else None,
        "result": result.group() if result else None,
        "highlights": block.details,
    }


def certification_of(line: str) -> dict[str, Any]:
    url = URL.search(line)
    text = URL.sub("", line)
    year = YEAR.search(text)
    text = re.sub(r"\(\s*(?:\d{1,2}/)?(?:19|20)\d{2}\s*\)", "", text)
    text = re.sub(r"(?:\d{1,2}/)?\b(?:19|20)\d{2}\b", "", text)
    pieces = [clean(piece) for piece in text.split("|") if clean(piece)]
    if len(pieces) == 1:
        dashes = list(re.finditer(r"\s+[\u2013\u2014-]\s+", pieces[0]))
        if dashes:
            issuer = clean(pieces[0][dashes[-1].end() :])
            if any(name in normalize(issuer) for name in ISSUERS):
                pieces = [clean(pieces[0][: dashes[-1].start()]), issuer]
    return {
        "name": pieces[0] if pieces else clean(line),
        "issuer": pieces[1] if len(pieces) > 1 else None,
        "date": year.group() if year else None,
        "url": short_url(url.group()) if url else None,
    }


def certification_items(lines: list[str]) -> list[str]:
    items: list[str] = []
    for line in lines:
        if items and not is_bullet(line) and is_continuation(line):
            items[-1] = f"{items[-1]} {line}"
        else:
            items.append(unbullet(line))
    return items


def language_of(segment: str) -> dict[str, Any] | None:
    plain = normalize(segment)
    name = next((label for key, label in LANGUAGE_NAMES.items() if re.search(rf"\b{key}\b", plain)), None)
    if name is None:
        return None
    cefr = CEFR.search(segment)
    if cefr:
        level = cefr.group(1)
    else:
        level = next((value for word, value in LEVEL_WORDS if word in plain), None)
        if level is None:
            level = "native" if name == "Português" else "B1"
    return {"name": name, "level": level}


class SkillMatcher:
    def __init__(self) -> None:
        self.category = {option: category.key for category in SKILL_CATEGORIES for option in category.options}
        terms = [(option, option) for option in self.category] + [
            (alias, canonical) for alias, canonical in ALIASES.items()
        ]
        terms.sort(key=lambda item: len(item[0]), reverse=True)
        self.patterns = [(self.pattern(term), canonical, len(term) <= 2) for term, canonical in terms]

    @staticmethod
    def pattern(term: str) -> re.Pattern[str]:
        flags = 0 if term.isupper() or len(term) <= 2 else re.IGNORECASE
        return re.compile(rf"(?<![\w+#.]){re.escape(term)}(?![\w+#])", flags)

    def names(self, text: str, short_terms: bool = True) -> list[str]:
        found: list[tuple[int, str]] = []
        taken: list[tuple[int, int]] = []
        for pattern, canonical, short in self.patterns:
            if short and not short_terms:
                continue
            for match in pattern.finditer(text):
                if any(match.start() < end and start < match.end() for start, end in taken):
                    continue
                taken.append((match.start(), match.end()))
                found.append((match.start(), canonical))
        names: list[str] = []
        for _, canonical in sorted(found):
            if canonical not in names:
                names.append(canonical)
        return names

    def grouped(self, lines: list[str], whole_text: bool) -> dict[str, list[str]]:
        groups: dict[str, list[str]] = {category.key: [] for category in SKILL_CATEGORIES}

        def add(category: str, item: str) -> None:
            if item.casefold() not in {existing.casefold() for existing in groups[category]}:
                groups[category].append(item)

        for line in lines:
            labeled = LABELED_LIST.match(unbullet(line))
            label_category = None
            if labeled:
                label = normalize(labeled.group(1))
                label_category = next((key for prefix, key in SKILL_LABELS if label.startswith(prefix)), None)
            for name in self.names(line, short_terms=not whole_text):
                add(self.category[name], name)
            if labeled and label_category:
                for item in re.split(r"[,;|•]", labeled.group(2)):
                    value = item.strip().rstrip(".")
                    if value and len(value.split()) <= 4 and not self.names(value):
                        add(label_category, value)
        return groups


def split_sections(lines: list[str]) -> tuple[list[str], dict[str, list[str]]]:
    header: list[str] = []
    sections: dict[str, list[str]] = {}
    current: list[str] = header
    for line in lines:
        section = section_of(line)
        if section:
            current = sections.setdefault(section, [])
            continue
        current.append(line)
    return header, sections


def contact_of(header: list[str], text: str) -> tuple[dict[str, Any], str, str]:
    email = EMAIL.search(text)
    without_email = EMAIL.sub(" ", text)
    phone = PHONE.search(" ".join(header)) or PHONE.search(without_email)
    links: list[dict[str, str]] = []
    seen: set[str] = set()
    header_text = EMAIL.sub(" ", " | ".join(header))
    for match in URL.finditer(header_text):
        url = short_url(match.group())
        if url.lower() not in seen:
            seen.add(url.lower())
            links.append({"kind": link_kind(url), "url": url})
    for match in URL.finditer(without_email):
        url = short_url(match.group())
        kind = link_kind(url)
        is_profile = kind in ("github", "linkedin", "gitlab") and url.count("/") <= (
            2 if kind == "linkedin" else 1
        )
        if is_profile and url.lower() not in seen:
            seen.add(url.lower())
            links.append({"kind": kind, "url": url})

    location = None
    name = ""
    headline = ""
    for line in header:
        segments = [clean(piece) for piece in HEADER_SEPARATORS.split(EMAIL.sub(" ", line)) if clean(piece)]
        if location is None:
            location = next((place for place in map(location_of, segments) if place), None)
        has_contact = EMAIL.search(line) or PHONE.search(line) or URL.search(EMAIL.sub(" ", line))
        if has_contact or any(location_of(segment) for segment in segments):
            continue
        if not name and 1 < len(line.split()) <= 6 and not re.search(r"\d", line):
            name = nice_name(line.strip())
        elif name and not headline and len(line) <= 100:
            headline = line.strip()
    contact = {
        "email": email.group() if email else None,
        "phone": phone.group().strip() if phone else None,
        "location": location,
        "links": links,
    }
    return contact, name, headline


def parse_resume(text: str) -> tuple[dict[str, Any], list[str]]:
    lines = merge_lone_bullets([line.strip() for line in text.splitlines() if line.strip()])
    header, sections = split_sections(lines)
    contact, name, headline = contact_of(header, text)
    skills = SkillMatcher()

    summary_lines = sections.get("summary", [])
    has_skill_section = "skills" in sections
    skill_lines = sections["skills"] if has_skill_section else lines
    draft: dict[str, Any] = {
        "name": name,
        "headline": headline,
        "contact": contact,
        "summary": " ".join(summary_lines),
        "experiences": [experience_of(block) for block in dated_blocks(sections.get("experiences", []))],
        "projects": [project_of(block, skills) for block in named_blocks(sections.get("projects", []))],
        "education": [education_of(block) for block in dated_blocks(sections.get("education", []))],
        "skills": skills.grouped(skill_lines, whole_text=not has_skill_section),
        "languages": [
            language
            for segment in re.split(r"[,\n;]", "\n".join(sections.get("languages", [])))
            if (language := language_of(segment))
        ],
        "certifications": [
            certification_of(item) for item in certification_items(sections.get("certifications", []))
        ],
        "championships": [
            championship_of(block) for block in named_blocks(sections.get("championships", []))
        ],
    }

    filled = [label for key, label in SECTION_LABELS.items() if filled_section(draft, key)]
    return draft, filled


def filled_section(draft: dict[str, Any], key: str) -> bool:
    if key == "contact":
        contact = draft["contact"]
        return bool(contact["email"] or contact["phone"] or contact["location"] or contact["links"])
    if key == "skills":
        return any(draft["skills"].values())
    return bool(draft[key])
