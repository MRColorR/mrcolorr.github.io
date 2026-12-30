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
    "es": ("/es/", "Español", "es_ES"),
    "pt-BR": ("/pt-br/", "Português (Brasil)", "pt_BR"),
    "fr": ("/fr/", "Français", "fr_FR"),
    "de": ("/de/", "Deutsch", "de_DE"),
    "zh-Hans": ("/zh-hans/", "简体中文", "zh_CN"),
}
ASSETS = ("profile.css", "theme.js", "language.js", "favicon.ico", "Mattia-Rengo.html", "images/Mattia.jpg", "images/og-image.png")


def read_content(name):
    return json.loads((CONTENT / f"{name}.json").read_text(encoding="utf-8"))


def escape(value):
    return html.escape(value, quote=True)


def link(url, label, attributes=""):
    return f'<a href="{escape(url)}"{attributes}>{escape(label)}</a>'


def brand(path, name):
    return (f'<a href="{escape(path)}" class="brand">'
            f'<span class="brand-full">{escape(name)}</span>'
            '<span class="brand-compact" aria-hidden="true">MR</span></a>')


def article(title, meta, body):
    return (
        f'      <article>\n        <h3>{escape(title)}</h3>\n'
        f'        <p class="meta">{meta}</p>\n        {body}\n      </article>'
    )


def section(identifier, title, body):
    return f'    <section id="{identifier}" aria-labelledby="{identifier}-heading">\n      <h2 id="{identifier}-heading">{escape(title)}</h2>\n{body}\n    </section>'


def period(record, copy, language="en"):
    def format_date(value):
        parts = value.split("-")
        if len(parts) == 1:
            return f'<time datetime="{escape(value)}">{escape(value)}</time>'
        year, month = parts[:2]
        if language == "zh-Hans":
            label = f"{year}年{int(month)}月"
            if len(parts) == 3:
                label = f"{label}{int(parts[2])}日"
        else:
            label = f"{copy['months'][int(month) - 1]} {year}"
            if len(parts) == 3:
                label = f"{int(parts[2])} {label}"
        return f'<time datetime="{escape(value)}">{escape(label)}</time>'

    end = format_date(record['end']) if record.get('end') else escape(copy['present'])
    return f"{format_date(record['start'])} – {end}"


def render_experience(shared, copy, language="en"):
    articles = []
    for identifier, facts in shared["experience"].items():
        item = copy["experience"][identifier]
        meta = f'{escape(shared["employer"])} · {period(facts, copy, language)} · {escape(item["mode"])}'
        bullets = "".join(f"\n          <li>{escape(text)}</li>" for text in item["bullets"])
        body = f'<p>{escape(item["scope"])}</p>\n        <ul>{bullets}\n        </ul>'
        articles.append(article(item["title"], meta, body))
    return "\n".join(articles)


def render_cards(shared, copy, language="en"):
    degrees = []
    for identifier, facts in shared["degrees"].items():
        item = copy["degrees"][identifier]
        meta = f'{link(facts["organization_url"], item["organization"])} · {period(facts, copy, language)}'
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


def render_page(language, shared, copy, privacy):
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
    social_alternates = "\n".join(
        f'  <meta property="og:locale:alternate" content="{params[2]}">'
        for lang, params in LOCALES.items() if lang != language
    )
    language_options = "".join(
        f'<option value="{escape(params[0])}" lang="{lang}" data-lang="{lang}"'
        + (" selected" if lang == language else "")
        + f'>{escape(params[1])}</option>'
        for lang, params in LOCALES.items()
    )
    language_links = "".join(
        link(params[0], params[1], f' lang="{lang}" hreflang="{lang}"' + (' aria-current="page"' if lang == language else ""))
        for lang, params in LOCALES.items()
    )
    theme_options = "".join(f'<option value="{value}">{escape(label)}</option>' for value, label in copy["themes"].items())
    navigation = "".join(link("#" + key, copy["nav"][key]) for key in ("experience", "public-work", "skills", "contact"))
    # Europass CVs exist in English and Italian only: other locales lead with
    # the English CV and offer the Italian one as the alternative.
    primary_language = language if language in shared["downloads"] else "en"
    primary_cv = link(shared["downloads"][primary_language], copy["cv"][primary_language], ' class="primary"')
    other_language = "it" if primary_language == "en" else "en"
    other_cv = link(shared["downloads"][other_language], copy["cv"][other_language], f' lang="{other_language}"')
    cv_links = f'{primary_cv}{other_cv}{link(shared["linkedin"], "LinkedIn")}'
    specialties = "<br>".join(map(escape, copy["specialties"]))

    def para(text):
        return f"      <p>{escape(text)}</p>"

    experience = render_experience(shared, copy, language)
    skills = []
    for skill in copy["skills"]:
        label, examples = skill.split(": ", 1)
        skills.append(f"        <li><strong>{escape(label)}</strong> {escape(examples)}</li>")
    degree_cards, credential_cards, course_cards = render_cards(shared, copy, language)
    registration = shared["registration"]
    register_link = link(registration["url"], copy["register"].format(number=registration["number"]))
    course_intro = para(copy["course_intro"]) + f'\n      <p class="links">{link(shared["linkedin"], "LinkedIn")}</p>'
    github_metric = link(shared["github"] + "?tab=repositories", copy["github_stars"])
    docker_metric = link(shared["docker_hub_profile"], copy["docker_hub_pulls"])
    project_links = {name: link(url, name) for name, url in shared["contribution_projects"].items()}
    contribution_intro = escape(copy["contributions_intro"]).format(**project_links)
    publication_links = " · ".join(link(url, copy["proofs"][key]) for key, url in shared["publications"].items())
    public_work = (
        f'      <article><h3>{escape(copy["publications"]["title"])}</h3>\n'
        f'{para(copy["publications"]["description"])}\n      <p class="links">{publication_links}</p></article>\n'
        f'      <article><h3>{escape(copy["contributions_title"])}</h3>\n'
        f'      <p>{contribution_intro}</p>\n'
        f'      <p>{escape(copy["personal_projects_intro"])} {github_metric} '
        f'{escape(copy["container_images_intro"])} {docker_metric}.</p></article>'
    )
    contacts = " · ".join((
        link("mailto:" + shared["email"], copy["email"]),
        link(shared["linkedin"], "LinkedIn"),
        link(shared["github"], "GitHub"),
    ))
    bodies = {
        "experience": experience,
        "public-work": public_work,
        "skills": '      <ul class="skills">\n' + "\n".join(skills) + "\n      </ul>",
        "education": degree_cards + "\n" + para(copy["languages"]),
        "registration": para(copy["registration"]) + f'\n      <p class="links">{register_link}</p>',
        "credentials": credential_cards,
        "courses": course_intro + "\n" + course_cards,
        "recognition": para(copy["recognition"]),
        "sharing": para(copy["sharing"]),
        "contact": para(copy["contact"]) + f'\n      <p class="links">{contacts}</p>',
    }
    sections = "\n".join(section(key, copy["sections"][key], body) for key, body in bodies.items())
    image_url = shared["origin"] + "/images/og-image.png"

    return f'''<!doctype html>
<html lang="{language}">
<head>
  <meta charset="utf-8">
  <meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self'; base-uri 'none'; form-action 'none'; object-src 'none'">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="color-scheme" content="light dark">
  <meta name="theme-color" media="(prefers-color-scheme: light)" content="#fbfcfe">
  <meta name="theme-color" media="(prefers-color-scheme: dark)" content="#111923">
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
{social_alternates}
  <meta property="og:image" content="{escape(image_url)}">
  <meta property="og:image:type" content="image/png">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta property="og:image:alt" content="{escape(shared["name"])}">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{escape(title)}">
  <meta name="twitter:description" content="{escape(copy["description"])}">
  <meta name="twitter:image" content="{escape(image_url)}">
  <meta name="twitter:image:alt" content="{escape(shared["name"])}">
  <link rel="icon" href="/favicon.ico" sizes="any">
  <script src="/language.js"></script>
  <script src="/theme.js"></script>
  <link rel="stylesheet" href="/profile.css">
  <script type="application/ld+json">{person}</script>
</head>
<body>
  <a class="skip" href="#main">{escape(copy["skip"])}</a>
  <header class="wrap navigation">
    {brand(path, display_name)}
    <nav class="main-nav" aria-label="{escape(copy["navigation"])}">{navigation}</nav>
    <details class="mobile-nav"><summary><span class="menu-label">{escape(copy["menu"])}</span><span class="menu-icon" aria-hidden="true">&#9776;</span><span class="close-icon" aria-hidden="true">&#215;</span></summary><nav aria-label="{escape(copy["navigation"])}">{navigation}</nav></details>
    <div class="preferences">
      <label class="language" hidden><span class="pref-label">{escape(copy["language"])}</span> <select id="language">{language_options}</select></label>
      <noscript><details class="language-menu"><summary>{escape(copy["language"])}</summary><nav aria-label="{escape(copy["language"])}">{language_links}</nav></details></noscript>
      <label class="theme" hidden><span class="pref-label">{escape(copy["theme"])}</span> <select id="theme">{theme_options}</select></label>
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
  <footer class="wrap"><p lang="it">{escape(display_name)}</p>{link(path + "privacy/", privacy["title"])}</footer>
</body>
</html>
'''


def render_privacy(language, shared, copy, notice):
    path, _, social_language = LOCALES[language]
    route = path + "privacy/"
    origin = shared["origin"]
    canonical = origin + route
    alternates = "\n".join(
        f'<link rel="alternate" hreflang="{lang}" href="{escape(origin + params[0] + "privacy/")}">'
        for lang, params in LOCALES.items()
    )
    language_options = "".join(
        f'<option value="{escape(params[0] + "privacy/")}" lang="{lang}" data-lang="{lang}"'
        + (" selected" if lang == language else "") + f'>{escape(params[1])}</option>'
        for lang, params in LOCALES.items()
    )
    language_links = "".join(
        link(params[0] + "privacy/", params[1], f' lang="{lang}" hreflang="{lang}"'
             + (' aria-current="page"' if lang == language else ""))
        for lang, params in LOCALES.items()
    )
    theme_options = "".join(
        f'<option value="{value}">{escape(label)}</option>' for value, label in copy["themes"].items()
    )
    sections = []
    for key in ("controller", "hosting", "preferences", "contact", "rights"):
        body = f'<p>{escape(notice[key])}</p>'
        if key == "controller":
            body += f'<p>{link("mailto:" + shared["email"], shared["email"])}</p>'
        elif key == "hosting":
            body += ('<ul><li>' + link("https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement", notice["github_policy"])
                     + '</li><li>' + link("https://docs.github.com/en/pages/getting-started-with-github-pages/what-is-github-pages#data-collection", notice["github_pages"]) + '</li></ul>')
        elif key == "rights":
            body += f'<p>{link("https://www.garanteprivacy.it/", notice["authority"])}</p>'
        sections.append(section(key, notice[key + "_heading"], body))
    title = notice["title"] + " | " + shared["name"]
    return f"""<!doctype html>
<html lang="{language}">
<head>
  <meta charset="utf-8">
  <meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self'; base-uri 'none'; form-action 'none'; object-src 'none'">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="color-scheme" content="light dark">
  <meta name="theme-color" media="(prefers-color-scheme: light)" content="#fbfcfe">
  <meta name="theme-color" media="(prefers-color-scheme: dark)" content="#111923">
  <meta name="referrer" content="strict-origin-when-cross-origin">
  <title>{escape(title)}</title>
  <meta name="description" content="{escape(notice["description"])}">
  <link rel="canonical" href="{escape(canonical)}">
  {alternates}
  <link rel="alternate" hreflang="x-default" href="{escape(origin + "/privacy/")}">
  <meta property="og:type" content="website">
  <meta property="og:title" content="{escape(title)}">
  <meta property="og:description" content="{escape(notice["description"])}">
  <meta property="og:url" content="{escape(canonical)}">
  <meta property="og:locale" content="{social_language}">
  <meta property="og:image" content="{escape(origin + "/images/og-image.png")}">
  <meta property="og:image:type" content="image/png">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta property="og:image:alt" content="{escape(shared["name"])}">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{escape(title)}">
  <meta name="twitter:description" content="{escape(notice["description"])}">
  <meta name="twitter:image" content="{escape(origin + "/images/og-image.png")}">
  <meta name="twitter:image:alt" content="{escape(shared["name"])}">
  <link rel="icon" href="/favicon.ico" sizes="any">
  <script src="/language.js"></script>
  <script src="/theme.js"></script>
  <link rel="stylesheet" href="/profile.css">
</head>
<body>
  <a class="skip" href="#main">{escape(copy["skip"])}</a>
  <header class="wrap navigation privacy-navigation">
    {brand(path, shared["name"])}
    <div class="preferences">
      <label class="language" hidden><span class="pref-label">{escape(copy["language"])}</span> <select id="language">{language_options}</select></label>
      <noscript><details class="language-menu"><summary>{escape(copy["language"])}</summary><nav aria-label="{escape(copy["language"])}">{language_links}</nav></details></noscript>
      <label class="theme" hidden><span class="pref-label">{escape(copy["theme"])}</span> <select id="theme">{theme_options}</select></label>
    </div>
  </header>
  <main id="main" class="wrap privacy" tabindex="-1">
    <h1>{escape(notice["title"])}</h1>
    {"".join(sections)}
    <p>{link(path, notice["back"])}</p>
  </main>
  <footer class="wrap"><p>{escape(shared["name"])}</p></footer>
</body>
</html>
"""


def build():
    shared = read_content("shared")
    locales = {language: read_content(language) for language in LOCALES}
    privacy = read_content("privacy")
    if set(privacy) != set(LOCALES) or any(set(notice) != set(privacy["en"]) for notice in privacy.values()):
        raise ValueError("Incomplete privacy notice translations")
    expected = (*ASSETS, *(path.lstrip("/") for path in shared["downloads"].values()),
                *(params[0].lstrip("/") + "index.html" for params in LOCALES.values()),
                *(params[0].lstrip("/") + "privacy/index.html" for params in LOCALES.values()),
                "robots.txt", "sitemap.xml")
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
        (dest / "index.html").write_text(render_page(language, shared, copy, privacy[language]), encoding="utf-8", newline="\n")
        privacy_dest = dest / "privacy"
        privacy_dest.mkdir(exist_ok=True)
        (privacy_dest / "index.html").write_text(render_privacy(language, shared, copy, privacy[language]), encoding="utf-8", newline="\n")

    for name in (*ASSETS, *(path.lstrip("/") for path in shared["downloads"].values())):
        dest = OUTPUT / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / name, dest)

    from scripts.png_info import png_dimensions
    if png_dimensions(OUTPUT / "images/og-image.png") != (1200, 630):
        raise ValueError("Social preview must be 1200 × 630 PNG")

    def sitemap_url(route, suffix=""):
        links = "".join(
            f'<xhtml:link rel="alternate" hreflang="{lang}" href="{escape(shared["origin"] + params[0] + suffix)}"/>'
            for lang, params in LOCALES.items()
        )
        links += f'<xhtml:link rel="alternate" hreflang="x-default" href="{escape(shared["origin"] + "/" + suffix)}"/>'
        return f"  <url><loc>{escape(shared['origin'] + route[0] + suffix)}</loc>{links}</url>"

    urls = "\n".join(sitemap_url(route, suffix) for suffix in ("", "privacy/") for route in LOCALES.values())
    (OUTPUT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
        f'xmlns:xhtml="http://www.w3.org/1999/xhtml">\n{urls}\n</urlset>\n',
        encoding="utf-8", newline="\n",
    )
    (OUTPUT / "robots.txt").write_text(
        f'User-agent: *\nAllow: /\nSitemap: {shared["origin"]}/sitemap.xml\n',
        encoding="utf-8", newline="\n",
    )


if __name__ == "__main__":
    build()
