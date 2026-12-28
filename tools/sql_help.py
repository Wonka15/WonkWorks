"""🟢 HOW IT WORKS: finds typing mistakes in store/projects.sql and explains them with the line number.
The database only says things like "syntax error", so this reads the file the way a person would, one line at a time.
🟣 BEGINNER TIP: phones love to change ' into a curly quote. That is the most common mistake, and this points at it.
🔴 DEBUG: tests/test_typing_mistakes.py makes each mistake on purpose. Add a new one there when you add a check here."""
import re

CURLY = "\u2018\u2019\u201c\u201d\u00b4`"


def pieces(line):
    """Cuts a line into texts, numbers, words and signs, and drops the -- note at its end.
    Gives back the pieces, and True when a text starts but never ends."""
    found, i = [], 0
    while i < len(line):
        c = line[i]
        if line.startswith("--", i):
            break
        if c == "'":
            end = i + 1
            while end < len(line):
                if line[end] == "'":
                    if line[end + 1:end + 2] != "'":
                        break
                    end += 1
                end += 1
            if end >= len(line):
                return found, True
            found.append(("text", line[i + 1:end]))
            i = end + 1
        elif c.isspace():
            i += 1
        elif c.isalnum() or c in "_-+.":
            word = re.match(r"[\w.+-]+", line[i:])[0]
            found.append(("word", word))
            i += len(word)
        else:
            found.append(("sign", c))
            i += 1
    return found, False


def typing_mistakes(sql):
    """Gives back a list of (line number, what is wrong)."""
    out, before = [], None
    for number, line in enumerate(sql.splitlines(), 1):
        found, open_text = pieces(line)
        curly = [p for p in found if p[0] == "sign" and p[1] in CURLY]
        if curly:
            out.append((number, f"there is a curly quote {curly[0][1]} here. Use the straight one: '  "
                                "(on an iPhone or iPad: hold the ' key, or turn off Smart Punctuation in Settings > General > Keyboard)"))
            before = None
            continue
        if open_text:
            out.append((number, "a text starts with ' but never ends. Add the missing ', or type '' for an apostrophe inside a text"))
            before = None
            continue
        for piece in found:
            if before:
                old, where = before
                value = old[0] == "text" or (old[0] == "word" and re.fullmatch(r"[\d.+-]+|NULL", old[1]))
                next_value = piece[0] == "text" or (piece[0] == "word" and re.fullmatch(r"[\d.+-]+|NULL", piece[1]))
                if (value and next_value) or (old == ("sign", ")") and piece == ("sign", "(")) or (value and piece == ("sign", "(")):
                    out.append((where, "a comma is missing at the end of this line" if where != number else
                                       "a comma is missing between two values, or an apostrophe inside a text was typed only once (type it twice: '')"))
                    before = None
                    break
                if old == ("sign", ";") and piece == ("sign", "("):
                    out.append((where, "this line ends the list with ; but more rows follow. Use a comma here"))
                    before = None
                    break
                if old == ("sign", ",") and (piece == ("sign", ";") or piece == ("word", "INSERT")):
                    out.append((where, "this is the last row of its list, so it must end with ; and not with a comma"))
                    before = None
                    break
                if old == ("sign", ")") and piece == ("word", "INSERT"):
                    out.append((where, "this is the last row of its list, so it must end with ;"))
                    before = None
                    break
            before = (piece, number)
    return out


def line_of(sql, text):
    """The first line that has this text between quotes."""
    for number, line in enumerate(sql.splitlines(), 1):
        if ("text", text) in pieces(line)[0]:
            return number
    return None


def rule(error):
    """Turns a broken database rule into plain words."""
    error = str(error)
    m = re.search(r"UNIQUE constraint failed: (\w+)", error)
    if m:
        return ("two rows have the same slug. Every project needs its own" if m[1] == "project" else
                f"two rows of one project in the {m[1]} list have the same number. Count up: 1, 2, 3...")
    m = re.search(r"NOT NULL constraint failed: (\w+)\.(\w+)", error)
    if m:
        return f"{m[2]} in the {m[1]} list can't be empty (NULL)"
    m = re.search(r"(\d+) values for (\d+) columns|has (\d+) columns but (\d+) values", error)
    if "values for" in error or "columns but" in error or "same number of terms" in error:
        return "one row has too many or too few values. Compare it with the row above it"
    if "CHECK constraint failed" in error:
        return f"a value is not allowed: {error.split('failed:')[-1].strip()}. store/schema.sql lists what each value may be"
    return error
