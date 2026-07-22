"""Site_Const — образовательный сайт «Конституция Республики Казахстан».

Показывает статьи Конституции РК с понятными пояснениями и жизненными
примерами на двух языках (русский / қазақша), с тестом на самопроверку.
"""
import json
from pathlib import Path

from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"

SUPPORTED_LANGS = ("ru", "kz")
DEFAULT_LANG = "ru"


def load_json(name):
    with open(DATA_DIR / name, "r", encoding="utf-8") as f:
        return json.load(f)


CONSTITUTION = load_json("constitution.json")
QUIZ = load_json("quiz.json")
UI = load_json("ui.json")
CHANGES = load_json("changes.json")


def current_lang():
    """Язык из ?lang=..., с откатом на язык по умолчанию."""
    lang = request.args.get("lang", DEFAULT_LANG)
    return lang if lang in SUPPORTED_LANGS else DEFAULT_LANG


@app.context_processor
def inject_globals():
    """Общие переменные для всех шаблонов: язык, строки интерфейса, помощники."""
    lang = current_lang()
    other = "kz" if lang == "ru" else "ru"

    def switch_lang_url():
        # Ссылка на текущую страницу, но на другом языке.
        args = request.args.to_dict()
        args["lang"] = other
        return url_for(request.endpoint, **args)

    return {
        "lang": lang,
        "t": UI[lang],
        "switch_lang_url": switch_lang_url,
        "meta": CONSTITUTION["meta"],
    }


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/constitution")
def constitution_page():
    lang = current_lang()
    query = request.args.get("q", "").strip().lower()

    sections = []
    for section in CONSTITUTION["sections"]:
        articles = []
        for art in section["articles"]:
            if query:
                haystack_parts = [str(art["number"]), art["text"][lang]]
                if "explanation" in art:
                    haystack_parts.append(art["explanation"][lang])
                if "example" in art:
                    haystack_parts.append(art["example"][lang])
                haystack = " ".join(haystack_parts).lower()
                if query not in haystack:
                    continue
            articles.append(art)
        if articles:
            sections.append({"id": section["id"], "title": section["title"], "articles": articles})

    return render_template("constitution.html", sections=sections, query=query)


@app.route("/changes")
def changes_page():
    return render_template("changes.html", items=CHANGES["items"])


@app.route("/quiz", methods=["GET", "POST"])
def quiz_page():
    lang = current_lang()

    if request.method == "POST":
        results = []
        score = 0
        for i, q in enumerate(QUIZ):
            given = request.form.get(f"q{i}")
            correct_index = q["answer_index"]
            correct_option = q["options"][lang][correct_index]
            is_correct = given == correct_option
            if is_correct:
                score += 1
            results.append({
                "question": q["question"][lang],
                "given": given,
                "correct": correct_option,
                "is_correct": is_correct,
                "explanation": q["explanation"][lang],
            })
        return render_template(
            "quiz_result.html",
            results=results,
            score=score,
            total=len(QUIZ),
        )

    questions = [
        {"question": q["question"][lang], "options": q["options"][lang]}
        for q in QUIZ
    ]
    return render_template("quiz.html", questions=questions)


if __name__ == "__main__":
    app.run(debug=True)
