from datetime import datetime
from typing import List, Optional
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from sqlalchemy import create_engine, Column, Integer, String, Float, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import declarative_base, sessionmaker, Session, relationship

DATABASE_URL = "sqlite:///./saffron_stone.db"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


# ---------------- SQLALCHEMY MODELS ----------------
class MenuItem(Base):
    __tablename__ = "menu_items"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(120), nullable=False)
    category = Column(String(40), nullable=False)  # starters, mains, desserts, drinks
    price = Column(Float, nullable=False)
    description = Column(String(400), nullable=False)
    tags = Column(String(100), default="")  # comma-separated e.g. "Veg,GF"
    is_available = Column(Boolean, default=True)


class Reservation(Base):
    __tablename__ = "reservations"

    id = Column(Integer, primary_key=True, index=True)
    ref_code = Column(String(24), unique=True, nullable=False)
    guest_name = Column(String(100), nullable=False)
    contact = Column(String(120), nullable=False)
    res_date = Column(String(20), nullable=False)
    res_time = Column(String(20), nullable=False)
    guests = Column(String(40), nullable=False)
    notes = Column(String(400), default="")
    status = Column(String(20), default="CONFIRMED")
    created_at = Column(DateTime, default=datetime.utcnow)


class Order(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True, index=True)
    order_code = Column(String(24), unique=True, nullable=False)
    subtotal = Column(Float, nullable=False)
    tax = Column(Float, nullable=False)
    total = Column(Float, nullable=False)
    status = Column(String(20), default="RECEIVED")
    created_at = Column(DateTime, default=datetime.utcnow)
    items = relationship("OrderItem", back_populates="order", cascade="all, delete-orphan")


class OrderItem(Base):
    __tablename__ = "order_items"

    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey("orders.id"), nullable=False)
    menu_item_id = Column(Integer, nullable=False)
    name = Column(String(120), nullable=False)
    unit_price = Column(Float, nullable=False)
    quantity = Column(Integer, nullable=False)
    order = relationship("Order", back_populates="items")


Base.metadata.create_all(bind=engine)


# ---------------- PYDANTIC SCHEMAS ----------------
class MenuItemOut(BaseModel):
    id: int
    name: str
    category: str
    price: float
    description: str
    tags: List[str]
    is_available: bool

    class Config:
        from_attributes = True


class ReservationCreate(BaseModel):
    guest_name: str = Field(..., min_length=2, max_length=100)
    contact: str = Field(..., min_length=4, max_length=120)
    res_date: str = Field(..., min_length=8, max_length=20)
    res_time: str = Field(..., min_length=3, max_length=20)
    guests: str = Field(..., min_length=1, max_length=40)
    notes: Optional[str] = ""


class ReservationOut(BaseModel):
    id: int
    ref_code: str
    guest_name: str
    contact: str
    res_date: str
    res_time: str
    guests: str
    notes: str
    status: str

    class Config:
        from_attributes = True


class OrderItemInput(BaseModel):
    menu_item_id: int
    quantity: int = Field(..., ge=1, le=50)


class OrderCreate(BaseModel):
    items: List[OrderItemInput] = Field(..., min_length=1)


class OrderOut(BaseModel):
    id: int
    order_code: str
    subtotal: float
    tax: float
    total: float
    status: str

    class Config:
        from_attributes = True


# ---------------- APP & DB DEPENDENCY ----------------
app = FastAPI(title="Saffron & Stone Full-Stack API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Restrict to frontend URL in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


SEED_MENU = [
    ("Charred Spanish Octopus", "starters", 680, "Saffron-infused baby potatoes, smoked paprika aioli, pickled fennel, crispy capers.", "GF,Spicy"),
    ("Heirloom Beet & Whipped Labneh", "starters", 520, "Ember-roasted golden beets, pistachio dukkah, wildflower honey, charred sourdough crisps.", "Veg"),
    ("Hokkaido Scallop Crudo", "starters", 740, "Yuzu kosho aguachile, compressed Asian pear, finger lime pearls, cold-pressed herb oil.", "GF,Spicy"),
    ("Saffron-Braised Tenderloin", "mains", 1290, "Slow-braised hearth cut, parsnip silk, roasted baby carrots, black garlic reduction.", "GF"),
    ("Wood-Roasted Coastal Sea Bass", "mains", 1150, "Miso-tamarind glaze, charred bok choy, crispy black rice cake, lemongrass broth.", "GF"),
    ("Hearth-Charred Maitake & Truffle Risotto", "mains", 920, "Aged carnaroli rice, wild forest mushrooms, shaved black truffle, aged parmesan.", "Veg,GF"),
    ("Cardamom & Dark Chocolate Tart", "desserts", 440, "72% single-origin ganache, smoked sea salt caramel, toasted hazelnut praline, saffron cream.", "Veg"),
    ("Spiced Pear & Pistachio Pavlova", "desserts", 410, "Crisp meringue cloud, saffron-poached pears, rosewater chantilly, crushed pistachios.", "Veg,GF"),
    ("Smoked Saffron Old Fashioned", "drinks", 580, "Small-batch reserve, Kashmiri saffron demerara, aromatic bitters, charred orange peel.", "GF"),
    ("Hibiscus & Ginger Botanical Spritz (Zero-Proof)", "drinks", 360, "Cold-steeped crimson hibiscus, fresh ginger press, blood orange, sparkling mineral water.", "Veg,GF"),
]


@app.on_event("startup")
def seed_database():
    db = SessionLocal()
    try:
        if db.query(MenuItem).count() == 0:
            for name, category, price, desc, tags in SEED_MENU:
                db.add(MenuItem(name=name, category=category, price=price, description=desc, tags=tags, is_available=True))
            db.commit()
    finally:
        db.close()


def serialize_menu(row: MenuItem) -> MenuItemOut:
    tag_list = [t.strip() for t in (row.tags or "").split(",") if t.strip()]
    return MenuItemOut(
        id=row.id,
        name=row.name,
        category=row.category,
        price=row.price,
        description=row.description,
        tags=tag_list,
        is_available=row.is_available,
    )


# ---------------- ROUTES ----------------
@app.get("/api/health")
def health_check():
    return {"status": "ok", "service": "saffron-stone-api"}


@app.get("/api/menu", response_model=List[MenuItemOut])
def get_menu(category: Optional[str] = None, db: Session = Depends(get_db)):
    query = db.query(MenuItem).filter(MenuItem.is_available == True)
    if category and category.lower() != "all":
        query = query.filter(MenuItem.category == category.lower())
    rows = query.all()
    return [serialize_menu(r) for r in rows]


@app.post("/api/reservations", response_model=ReservationOut, status_code=201)
def create_reservation(payload: ReservationCreate, db: Session = Depends(get_db)):
    ref_code = f"SS-{int(datetime.utcnow().timestamp()) % 100000}"
    record = Reservation(
        ref_code=ref_code,
        guest_name=payload.guest_name.strip(),
        contact=payload.contact.strip(),
        res_date=payload.res_date.strip(),
        res_time=payload.res_time.strip(),
        guests=payload.guests.strip(),
        notes=(payload.notes or "").strip(),
        status="CONFIRMED",
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


@app.post("/api/orders", response_model=OrderOut, status_code=201)
def create_order(payload: OrderCreate, db: Session = Depends(get_db)):
    subtotal = 0.0
    order_lines = []

    for line in payload.items:
        dish = db.query(MenuItem).filter(MenuItem.id == line.menu_item_id, MenuItem.is_available == True).first()
        if not dish:
            raise HTTPException(status_code=404, detail=f"Menu item {line.menu_item_id} not found")
        line_total = dish.price * line.quantity
        subtotal += line_total
        order_lines.append(
            OrderItem(
                menu_item_id=dish.id,
                name=dish.name,
                unit_price=dish.price,
                quantity=line.quantity,
            )
        )

    tax = round(subtotal * 0.05, 2)
    total = round(subtotal + tax, 2)
    order_code = f"ORD-{int(datetime.utcnow().timestamp()) % 100000}"

    order = Order(
        order_code=order_code,
        subtotal=round(subtotal, 2),
        tax=tax,
        total=total,
        status="RECEIVED",
        items=order_lines,
    )
    db.add(order)
    db.commit()
    db.refresh(order)
    return order


@app.get("/api/admin/overview")
def admin_overview(db: Session = Depends(get_db)):
    reservations = db.query(Reservation).order_by(Reservation.id.desc()).limit(20).all()
    orders = db.query(Order).order_by(Order.id.desc()).limit(20).all()
    return {
        "reservations_count": db.query(Reservation).count(),
        "orders_count": db.query(Order).count(),
        "recent_reservations": [
            {
                "ref_code": r.ref_code,
                "guest_name": r.guest_name,
                "res_date": r.res_date,
                "res_time": r.res_time,
                "guests": r.guests,
                "status": r.status,
            }
            for r in reservations
        ],
        "recent_orders": [
            {
                "order_code": o.order_code,
                "total": o.total,
                "status": o.status,
            }
            for o in orders
        ],
    }
