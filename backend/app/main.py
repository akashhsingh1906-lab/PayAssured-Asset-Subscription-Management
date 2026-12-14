from __future__ import annotations

import os
from datetime import date
from typing import Generator

from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, ConfigDict, EmailStr, Field
from sqlalchemy import Date, Float, ForeignKey, Integer, String, create_engine, select, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship, sessionmaker, Session

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./payassured.db")
if DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql://", 1)
connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(DATABASE_URL, connect_args=connect_args, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)

class Base(DeclarativeBase):
    pass

class EmployeeRow(Base):
    __tablename__ = "employees"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    department: Mapped[str] = mapped_column(String(100), default="General")
    role: Mapped[str] = mapped_column(String(100), default="Employee")
    assets: Mapped[list["AssetRow"]] = relationship(back_populates="employee")

class AssetRow(Base):
    __tablename__ = "assets"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(180), nullable=False)
    type: Mapped[str] = mapped_column(String(60), default="Laptop")
    serial: Mapped[str] = mapped_column(String(120), unique=True, nullable=False, index=True)
    employee_id: Mapped[int | None] = mapped_column(ForeignKey("employees.id", ondelete="SET NULL"), nullable=True)
    cost: Mapped[float] = mapped_column(Float, default=0)
    purchase_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    warranty_end: Mapped[date | None] = mapped_column(Date, nullable=True)
    employee: Mapped[EmployeeRow | None] = relationship(back_populates="assets")

class SubscriptionRow(Base):
    __tablename__ = "subscriptions"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(180), nullable=False)
    vendor: Mapped[str] = mapped_column(String(120), nullable=False)
    seats: Mapped[int] = mapped_column(Integer, nullable=False)
    used: Mapped[int] = mapped_column(Integer, default=0)
    billing: Mapped[str] = mapped_column(String(20), default="Monthly")
    cost: Mapped[float] = mapped_column(Float, default=0)
    renewal_date: Mapped[date] = mapped_column(Date, nullable=False)

Base.metadata.create_all(engine)

def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

class EmployeeIn(BaseModel):
    name: str = Field(min_length=1, max_length=160)
    email: str = Field(min_length=3, max_length=255)
    department: str = "General"
    role: str = "Employee"

class EmployeeOut(EmployeeIn):
    model_config = ConfigDict(from_attributes=True)
    id: int

class AssetIn(BaseModel):
    name: str = Field(min_length=1, max_length=180)
    type: str = "Laptop"
    serial: str = Field(min_length=1, max_length=120)
    employee_id: int | None = None
    cost: float = Field(default=0, ge=0)
    purchase_date: date | None = None
    warranty_end: date | None = None

class AssetOut(AssetIn):
    model_config = ConfigDict(from_attributes=True)
    id: int

class SubscriptionIn(BaseModel):
    name: str = Field(min_length=1, max_length=180)
    vendor: str = Field(min_length=1, max_length=120)
    seats: int = Field(ge=1)
    used: int = Field(ge=0)
    billing: str = "Monthly"
    cost: float = Field(ge=0)
    renewal_date: date

class SubscriptionOut(SubscriptionIn):
    model_config = ConfigDict(from_attributes=True)
    id: int

app = FastAPI(title="PayAssured Asset & Subscription API", version="2.0.0")
origins = [x.strip() for x in os.getenv("CORS_ORIGINS", "*").split(",") if x.strip()]
app.add_middleware(CORSMiddleware, allow_origins=origins, allow_methods=["*"], allow_headers=["*"])

@app.on_event("startup")
def seed_demo_data() -> None:
    with SessionLocal() as db:
        if db.scalar(select(func.count()).select_from(EmployeeRow)) == 0:
            employee = EmployeeRow(name="Aarav Mehta", email="aarav@payassured.io", department="Engineering", role="Senior Developer")
            db.add(employee)
            db.flush()
            db.add(AssetRow(name="MacBook Pro 14", type="Laptop", serial="MBP-001", employee_id=employee.id, cost=1899))
            db.add(AssetRow(name="ThinkPad X1 Carbon", type="Laptop", serial="LEN-009", cost=1499))
            db.add(SubscriptionRow(name="Figma Professional", vendor="Figma", seats=12, used=9, billing="Annual", cost=1800, renewal_date=date(2027, 1, 15)))
            db.commit()

@app.get("/health")
def health(db: Session = Depends(get_db)):
    db.execute(select(1))
    return {"status": "ok", "service": "PayAssured API", "database": "connected"}

@app.get("/api/employees", response_model=list[EmployeeOut])
def list_employees(db: Session = Depends(get_db)):
    return list(db.scalars(select(EmployeeRow).order_by(EmployeeRow.id)))

@app.post("/api/employees", response_model=EmployeeOut, status_code=201)
def create_employee(payload: EmployeeIn, db: Session = Depends(get_db)):
    if db.scalar(select(EmployeeRow).where(EmployeeRow.email == payload.email)):
        raise HTTPException(409, "An employee with this email already exists")
    row = EmployeeRow(**payload.model_dump())
    db.add(row); db.commit(); db.refresh(row)
    return row

@app.delete("/api/employees/{employee_id}", status_code=204)
def delete_employee(employee_id: int, db: Session = Depends(get_db)):
    row = db.get(EmployeeRow, employee_id)
    if not row: raise HTTPException(404, "Employee not found")
    for asset in row.assets: asset.employee_id = None
    db.delete(row); db.commit()

@app.get("/api/assets", response_model=list[AssetOut])
def list_assets(db: Session = Depends(get_db)):
    return list(db.scalars(select(AssetRow).order_by(AssetRow.id)))

@app.post("/api/assets", response_model=AssetOut, status_code=201)
def create_asset(payload: AssetIn, db: Session = Depends(get_db)):
    if payload.employee_id and not db.get(EmployeeRow, payload.employee_id):
        raise HTTPException(400, "Unknown employee")
    if db.scalar(select(AssetRow).where(AssetRow.serial == payload.serial)):
        raise HTTPException(409, "An asset with this serial number already exists")
    row = AssetRow(**payload.model_dump()); db.add(row); db.commit(); db.refresh(row)
    return row

@app.patch("/api/assets/{asset_id}/assignment", response_model=AssetOut)
def assign_asset(asset_id: int, employee_id: int | None = None, db: Session = Depends(get_db)):
    row = db.get(AssetRow, asset_id)
    if not row: raise HTTPException(404, "Asset not found")
    if employee_id is not None and not db.get(EmployeeRow, employee_id):
        raise HTTPException(400, "Unknown employee")
    row.employee_id = employee_id; db.commit(); db.refresh(row)
    return row

@app.delete("/api/assets/{asset_id}", status_code=204)
def delete_asset(asset_id: int, db: Session = Depends(get_db)):
    row = db.get(AssetRow, asset_id)
    if not row: raise HTTPException(404, "Asset not found")
    db.delete(row); db.commit()

@app.get("/api/subscriptions", response_model=list[SubscriptionOut])
def list_subscriptions(db: Session = Depends(get_db)):
    return list(db.scalars(select(SubscriptionRow).order_by(SubscriptionRow.renewal_date)))

@app.post("/api/subscriptions", response_model=SubscriptionOut, status_code=201)
def create_subscription(payload: SubscriptionIn, db: Session = Depends(get_db)):
    if payload.used > payload.seats: raise HTTPException(400, "Used licenses cannot exceed seats")
    if payload.billing not in ("Monthly", "Annual"): raise HTTPException(400, "Billing must be Monthly or Annual")
    row = SubscriptionRow(**payload.model_dump()); db.add(row); db.commit(); db.refresh(row)
    return row

@app.delete("/api/subscriptions/{subscription_id}", status_code=204)
def delete_subscription(subscription_id: int, db: Session = Depends(get_db)):
    row = db.get(SubscriptionRow, subscription_id)
    if not row: raise HTTPException(404, "Subscription not found")
    db.delete(row); db.commit()

@app.get("/api/dashboard")
def dashboard(db: Session = Depends(get_db)):
    employees = list(db.scalars(select(EmployeeRow)))
    assets = list(db.scalars(select(AssetRow)))
    subscriptions = list(db.scalars(select(SubscriptionRow)))
    monthly = sum(s.cost / (12 if s.billing == "Annual" else 1) for s in subscriptions)
    return {
        "total_assets": len(assets),
        "assigned_assets": sum(a.employee_id is not None for a in assets),
        "employees": len(employees),
        "subscriptions": len(subscriptions),
        "monthly_spend": round(monthly, 2),
        "upcoming_renewals": [SubscriptionOut.model_validate(s).model_dump(mode="json") for s in sorted(subscriptions, key=lambda x: x.renewal_date)[:5]],
    }
