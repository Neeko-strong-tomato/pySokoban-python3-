import os
import re

MAP_CHARS = set("# $.@*+-")

_map_line_re = re.compile(r'^[#\s\.$@*\+\-]+$')

def parse_level_file(path):
    """
    Lit un fichier de niveau et renvoie (matrix, metadata).
    - leading comment block (lignes commençant par '#' contenant du texte) est extrait en metadata.
    - si une ligne de header contient 'example' (insensible à la casse), le bloc de lignes commentées
      suivant qui ressemble à une carte (lignes commençant par '#' puis des caractères de carte) est IGNORÉ.
    - la carte est constituée des lignes suivantes composées uniquement des caractères de map (regex).
    - les lignes de carte sont normalisées (padding) pour obtenir une matrice rectangulaire.
    """
    if not os.path.exists(path):
        raise FileNotFoundError(path)

    comments = []
    map_lines = []
    with open(path, encoding="utf-8") as f:
        lines = [ln.rstrip("\n") for ln in f]

    i = 0
    # collect leading comment block: lines starting with '#' that contain letters (title/description)
    while i < len(lines) and lines[i].lstrip().startswith("#"):
        stripped_after_hash = lines[i].lstrip()[1:].lstrip()
        # if the comment looks like descriptive text, keep it
        if re.search(r'[A-Za-z]', stripped_after_hash):
            comments.append(stripped_after_hash)
            # if this header line mentions "example", skip the following commented ascii-art block
            if re.search(r'\bexample\b', stripped_after_hash, re.I):
                j = i + 1
                # skip subsequent lines that are comment-lines and look like map rows (after removing '#')
                while j < len(lines) and lines[j].lstrip().startswith("#"):
                    content = lines[j].lstrip()[1:].lstrip()
                    if _map_line_re.match(content):
                        j += 1
                        continue
                    else:
                        break
                i = j
                continue
            i += 1
        else:
            # if it's a comment line but not descriptive (e.g. "# #######"), stop header collection
            break

    # skip blank lines after header
    while i < len(lines) and lines[i].strip() == "":
        i += 1

    # collect map lines: only those lines matching the allowed characters regex
    while i < len(lines):
        ln = lines[i]
        if _map_line_re.match(ln):
            map_lines.append(ln)
        i += 1

    if not map_lines:
        # fallback: try to include any remaining lines that contain map chars
        for ln in lines:
            if any(ch in MAP_CHARS for ch in ln):
                map_lines.append(ln)

    # normalize map: make all rows same width by padding with spaces to the right
    max_width = max((len(ln) for ln in map_lines), default=0)
    matrix = [list(ln.ljust(max_width)) for ln in map_lines]

    # metadata: first non-empty comment line as title (if present)
    title = None
    for c in comments:
        if c.strip():
            title = c.strip()
            break

    meta = {"title": title, "comments": comments}
    return matrix, meta

# helper to find a level path from set/name (optional)
def level_path(base_dir, level_set, level_name):
    # level_name can be int or "levelX"
    name = str(level_name)
    if not name.startswith("level"):
        name = "level" + name
    return os.path.join(base_dir, level_set, name)