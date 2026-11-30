"""
Dynamic test data for keyword parameters.

A parameter value may contain generated values written as {{$name}}, for example:

    email = {{$randomEmail}}                 -> jane.smith.k3f9a2@example.com
    email = jane.{{$uniqueId}}@acme.com      -> jane.k3f9a2@acme.com
    name  = {{$randomName}}                  -> Jane Smith

Keycase environment variables use the same braces without the "$"
({{baseUrl}}). The Keycase server resolves those and leaves {{$...}} untouched,
so they are generated here, by a value resolver that runs just before each
keyword. The keyword receives the generated values, and the SDK reports them
with the step, so the run results show what was actually used.

Within one keyword step, the same name gives the same value, and the person
values belong together: {{$randomName}} and {{$randomEmail}} in one step
describe the same person.

Register it once from a run script:

    from utils.dynamic_values import install_generated_values
    install_generated_values()
"""
from __future__ import annotations

import random
import re
import secrets
import string
import time
from datetime import date
from typing import Any, Callable, Dict

from keycase_agent import ValueResolver
from keycase_agent.step_values import StepInfo, looks_sensitive, value_resolvers

PATTERN = re.compile(r"\{\{\s*\$(\w+)\s*\}\}")

FIRST_NAMES = [
    "Emma", "Liam", "Olivia", "Noah", "Sophie", "Lucas", "Mila", "Daan", "Julia", "Sem",
    "Anna", "Finn", "Sara", "Levi", "Eva", "Milan", "Lotte", "Jesse", "Nina", "Thomas",
]
LAST_NAMES = [
    "de Vries", "Jansen", "Bakker", "Visser", "Smit", "Meijer", "de Boer", "Mulder",
    "Bos", "Vos", "Peters", "Hendriks", "Dekker", "Brouwer", "Martin", "Garcia",
]
CITIES = [
    ("Amsterdam", "Netherlands"), ("Rotterdam", "Netherlands"), ("Utrecht", "Netherlands"),
    ("Antwerp", "Belgium"), ("Brussels", "Belgium"), ("Berlin", "Germany"),
    ("Hamburg", "Germany"), ("Paris", "France"), ("Lyon", "France"), ("London", "United Kingdom"),
]
STREETS = ["Main Street", "Station Road", "Market Square", "Church Lane", "Park Avenue", "Harbour Road"]


_ALPHABET = string.digits + string.ascii_lowercase
_issued_ids: set = set()


def _unique_id() -> str:
    """8 lowercase characters: 4 time-based + 4 random.

    Never repeats within one agent process, and is very unlikely to repeat
    across runs (the time part changes every millisecond).
    """
    while True:
        n, stamp = int(time.time() * 1000) % (36 ** 4), ""
        for _ in range(4):
            n, r = divmod(n, 36)
            stamp = _ALPHABET[r] + stamp
        uid = stamp + "".join(secrets.choice(_ALPHABET) for _ in range(4))
        if uid not in _issued_ids:
            _issued_ids.add(uid)
            return uid


def _email_part(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", ".", text.lower()).strip(".")


class _StepValues:
    """Generated values for one keyword step (consistent within the step)."""

    def __init__(self) -> None:
        self._cache: Dict[str, str] = {}
        self.first = random.choice(FIRST_NAMES)
        self.last = random.choice(LAST_NAMES)
        self.city, self.country = random.choice(CITIES)

    def get(self, name: str) -> str:
        if name not in self._cache:
            generator = GENERATORS.get(name)
            if generator is None:
                raise ValueError(
                    f"Unknown generated value {{{{${name}}}}}. "
                    f"Available: {', '.join('{{$' + n + '}}' for n in GENERATORS)}"
                )
            self._cache[name] = generator(self)
        return self._cache[name]


GENERATORS: Dict[str, Callable[[_StepValues], str]] = {
    "randomEmail": lambda v: f"{_email_part(v.first)}.{_email_part(v.last)}.{v.get('uniqueId')}@example.com",
    "randomName": lambda v: f"{v.first} {v.last}",
    "randomFirstName": lambda v: v.first,
    "randomLastName": lambda v: v.last,
    "randomPhone": lambda v: "+316" + "".join(random.choice(string.digits) for _ in range(8)),
    "randomAddress": lambda v: f"{random.randint(1, 250)} {random.choice(STREETS)}",
    "randomCity": lambda v: v.city,
    "randomCountry": lambda v: v.country,
    "uniqueId": lambda v: _unique_id(),
    "timestamp": lambda v: str(int(time.time())),
    "today": lambda v: date.today().isoformat(),
}


def resolve(value: Any, step: _StepValues | None = None) -> Any:
    """Replace every {{$name}} in a string value; other values pass through unchanged."""
    if not isinstance(value, str) or "{{" not in value:
        return value
    step = step or _StepValues()
    return PATTERN.sub(lambda m: step.get(m.group(1)), value)


def resolve_generated_values(inputs: Dict[str, Any], step: StepInfo) -> Dict[str, Any]:
    """Value resolver: replace {{$...}} in a step's inputs with generated values.

    One set of values per step, so the person values belong together. Each
    generated value is also printed, for following a run in the console.
    """
    values = _StepValues()
    resolved: Dict[str, Any] = {}
    for name, value in inputs.items():
        resolved[name] = resolve(value, values)
        if resolved[name] != value:
            shown = "***" if looks_sensitive(name) else repr(resolved[name])
            print(f"[{step.keyword_name}] Generated {name}: {value!r} -> {shown}")
    return resolved


def install_generated_values() -> None:
    """Register the resolver (safe to call more than once, also after hot reload)."""
    name = resolve_generated_values.__name__
    if any(getattr(r, "__name__", "") == name for r in value_resolvers):
        return
    ValueResolver(resolve_generated_values)
