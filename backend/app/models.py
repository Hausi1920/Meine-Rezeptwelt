from datetime import datetime, timezone

from sqlalchemy import Column, Integer, String, Text, DateTime, JSON, Boolean, ForeignKey
from app.database import Base


class Recipe(Base):
    __tablename__ = "recipes"

    id = Column(Integer, primary_key=True, index=True)

    title = Column(String(200), nullable=False, index=True)
    description = Column(Text, nullable=True)
    categories = Column(JSON, nullable=False, default=list)

    ingredients = Column(JSON, nullable=False, default=list)
    instructions = Column(JSON, nullable=False, default=list)

    servings = Column(Integer, default=4)
    prep_time = Column(Integer, nullable=True)
    cook_time = Column(Integer, nullable=True)

    image_path = Column(String(500), nullable=True)
    original_image_path = Column(String(500), nullable=True)

    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc)
    )


class ShoppingItem(Base):
    __tablename__ = "shopping_items"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False)
    amount = Column(String(50), nullable=True)
    unit = Column(String(50), nullable=True)
    checked = Column(Boolean, default=False, nullable=False)
    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc)
    )


class RecipeUsage(Base):
    __tablename__ = "recipe_usage"

    recipe_id = Column(
        Integer,
        ForeignKey("recipes.id", ondelete="CASCADE"),
        primary_key=True,
    )
    is_favorite = Column(Boolean, nullable=False, default=False)
    last_viewed_at = Column(DateTime(timezone=True), nullable=True)
