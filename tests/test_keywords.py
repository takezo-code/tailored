from tailored.matching.keywords import Term, extract_terms, score

JOB = """Vaga: Desenvolvedora Backend
Procuramos uma pessoa com experiência em Python e FastAPI.
Requisitos: Python, PostgreSQL, Docker e testes automatizados.
Diferencial: AWS, Node.js e C#."""


def keys(terms: list[Term]) -> list[str]:
    return [term.key for term in terms]


def test_ignores_stopwords_and_generic_job_words() -> None:
    found = keys(extract_terms(JOB))

    for word in ["vaga", "procuramos", "pessoa", "experiencia", "requisitos", "em", "com", "uma"]:
        assert word not in found


def test_ranks_repeated_and_technical_terms_first() -> None:
    terms = extract_terms(JOB)

    assert terms[0].label == "Python"
    assert terms[0].weight == 4
    assert {"fastapi", "postgresql", "docker", "aws", "node.js", "c#"} <= set(keys(terms))


def test_plain_words_weigh_less_than_technical_terms() -> None:
    weights = {term.key: term.weight for term in extract_terms(JOB)}

    assert weights["testes"] == 1
    assert weights["docker"] == 2


def test_compares_without_case_or_accents() -> None:
    terms = [Term("integracao", "Integração", 1), Term("python", "Python", 1)]

    result = score("INTEGRAÇÃO contínua com python", terms)

    assert result.score == 100
    assert result.missing == []


def test_scores_by_weight_and_lists_missing_terms_by_importance() -> None:
    terms = [Term("python", "Python", 4), Term("aws", "AWS", 2), Term("testes", "testes", 1)]

    result = score("Python e testes", terms)

    assert result.score == 71
    assert result.matched == ["Python", "testes"]
    assert result.missing == ["AWS"]


def test_keeps_accents_in_labels_but_matches_without_them() -> None:
    terms = extract_terms("Vaga para Sênior em Integração")

    assert [term.label for term in terms] == ["Sênior", "Integração"]
    assert score("senior integracao", terms).score == 100


def test_ignores_tokens_without_letters() -> None:
    assert keys(extract_terms("4+ anos com Python 3.12 e 100% remoto")) == ["python"]


def test_a_job_without_terms_scores_zero() -> None:
    assert score("Python", []).score == 0


def test_keeps_the_limit_of_terms() -> None:
    text = " ".join(f"Tool{index}" for index in range(50))

    assert len(extract_terms(text, limit=10)) == 10


def test_ignores_emails_hours_and_generic_ad_words() -> None:
    text = "Envie para vagas@gmail.com. Horário: das 9h às 16h30. Idade: 18+. Noções de SQL e afins."

    labels = {term.label for term in extract_terms(text)}

    assert "SQL" in labels
    assert not labels & {"gmail.com", "9h", "16h30", "Idade", "Horário", "Noções", "afins"}
