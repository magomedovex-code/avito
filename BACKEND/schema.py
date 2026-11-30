from pydantic import BaseModel, Field, EmailStr
from typing import Optional
from datetime import datetime
from enum import Enum


class Category(str, Enum):
    """Spisok kategoriy - drugie znachenia Pydantic ne propustit (422)"""
    electronics = "electronics"
    transport = "transport"
    realty = "realty"
    clothes = "clothes"
    home = "home"
    other = "other"


#----------------------------- USERS -----------------------------#

class UserCreate(BaseModel):
    """Dannie dlia registracii (POST /auth/register)"""
    name : str = Field(min_length=1, max_length=100)
    email : EmailStr                                  # EmailStr sam proverit chto eto email
    password : str = Field(min_length=6, max_length=100)

class UserLogin(BaseModel):
    """Dannie dlia vhoda (POST /auth/login)"""
    email : EmailStr
    password : str = Field(min_length=6)

class UserOut(BaseModel):
    """Chto otdaem naruzhu - BEZ parolia !"""
    id : int
    name : str
    email : str
    role : str


#----------------------------- LISTINGS -----------------------------#

class ListingBase(BaseModel):
    """Obshie polia obiavlenia (ih nasleduiut Create i Out)"""
    title : str = Field(min_length=1, max_length=100)
    description : Optional[str] = Field(default=None, max_length=500)
    price : float = Field(ge=0)                       # cena ne mozhet bit < 0
    category : Category
    city : str = Field(min_length=1, max_length=100)
    image_url : Optional[str] = Field(default=None, max_length=1000)

class ListingCreate(ListingBase):
    """Dlia POST /listings/ - vse polia iz ListingBase, nichego novogo"""
    pass

class ListingUpdate(BaseModel):
    """
    Dlia PUT /listings/{id} - vse polia neobiazatelnie (None),
    obnovliaem tolko to, chto prislali
    """
    title : Optional[str] = Field(default=None, min_length=1, max_length=100)
    description : Optional[str] = Field(default=None, max_length=500)
    price : Optional[float] = Field(default=None, ge=0)
    category : Optional[Category] = None
    city : Optional[str] = Field(default=None, min_length=1, max_length=100)
    image_url : Optional[str] = Field(default=None, max_length=1000)

class ListingOut(ListingBase):
    """Otvet - polia iz ListingBase + to, chto stavit server"""
    id : int
    owner_id : int
    owner_name : str          # beretsa iz @property v modeli Listings
    is_sold : bool
    created_at : datetime