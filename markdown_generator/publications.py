
# coding: utf-8

# # Publications markdown generator for academicpages
# 
# Takes a TSV of publications with metadata and converts them for use with [academicpages.github.io](academicpages.github.io). This is an interactive Jupyter notebook, with the core python code in publications.py. Run either from the `markdown_generator` folder after replacing `publications.tsv` with one that fits your format.
# 
# TODO: Make this work with BibTex and other databases of citations, rather than Stuart's non-standard TSV format and citation style.
# 

# ## Data format
# 
# The TSV needs the columns pub_date, category, title, venue, and url_slug, with a header at the top.
# 
# - The authors, no_info, excerpt, and paper_url columns are optional.
# - Older files may supply a quoted-title citation to fill missing authors and publication details.
# - `pub_date` must be formatted as YYYY-MM-DD.
# - The url_slug completes the Markdown filename and the page URL at /publication/YYYY-MM-DD-url-slug.


# ## Import pandas
# 
# We are using the very handy pandas library for dataframes.

# In[2]:

import re
from html import unescape
from pathlib import Path

import pandas as pd


# ## Import TSV
# 
# Pandas makes this easy with the read_csv function. We are using a TSV, so we specify the separator as a tab, or `\t`.
# 
# I found it important to put this data in a tab-separated values format, because there are a lot of commas in this kind of data and comma-separated values can get messed up. However, you can modify the import statement, as pandas also has read_excel(), read_json(), and others.

# In[3]:

publications = pd.read_csv("publications.tsv", sep="\t", header=0, dtype=str, keep_default_na=False)
publications


# ## Escape special characters
# 
# YAML is very picky about how it takes a valid string, so we are replacing single and double quotes (and ampersands) with their HTML encoded equivilents. This makes them look not so readable in raw format, but they are parsed and rendered nicely.

# In[4]:

html_escape_table = {
    "&": "&amp;",
    '"': "&quot;",
    "'": "&apos;"
    }

def html_escape(text):
    """Produce entities within text."""
    return "".join(html_escape_table.get(c,c) for c in text)


def publication_details(item):
    """Read structured fields, with a fallback for older quoted-title citations."""
    authors = item.get("authors", "").strip()
    details = item.get("no_info", "").strip()
    citation = unescape(item.get("citation", ""))
    title = re.search(r'["“]\s*' + re.escape(unescape(item.title)) + r'\s*[,.]?["”]', citation)
    if title:
        citation_authors = citation[:title.start()].strip()
        year = item.pub_date[:4]
        if not authors:
            authors = re.sub(rf"\s*\({re.escape(year)}\)\.?\s*$", "", citation_authors).rstrip(", ")
        if not details:
            suffix = re.search(rf",\s*{re.escape(year)},\s*(.+)$", citation[title.end():])
            if suffix:
                details = suffix[1].removesuffix(".")
    return authors, details


# ## Creating the markdown files
# 
# Each row becomes a Markdown file. The page templates generate citations from its YAML fields.

# In[5]:

output_dir = Path("../content/_publication")
for row, item in publications.iterrows():
    html_filename = item.pub_date + "-" + item.url_slug
    md_filename = Path(html_filename + ".md").name
    authors, details = publication_details(item)

    md = '---\ntitle: "' + html_escape(item.title) + '"\n'
    md += """collection: publication"""
    md += """\ncategory: """ + item.category
    md += """\npermalink: /publication/""" + html_filename
    md += "\ndate: " + item.pub_date
    md += "\nvenue: '" + html_escape(item.venue) + "'"

    for field, value in (
        ("authors", authors),
        ("no_info", details),
        ("excerpt", item.get("excerpt", "")),
        ("paperurl", item.get("paper_url", "")),
    ):
        if value.strip():
            md += f"\n{field}: '{html_escape(value)}'"

    (output_dir / md_filename).write_text(md + "\n---\n", encoding="utf-8")


