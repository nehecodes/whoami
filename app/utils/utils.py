import regex

name_re = regex.compile(r"^(?=.{1,100}$)\p{L}+(?:[ '-]\p{L}+)*$")


def validate_name(name: str) -> str:
    if not name_re.match(name):
        raise ValueError
    return name
