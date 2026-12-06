"""The Backoffice tables. Product details come from the Product API."""
from sqlalchemy import (Boolean, CheckConstraint, Column, ForeignKey,
                        Integer, String, UniqueConstraint)
from sqlalchemy.orm import relationship

from db import Base


class Branch(Base):
    """A physical store of the company."""
    __tablename__ = "branches"

    id = Column(Integer, primary_key=True)
    name = Column(String(100), unique=True, nullable=False)

    users = relationship("User", back_populates="branch")
    stock = relationship("Stock", back_populates="branch")


class User(Base):
    """The admin, or a common user who belongs to exactly one branch."""
    __tablename__ = "users"
    __table_args__ = (
        CheckConstraint("role IN ('admin', 'common')", name="valid_role"),
        CheckConstraint("(role = 'admin' AND branch_id IS NULL) OR "
                        "(role = 'common' AND branch_id IS NOT NULL)",
                        name="branch_matches_role"),
    )

    id = Column(Integer, primary_key=True)
    username = Column(String(50), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(10), nullable=False)
    branch_id = Column(Integer, ForeignKey("branches.id"))
    is_deleted = Column(Boolean, nullable=False, default=False)

    branch = relationship("Branch", back_populates="users")


class Stock(Base):
    """Quantity of one external product in one branch."""
    __tablename__ = "stock"
    __table_args__ = (
        UniqueConstraint("branch_id", "product_id",
                         name="one_row_per_branch_and_product"),
        CheckConstraint("quantity >= 0", name="quantity_not_negative"),
    )

    id = Column(Integer, primary_key=True)
    branch_id = Column(Integer, ForeignKey("branches.id"), nullable=False)
    product_id = Column(Integer, nullable=False)  # "id" in the Product API
    quantity = Column(Integer, nullable=False)

    branch = relationship("Branch", back_populates="stock")
