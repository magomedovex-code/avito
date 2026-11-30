from sqlalchemy import create_engine, Column, Integer, String, Float, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import sessionmaker, declarative_base, relationship
from datetime import datetime

#----------------------------------------------------------------------------------#
# podkluchenie k BD (fail app.db poiavitsa riadom)
engine = create_engine("sqlite:///./app.db", connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine, autoflush=False)
Base = declarative_base()   # ot nego nasleduiutsa vse modeli


def get_db():
    """
    Открывает сессию на время запроса и гарантированно закрывает её после.
    Используется как Depends(get_db) в роутах.
    """
    db = SessionLocal()
    try:
        yield db          # сессия живёт, пока выполняется запрос
    finally:
        db.close()        # закрываем всегда, даже при ошибке


class User(Base):
    """Polzovatel: imia, email, hesh parolia, rol (user / admin)"""
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, nullable=False, unique=True)     # unique - 2 odinakovih email nelzia
    password_hash = Column(String, nullable=False)          # parol NE hranim, tolko hesh !
    role = Column(String, nullable=False, default="user")   # "user" ili "admin"
    created_at = Column(DateTime, default=datetime.now)     # bez () - vizovetsa pri sozdanii

    # user.listings -> [Listings, Listings, ...]
    listings = relationship("Listings", back_populates="owner", cascade="all, delete-orphan")


class UserSession(Base):
    """
    Sessia (vmesto JWT). Pri logine sozdaem zapis, id ukhodit v cookie.
    Nazvali UserSession, a ne Session - inache konflikt s sqlalchemy Session !
    """
    __tablename__ = "sessions"
    id = Column(String, primary_key=True, index=True)                # uuid4 stroka
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    expires_at = Column(DateTime, nullable=False)                    # kogda sessia sgorit

    user = relationship("User")   # session.user -> User


class Listings(Base):
    """Obiavlenie (kak na Avito)"""
    __tablename__ = "listings"
    id = Column(Integer, primary_key=True, index=True)   # Integer, shtob id bil 1,2,3...
    title = Column(String, nullable=False)
    description = Column(String, nullable=True)
    price = Column(Float, nullable=False)                # ge=0 proveriaet Pydantic, ne BD
    category = Column(String, nullable=False)
    city = Column(String, nullable=False)
    image_url = Column(String, nullable=True)
    is_sold = Column(Boolean, nullable=False, default=False)
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.now)

    # listing.owner -> User
    owner = relationship("User", back_populates="listings")

    @property
    def owner_name(self):
        """imia vladelca - nuzhno dlia ListingOut (owner_name)"""
        return self.owner.name if self.owner else None
