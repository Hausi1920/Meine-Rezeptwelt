import re
from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field, field_validator

UNITS = r"(?:g|kg|mg|ml|l|cl|dl|EL|TL|Prise|Prisen|Stück|Stk\.?|Bund|Dose|Dosen|Pck\.?|Pkg\.?|Zehe|Zehen)"
LINE_RE = re.compile(rf"^\s*([\d.,/½¼¾]+)?\s*({UNITS}\b)?\s*(.*)$", re.IGNORECASE)


def _split_lines(text) -> list[str]:
    text = str(text).replace("\\r\\n", "\n").replace("\\n", "\n")
    return [l.strip() for l in text.splitlines() if l.strip()]


def normalize_instructions(value):
    if value is None:
        return value
    result = []
    for item in value:
        result.extend(_split_lines(item))
    return result


def normalize_ingredients(value):
    if value is None:
        return value
    result = []
    for item in value:
        if not isinstance(item, dict):
            item = {"amount": "", "unit": "", "name": str(item)}
        name = str(item.get("name", ""))
        lines = _split_lines(name)
        if len(lines) <= 1 and "\n" not in name and "\\n" not in name:
            result.append(item)
            continue
        for line in lines:
            amount, unit, rest = LINE_RE.match(line).groups()
            result.append({
                "amount": (amount or "").strip(),
                "unit": (unit or "").strip(),
                "name": rest.strip() or line,
            })
    return result


class RecipeCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    description: str | None = None
    categories: list[str] = Field(default_factory=list)
    ingredients: list[dict] = Field(default_factory=list)
    instructions: list[str] = Field(default_factory=list)
    servings: int = 4
    prep_time: int | None = None
    cook_time: int | None = None
    image_path: str | None = None
    original_image_path: str | None = None

    @field_validator("instructions", mode="before")
    @classmethod
    def _fix_instructions(cls, v):
        return normalize_instructions(v)

    @field_validator("ingredients", mode="before")
    @classmethod
    def _fix_ingredients(cls, v):
        return normalize_ingredients(v)


class RecipeUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    categories: list[str] | None = None
    ingredients: list[dict] | None = None
    instructions: list[str] | None = None
    servings: int | None = None
    prep_time: int | None = None
    cook_time: int | None = None
    image_path: str | None = None
    original_image_path: str | None = None

    @field_validator("instructions", mode="before")
    @classmethod
    def _fix_instructions(cls, v):
        return normalize_instructions(v)

    @field_validator("ingredients", mode="before")
    @classmethod
    def _fix_ingredients(cls, v):
        return normalize_ingredients(v)


class RecipeRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    description: str | None
    categories: list[str]
    ingredients: list[dict]
    instructions: list[str]
    servings: int
    prep_time: int | None
    cook_time: int | None
    image_path: str | None
    original_image_path: str | None
    created_at: datetime
