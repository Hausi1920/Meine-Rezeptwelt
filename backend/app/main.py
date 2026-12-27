import uuid
from datetime import datetime, timezone
from io import BytesIO
from pathlib import Path
from PIL import Image
from fastapi import UploadFile, File
from fastapi.staticfiles import StaticFiles
from fastapi import FastAPI, Depends, HTTPException, status, Body
from sqlalchemy.orm import Session
from sqlalchemy import text

from app.database import engine, Base, get_db
from app.models import Recipe, RecipeUsage, ShoppingItem
from app.schemas import RecipeCreate, RecipeUpdate, RecipeRead

app = FastAPI(
    title="Rezeptwelt API",
    description="Deine persönliche digitale Rezeptsammlung",
    version="1.0.0"
)

UPLOAD_DIR = Path("/app/uploads")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
app.mount("/uploads", StaticFiles(directory=str(UPLOAD_DIR)), name="uploads")


@app.on_event("startup")
def startup():
    Base.metadata.create_all(bind=engine)



@app.post("/api/upload")
async def upload_image(file: UploadFile = File(...)):
    allowed = {"image/jpeg", "image/png", "image/webp"}
    if file.content_type not in allowed:
        raise HTTPException(status_code=400, detail="Nur JPG, PNG und WebP erlaubt.")

    content = await file.read(10 * 1024 * 1024 + 1)
    if len(content) > 10 * 1024 * 1024:
        raise HTTPException(status_code=413, detail="Bild darf maximal 10 MB groß sein.")

    try:
        image = Image.open(BytesIO(content))
        image.verify()
        image = Image.open(BytesIO(content)).convert("RGB")
        image.thumbnail((1600, 1600))
    except Exception:
        raise HTTPException(status_code=400, detail="Ungültige Bilddatei.")

    filename = f"{uuid.uuid4().hex}.webp"
    image.save(UPLOAD_DIR / filename, "WEBP", quality=82, method=6)
    return {"image_path": f"/uploads/{filename}"}


@app.get("/")
def start():
    return {"name": "Rezeptwelt", "status": "online"}


@app.get("/api/health")
def health():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        return {"status": "healthy", "database": "connected"}
    except Exception:
        raise HTTPException(status_code=503, detail="Datenbank nicht erreichbar")


@app.post("/api/recipes", response_model=RecipeRead,
          status_code=status.HTTP_201_CREATED)
def create_recipe(data: RecipeCreate, db: Session = Depends(get_db)):
    recipe = Recipe(**data.model_dump())
    db.add(recipe)
    db.commit()
    db.refresh(recipe)
    return recipe


@app.get("/api/recipes", response_model=list[RecipeRead])
def get_recipes(db: Session = Depends(get_db)):
    return db.query(Recipe).order_by(Recipe.created_at.desc()).all()


@app.get("/api/recipes/meta")
def get_recipe_meta(db: Session = Depends(get_db)):
    rows = db.query(RecipeUsage).all()
    return {
        str(row.recipe_id): {
            "is_favorite": row.is_favorite,
            "last_viewed_at": row.last_viewed_at,
        }
        for row in rows
    }


@app.patch("/api/recipes/{recipe_id}/favorite")
def set_recipe_favorite(
    recipe_id: int,
    data: dict = Body(...),
    db: Session = Depends(get_db),
):
    recipe = db.get(Recipe, recipe_id)
    if not recipe:
        raise HTTPException(status_code=404, detail="Rezept nicht gefunden")
    if not isinstance(data.get("is_favorite"), bool):
        raise HTTPException(status_code=422, detail="is_favorite muss wahr oder falsch sein")

    usage = db.get(RecipeUsage, recipe_id)
    if usage is None:
        usage = RecipeUsage(recipe_id=recipe_id, is_favorite=data["is_favorite"])
        db.add(usage)
    else:
        usage.is_favorite = data["is_favorite"]

    db.commit()
    db.refresh(usage)
    return {
        "recipe_id": recipe_id,
        "is_favorite": usage.is_favorite,
        "last_viewed_at": usage.last_viewed_at,
    }


@app.post("/api/recipes/{recipe_id}/view")
def mark_recipe_viewed(recipe_id: int, db: Session = Depends(get_db)):
    recipe = db.get(Recipe, recipe_id)
    if not recipe:
        raise HTTPException(status_code=404, detail="Rezept nicht gefunden")

    usage = db.get(RecipeUsage, recipe_id)
    if usage is None:
        usage = RecipeUsage(recipe_id=recipe_id, is_favorite=False)
        db.add(usage)
    usage.last_viewed_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(usage)
    return {
        "recipe_id": recipe_id,
        "is_favorite": usage.is_favorite,
        "last_viewed_at": usage.last_viewed_at,
    }


@app.get("/api/recipes/{recipe_id}", response_model=RecipeRead)
def get_recipe(recipe_id: int, db: Session = Depends(get_db)):
    recipe = db.get(Recipe, recipe_id)
    if not recipe:
        raise HTTPException(status_code=404, detail="Rezept nicht gefunden")
    return recipe


@app.put("/api/recipes/{recipe_id}", response_model=RecipeRead)
def update_recipe(
    recipe_id: int,
    data: RecipeUpdate,
    db: Session = Depends(get_db)
):
    recipe = db.get(Recipe, recipe_id)
    if not recipe:
        raise HTTPException(status_code=404, detail="Rezept nicht gefunden")

    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(recipe, key, value)

    db.commit()
    db.refresh(recipe)
    return recipe


@app.delete("/api/recipes/{recipe_id}")
def delete_recipe(recipe_id: int, db: Session = Depends(get_db)):
    recipe = db.get(Recipe, recipe_id)
    if not recipe:
        raise HTTPException(status_code=404, detail="Rezept nicht gefunden")

    db.delete(recipe)
    db.commit()
    return {"message": "Rezept gelöscht"}


# SHOPPING API

def merge_shopping_item(db, name, amount="", unit=""):
    name = str(name).strip()
    unit = str(unit or "").strip()

    if not name:
        return None

    for item in db.query(ShoppingItem).all():
        if item.name.casefold() != name.casefold():
            continue
        if (item.unit or "").casefold() != unit.casefold():
            continue

        try:
            old = float((item.amount or "").replace(",", "."))
            new = float((amount or "").replace(",", "."))
            total = old + new
            item.amount = str(int(total)) if total.is_integer() else str(total)
            return item
        except (ValueError, TypeError):
            continue

    item = ShoppingItem(
        name=name,
        amount=str(amount or ""),
        unit=unit,
        checked=False
    )
    db.add(item)
    return item


@app.get("/api/shopping")
def get_shopping(db: Session = Depends(get_db)):
    return db.query(ShoppingItem).order_by(ShoppingItem.id.asc()).all()


@app.post("/api/shopping")
def add_shopping(data: dict = Body(...), db: Session = Depends(get_db)):
    item = merge_shopping_item(
        db, data.get("name", ""),
        data.get("amount", ""),
        data.get("unit", "")
    )
    if item is None:
        raise HTTPException(status_code=422, detail="Name fehlt")

    db.commit()
    db.refresh(item)
    return item


@app.post("/api/shopping/from-recipe")
def add_recipe_to_shopping(data: dict = Body(...), db: Session = Depends(get_db)):
    recipe = db.get(Recipe, int(data.get("recipe_id", 0)))
    if not recipe:
        raise HTTPException(status_code=404, detail="Rezept nicht gefunden")

    servings = max(1, min(99, int(data.get("servings", recipe.servings or 4))))
    base = max(1, int(recipe.servings or 4))

    for ingredient in recipe.ingredients or []:
        if isinstance(ingredient, str):
            merge_shopping_item(db, ingredient)
            continue

        if not isinstance(ingredient, dict):
            continue

        amount = ingredient.get("amount", "")
        unit = ingredient.get("unit", "")
        name = ingredient.get("name", "")

        try:
            number = float(str(amount).replace(",", "."))
            scaled = number * servings / base
            amount = str(int(scaled)) if scaled.is_integer() else f"{scaled:.2f}".rstrip("0").rstrip(".")
        except (ValueError, TypeError):
            pass

        merge_shopping_item(db, name, amount, unit)

    db.commit()
    return {"message": "Zutaten hinzugefügt", "servings": servings}


@app.patch("/api/shopping/{item_id}")
def update_shopping(item_id: int, data: dict = Body(...), db: Session = Depends(get_db)):
    item = db.get(ShoppingItem, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Artikel nicht gefunden")

    if "checked" in data:
        item.checked = bool(data["checked"])

    db.commit()
    db.refresh(item)
    return item


@app.delete("/api/shopping/{item_id}")
def delete_shopping(item_id: int, db: Session = Depends(get_db)):
    item = db.get(ShoppingItem, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Artikel nicht gefunden")

    db.delete(item)
    db.commit()
    return {"message": "Artikel gelöscht"}
