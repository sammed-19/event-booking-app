from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session
from database import engine, Base, SessionLocal
from models import User, Event, Booking
from auth import hash_password, verify_password, create_token
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

# ✅ CORS (frontend connection)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create tables
Base.metadata.create_all(bind=engine)

# DB dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# =========================
# AUTH APIs
# =========================

@app.post("/auth/register")
def register(email: str, password: str, db: Session = Depends(get_db)):
    
    # ✅ Check duplicate user
    existing_user = db.query(User).filter(User.email == email).first()
    
    if existing_user:
        return {"error": "User already exists ❌"}

    user = User(
        email=email,
        password=hash_password(password),
        role="user"
    )

    db.add(user)
    db.commit()

    return {"msg": "User registered successfully ✅"}


@app.post("/auth/login")
def login(email: str, password: str, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == email).first()

    if not user or not verify_password(password, user.password):
        return {"error": "Invalid credentials ❌"}

    token = create_token({"user_id": user.id})

    return {"token": token}


@app.get("/auth/me")
def get_me():
    return {"msg": "current user"}

# =========================
# EVENTS APIs
# =========================

@app.post("/events")
def create_event(title: str, total_tickets: int, db: Session = Depends(get_db)):
    event = Event(title=title, total_tickets=total_tickets)

    db.add(event)
    db.commit()

    return {"msg": "Event created ✅"}


@app.get("/events")
def get_events(db: Session = Depends(get_db)):
    return db.query(Event).all()


@app.get("/events/{event_id}")
def get_event(event_id: int, db: Session = Depends(get_db)):
    event = db.query(Event).filter(Event.id == event_id).first()

    if not event:
        return {"error": "Event not found ❌"}

    return event


@app.put("/events/{event_id}")
def update_event(event_id: int):
    return {"msg": "Event updated ✅"}


@app.delete("/events/{event_id}")
def delete_event(event_id: int):
    return {"msg": "Event deleted ✅"}

# =========================
# BOOKINGS APIs
# =========================

@app.post("/bookings")
def book(event_id: int, tickets: int, db: Session = Depends(get_db)):
    event = db.query(Event).filter(Event.id == event_id).first()

    if not event:
        return {"error": "Event not found ❌"}

    if tickets > event.total_tickets:
        return {"error": "Not enough tickets ❌"}

    booking = Booking(
        user_id=1,  # simplified user
        event_id=event_id,
        tickets=tickets
    )

    event.total_tickets -= tickets

    db.add(booking)
    db.commit()

    return {"msg": "Booked successfully ✅"}


@app.get("/bookings")
def get_bookings(db: Session = Depends(get_db)):
    return db.query(Booking).all()


@app.get("/my-bookings")
def my_bookings(db: Session = Depends(get_db)):
    return db.query(Booking).all()


@app.post("/bookings/{booking_id}/cancel")
def cancel_booking(booking_id: int):
    return {"msg": "Booking cancelled ✅"}

# =========================
# PAYMENTS (DUMMY)
# =========================

@app.post("/payments/create-session")
def create_payment():
    return {"msg": "Payment session created 💳"}


@app.post("/payments/webhook")
def payment_webhook():
    return {"msg": "Payment received 💰"}

# =========================
# ADMIN ANALYTICS
# =========================

@app.get("/admin/analytics/events")
def event_analytics(db: Session = Depends(get_db)):
    total = db.query(Event).count()
    return {"total_events": total}


@app.get("/admin/analytics/revenue")
def revenue_analytics(db: Session = Depends(get_db)):
    total = db.query(Booking).count() * 1000
    return {"total_revenue": total}

# =========================
# NOTIFICATIONS
# =========================

@app.get("/notifications")
def notifications():
    return [{"msg": "Booking confirmed 🎉"}]