import html
import json
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parent
CONTENT = ROOT / "content"
OUTPUT = ROOT / "dist"
LOCALES = {
    "en": ("/", "English", "en_US"),
    "it": ("/it/", "Italiano", "it_IT"),
}
ASSETS = ("profile.css", "theme.js", "favicon.ico", "Mattia-Rengo.html", "images/Mattia.jpg")


def read_content(name):
    return json.loads((CONTENT / f"{name}.json").read_text(encoding="utf-8"))


def escape(value):
    return html.escape(value, quote=True)


def link(url, label, attributes=""):
    return f'<a href="{escape(url)}"{attributes}>{escape(label)}</a>'


def article(title, meta, body):
    return (
        f'      <article>\n        <h3>{escape(title)}</h3>\n'
        f'        <p class="meta">{meta}</p>\n        {body}\n      </article>'
    )


def section(identifier, title, body):
    return f'    <section id="{identifier}" aria-labelledby="{identifier}-heading">\n      <h2 id="{identifier}-heading">{escape(title)}</h2>\n{body}\n    </section>'


def period(record, copy):
    def format_date(value):
        parts = value.split("-")
        if len(parts) == 1:
            return f'<time datetime="{escape(value)}">{escape(value)}</time>'
        year, month = parts[:2]
        label = f"{copy['months'][int(month) - 1]} {year}"
        if len(parts) == 3:
            label = f"{int(parts[2])} {label}"
        return f'<time datetime="{escape(value)}">{escape(label)}</time>'

    end = format_date(record['end']) if record.get('end') else escape(copy['present'])
    return f"{format_date(record['start'])} – {end}"


def render_experience(shared, copy):
    articles = []
    for identifier, facts in shared["experience"].items():
        item = copy["experience"][identifier]
        meta = f'{escape(shared["employer"])} · {period(facts, copy)} · {escape(item["mode"])}'
        bullets = "".join(f"\n          <li>{escape(text)}</li>" for text in item["bullets"])
        body = f'<p>{escape(item["scope"])}</p>\n        <ul>{bullets}\n        </ul>'
        articles.append(article(item["title"], meta, body))
    return "\n".join(articles)


def render_cards(shared, copy):
    degrees = []
    for identifier, facts in shared["degrees"].items():
        item = copy["degrees"][identifier]
        meta = f'{link(facts["organization_url"], item["organization"])} · {period(facts, copy)}'
        degrees.append(article(item["title"], meta, f'<p>{escape(item["detail"])}</p>'))

    credentials = []
    for identifier, facts in shared["credentials"].items():
        meta = f'{escape(facts["organization"])} · {escape(facts["year"])}'
        credentials.append(article(facts["title"], meta, f'<p>{escape(copy["credentials"][identifier])}</p>'))

    courses = []
    for identifier, facts in shared["courses"].items():
        meta = f'{escape(facts["organization"])} · {escape(copy["courses"][identifier])}'
        label = copy["course_label"].format(course=facts["title"])
        courses.append(article(facts["title"], meta, f'<p class="links">{link(facts["credential_url"], label)}</p>'))

    return ["      <div class=\"cards\">\n" + "\n".join(cards) + "\n      </div>" for cards in (degrees, credentials, courses)]


def render_page(language, shared, copy):
    path, _, social_language = LOCALES[language]
    canonical = shared["origin"] + path
    title = copy["title"]
    display_name = f'{shared["honorificPrefix"]} {shared["name"]}'
    alternates = "\n".join(
        f'  <link rel="alternate" hreflang="{lang}" href="{escape(shared["origin"] + params[0])}">'
        for lang, params in LOCALES.items()
    )
    person = json.dumps({
        "@context": "https://schema.org",
        "@type": "Person",
        "@id": shared["origin"] + "/#mattia-rengo",
        "name": shared["name"],
        "honorificPrefix": shared["honorificPrefix"],
        "jobTitle": shared["role"],
        "url": shared["origin"] + "/",
        "image": shared["origin"] + "/images/Mattia.jpg",
        "description": copy["description"],
        "sameAs": [shared["linkedin"], shared["github"]],
    }, ensure_ascii=False).replace("<", r"\u003c")
    languages = "".join(
        link(params[0], params[1], f' lang="{lang}" hreflang="{lang}"' + (' aria-current="page"' if lang == language else ""))
        for lang, params in LOCALES.items()
    )
    theme_options = "".join(f'<option value="{value}">{escape(label)}</option>' for value, label in copy["themes"].items())
    navigation = "".join(link("#" + key, label) for key, label in copy["nav"].items())
    primary_cv = link(shared["downloads"][language], copy["cv"][language], ' class="primary"')
    other_language = "it" if language == "en" else "en"
    other_cv = link(shared["downloads"][other_language], copy["cv"][other_language], f' lang="{other_language}"')
    cv_links = f'{primary_cv}{other_cv}{link(shared["linkedin"], "LinkedIn")}'
    specialties = "<br>".join(map(escape, copy["specialties"]))

    def para(text):
        return f"      <p>{escape(text)}</p>"

    def proof_links(group):
        return " · ".join(link(url, copy["proofs"][key]) for key, url in shared[group].items())

    experience = render_experience(shared, copy)
    skills = []
    for skill in copy["skills"]:
        label, examples = skill.split(": ", 1)
        skills.append(f"        <li><strong>{escape(label)}</strong> {escape(examples)}</li>")
    degree_cards, credential_cards, course_cards = render_cards(shared, copy)
    registration = shared["registration"]
    register_link = link(registration["url"], copy["register"].format(number=registration["number"]))
    course_intro = para(copy["course_intro"]) + f'\n      <p class="links">{link(shared["linkedin"], "LinkedIn")}</p>'
    projects = []
    for name, project in shared["personalProjects"].items():
        description = escape(copy["project_descriptions"][name])
        registry = ""
        if "registry" in project:
            registry = f' {link(project["registry"], copy["project_registry_labels"][name])}.'
        projects.append(f'        <li>{link(project["repository"], name)}. {description}{registry}</li>')
    project_list = "\n".join(projects)
    public_work = (
        f'      <article><h3>{escape(copy["publications"]["title"])}</h3>\n'
        f'{para(copy["publications"]["description"])}\n      <p class="links">{proof_links("publications")}</p></article>\n'
        f'      <article><h3>{escape(copy["contributions_title"])}</h3>\n'
        f'{para(copy["contributions_intro"])}\n      <p class="links">{proof_links("contributions")}</p></article>\n'
        f'      <article><h3>{escape(copy["personal_projects"])}</h3>\n'
        f'      <ul>\n{project_list}\n      </ul>\n'
        f'      <p class="links">{link(shared["support"], copy["support"])}</p></article>'
    )
    contacts = " · ".join((
        link("mailto:" + shared["email"], copy["email"]),
        link(shared["linkedin"], "LinkedIn"),
        link(shared["github"], "GitHub"),
    ))
    bodies = {
        "experience": experience,
        "skills": '      <ul class="skills">\n' + "\n".join(skills) + "\n      </ul>",
        "education": degree_cards + "\n" + para(copy["languages"]),
        "registration": para(copy["registration"]) + f'\n      <p class="links">{register_link}</p>',
        "credentials": credential_cards,
        "courses": course_intro + "\n" + course_cards,
        "public-work": public_work,
        "recognition": para(copy["recognition"]),
        "sharing": para(copy["sharing"]),
        "contact": para(copy["contact"]) + f'\n      <p class="links">{contacts}</p>',
    }
    sections = "\n".join(section(key, copy["sections"][key], body) for key, body in bodies.items())
    image_url = shared["origin"] + "/images/Mattia.jpg"

    return f'''<!doctype html>
<html lang="{language}">
<head>
  <meta charset="utf-8">
  <meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self'; base-uri 'none'; form-action 'none'; object-src 'none'">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="color-scheme" content="light dark">
  <meta name="referrer" content="strict-origin-when-cross-origin">
  <title>{escape(title)}</title>
  <meta name="description" content="{escape(copy["description"])}">
  <link rel="canonical" href="{escape(canonical)}">
{alternates}
  <link rel="alternate" hreflang="x-default" href="{escape(shared["origin"] + "/")}">
  <meta property="og:type" content="website">
  <meta property="og:title" content="{escape(title)}">
  <meta property="og:description" content="{escape(copy["description"])}">
  <meta property="og:url" content="{escape(canonical)}">
  <meta property="og:locale" content="{social_language}">
  <meta property="og:locale:alternate" content="{LOCALES[other_language][2]}">
  <meta property="og:image" content="{escape(image_url)}">
  <meta property="og:image:alt" content="{escape(shared["name"])}">
  <link rel="icon" href="/favicon.ico" sizes="any">
  <script src="/theme.js"></script>
  <link rel="stylesheet" href="/profile.css">
  <script type="application/ld+json">{person}</script>
</head>
<body>
  <a class="skip" href="#main">{escape(copy["skip"])}</a>
  <header class="wrap navigation">
    {link(path, display_name, ' class="brand" lang="it"')}
    <nav class="main-nav" aria-label="{escape(copy["navigation"])}">{navigation}</nav>
    <div class="preferences">
      <nav class="languages" aria-label="{escape(copy["language"])}">{languages}</nav>
      <label class="theme" hidden>{escape(copy["theme"])} <select id="theme">{theme_options}</select></label>
    </div>
  </header>
  <main id="main" class="wrap" tabindex="-1">
    <section class="hero" aria-labelledby="profile-heading">
      <div>
        <p class="eyebrow">{escape(copy["location"])} · {escape(copy["remote"])}</p>
        <h1 id="profile-heading">{escape(shared["role"])}</h1>
        <p class="focus">{specialties}</p>
        <div class="actions">{cv_links}</div>
        <p class="intro">{escape(copy["intro"])}</p>
      </div>
      <img class="portrait" src="/images/Mattia.jpg" alt="{escape(shared["name"])}" width="240" height="240">
    </section>
{sections}
  </main>
  <footer class="wrap"><p lang="it">{escape(display_name)}</p></footer>
</body>
</html>
'''


def build():
    shared = read_content("shared")
    locales = {language: read_content(language) for language in LOCALES}
    expected = (*ASSETS, *(path.lstrip("/") for path in shared["downloads"].values()),
                "index.html", "it/index.html", "robots.txt", "sitemap.xml")
    OUTPUT.mkdir(exist_ok=True)
    unexpected = {
        item.relative_to(OUTPUT).as_posix()
        for item in OUTPUT.rglob("*") if not item.is_dir()
    } - set(expected)
    if unexpected:
        raise ValueError(f"Unexpected files in dist: {', '.join(sorted(unexpected))}")

    for language, copy in locales.items():
        dest = OUTPUT / LOCALES[language][0].lstrip("/")
        dest.mkdir(exist_ok=True)
        (dest / "index.html").write_text(render_page(language, shared, copy), encoding="utf-8", newline="\n")

    for name in (*ASSETS, *(path.lstrip("/") for path in shared["downloads"].values())):
        dest = OUTPUT / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / name, dest)

    urls = "\n".join(f"  <url><loc>{escape(shared['origin'] + route[0])}</loc></url>" for route in LOCALES.values())
    (OUTPUT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}\n</urlset>\n',
        encoding="utf-8", newline="\n",
    )
    (OUTPUT / "robots.txt").write_text(
        f'User-agent: *\nAllow: /\nSitemap: {shared["origin"]}/sitemap.xml\n',
        encoding="utf-8", newline="\n",
    )


if __name__ == "__main__":
    build()
