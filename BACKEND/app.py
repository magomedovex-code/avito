from AVITO.BACKEND.database import get_db, Base, engine, User, UserSession, Listings
from AVITO.BACKEND.schema import UserCreate, UserLogin, UserOut, ListingCreate, ListingUpdate, ListingOut, Category
from sqlalchemy.orm import Session
from typing import List, Optional
from fastapi import FastAPI, Depends, HTTPException, Response, Cookie
from fastapi.middleware.cors import CORSMiddleware
from passlib.context import CryptContext
from datetime import datetime, timedelta
import uuid

# sozdaet tablici v BD po modeliam (esli ih eshe net). Pri starte prilozhenia
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Avito Clone")

# CORS - po trebovaniam (esli front na tom zhe porte, on ne nuzhen, no puskai budet)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# shtuka kotoraia heshiruet paroli cherez bcrypt
pwd = CryptContext(schemes=["bcrypt"], deprecated="auto")

SESSION_HOURS = 24   # skolko zhivet sessia


#============================= HELPERS =============================#

def get_current_user(
    session_id: Optional[str] = Cookie(default=None, alias="session_id"),  # chitaem cookie
    db: Session = Depends(get_db),
) -> User:
    """
    Zavisimost: Depends(get_current_user)
    1) berem session_id iz cookie
    2) ishem sessiu v BD
    3) proveriaem srok -> vozvrashaem User, inache 401
    """
    if not session_id:
        raise HTTPException(401, "Not authenticated")

    sess = db.get(UserSession, session_id)
    if not sess:
        raise HTTPException(401, "Session not found")

    if sess.expires_at < datetime.now():   # sessia sgorela
        db.delete(sess)                     # udaliaem iz BD
        db.commit()
        raise HTTPException(401, "Session expired")

    return sess.user


def get_listing_or_404(listing_id: int, db: Session) -> Listings:
    """ishem obiavlenie, net -> 404"""
    listing = db.get(Listings, listing_id)
    if not listing:
        raise HTTPException(404, "Listing not found")
    return listing


def check_owner(listing: Listings, user: User):
    """menat mozhet tolko vladelec ili admin, inache 403"""
    if listing.owner_id != user.id and user.role != "admin":
        raise HTTPException(403, "Not your listing")


#============================= AUTH (Rasul) =============================#

@app.post("/auth/register", response_model=UserOut, status_code=201)
def register(data: UserCreate, db: Session = Depends(get_db)):
    # proveriaem chto email ne zaniat
    if db.query(User).filter(User.email == data.email).first():
        raise HTTPException(400, "Email already registered")

    user = User(
        name=data.name,
        email=data.email,
        password_hash=pwd.hash(data.password),   # heshiruem parol
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@app.post("/auth/login", response_model=UserOut)
def login(data: UserLogin, response: Response, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == data.email).first()

    # odna oshibka i dlia "net takogo email" i dlia "ne tot parol" - tak bezopasnee
    if not user or not pwd.verify(data.password, user.password_hash):
        raise HTTPException(401, "Wrong email or password")

    # sozdaem sessiu
    sess = UserSession(
        id=str(uuid.uuid4()),                                        # sluchainiy id
        user_id=user.id,
        expires_at=datetime.now() + timedelta(hours=SESSION_HOURS),
    )
    db.add(sess)
    db.commit()

    # stavim cookie v brauzer
    response.set_cookie(
        key="session_id",
        value=sess.id,
        httponly=True,                       # JS ne mozhet prochitat cookie
        samesite="lax",
        max_age=SESSION_HOURS * 60 * 60,     # v sekundah
    )
    return user


@app.post("/auth/logout")
def logout(
    response: Response,
    session_id: Optional[str] = Cookie(default=None, alias="session_id"),
    db: Session = Depends(get_db),
):
    # udaliaem sessiu iz BD (esli ona est)
    if session_id:
        sess = db.get(UserSession, session_id)
        if sess:
            db.delete(sess)
            db.commit()
    response.delete_cookie("session_id")   # i stiraem cookie
    return {"detail": "Logged out"}


@app.get("/auth/me", response_model=UserOut)
def me(user: User = Depends(get_current_user)):
    # vsiu rabotu delaet get_current_user
    return user


#============================= LISTINGS (Hydyr) =============================#

@app.get("/listings/", response_model=List[ListingOut])
def list_listings(
    category: Optional[Category] = None,   # ?category=electronics
    city: Optional[str] = None,            # ?city=Moscow
    q: Optional[str] = None,               # ?q=iphone  (poisk po nazvaniu)
    db: Session = Depends(get_db),
):
    """Vse obiavlenia (publichno, bez logina) + filtri"""
    query = db.query(Listings)
    if category:
        query = query.filter(Listings.category == category.value)
    if city:
        query = query.filter(Listings.city.ilike(city))          # bez ucheta registra
    if q:
        query = query.filter(Listings.title.ilike(f"%{q}%"))     # %q% = "soderzhit q"
    return query.order_by(Listings.created_at.desc()).all()      # snachala novie


# VAZHNO: /my stoit VISHE chem /{listing_id}, inache FastAPI podumaet chto "my" eto id
@app.get("/listings/my", response_model=List[ListingOut])
def my_listings(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Tolko moi obiavlenia (nuzhen login)"""
    return db.query(Listings).filter(Listings.owner_id == user.id).all()


@app.get("/listings/{listing_id}", response_model=ListingOut)
def get_listing(listing_id: int, db: Session = Depends(get_db)):
    """Odno obiavlenie po id (publichno)"""
    return get_listing_or_404(listing_id, db)


@app.post("/listings/", response_model=ListingOut, status_code=201)
def create_listing(
    data: ListingCreate,
    user: User = Depends(get_current_user),   # bez logina -> 401
    db: Session = Depends(get_db),
):
    listing = Listings(
        **data.model_dump(mode="json"),   # vse polia iz zaprosa (mode="json" -> Enum stanet strokoi)
        owner_id=user.id,                 # vladelec = tot kto zalogenen
    )
    db.add(listing)
    db.commit()
    db.refresh(listing)
    return listing


@app.put("/listings/{listing_id}", response_model=ListingOut)
def update_listing(
    listing_id: int,
    data: ListingUpdate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    listing = get_listing_or_404(listing_id, db)   # 404
    check_owner(listing, user)                     # 403

    # exclude_unset=True -> berem TOLKO te polia, chto prislali
    for key, value in data.model_dump(exclude_unset=True, mode="json").items():
        setattr(listing, key, value)               # listing.title = "..." i t.d.

    db.commit()
    db.refresh(listing)
    return listing


@app.patch("/listings/{listing_id}/sold", response_model=ListingOut)
def toggle_sold(
    listing_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Pereklichatel: bilo False -> stalo True, i naoborot"""
    listing = get_listing_or_404(listing_id, db)
    check_owner(listing, user)
    listing.is_sold = not listing.is_sold
    db.commit()
    db.refresh(listing)
    return listing


@app.delete("/listings/{listing_id}", status_code=204)
def delete_listing(
    listing_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    listing = get_listing_or_404(listing_id, db)
    check_owner(listing, user)
    db.delete(listing)
    db.commit()
    return Response(status_code=204)   # 204 = uspeh, no bez tela

# zapusk:  uvicorn app:app --reload
# docs:    http://127.0.0.1:8000/docs
