from datetime import datetime
from typing import Literal
from pydantic import BaseModel, ConfigDict, EmailStr, Field, computed_field
from types_senegal import SenegalPhoneNumber


class UserCreate(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr | None = None
    password: str = Field(..., min_length=6)
    role: Literal["admin", "enseignant"] = "enseignant"


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    username: str
    email: str | None
    role: str
    is_active: bool


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class EleveCM2Base(BaseModel):
    matricule: str | None = None
    prenom: str = Field(..., min_length=1)
    nom: str = Field(..., min_length=1)
    sexe: Literal["M", "F"] = "M"
    datnais: datetime | None = None
    lieunais: str | None = None
    email: EmailStr | None = None
    phone: SenegalPhoneNumber | None = None
    adresse: str | None = None
    lc_comprehension: float = Field(default=0.0, ge=0.0, le=10.0)
    lc_ressources: float = Field(default=0.0, ge=0.0, le=30.0)
    lc_production: float = Field(default=0.0, ge=0.0, le=20.0)
    maths_ressources: float = Field(default=0.0, ge=0.0, le=40.0)
    maths_problemes: float = Field(default=0.0, ge=0.0, le=20.0)
    esvs_dm: float = Field(default=0.0, ge=0.0, le=24.0)
    esvs_edd: float = Field(default=0.0, ge=0.0, le=24.0)
    epsa_dessin: float = Field(default=0.0, ge=0.0, le=10.0)
    epsa_recitation: float = Field(default=0.0, ge=0.0, le=10.0)
    epsa_eps: float = Field(default=0.0, ge=0.0, le=12.0)
    observation: str = ""


class EleveCM2Create(EleveCM2Base):
    pass


class EleveCM2Update(BaseModel):
    matricule: str | None = None
    prenom: str | None = None
    nom: str | None = None
    sexe: Literal["M", "F"] | None = None
    datnais: datetime | None = None
    lieunais: str | None = None
    email: EmailStr | None = None
    phone: SenegalPhoneNumber | None = None
    adresse: str | None = None
    lc_comprehension: float | None = Field(default=None, ge=0.0, le=10.0)
    lc_ressources: float | None = Field(default=None, ge=0.0, le=30.0)
    lc_production: float | None = Field(default=None, ge=0.0, le=20.0)
    maths_ressources: float | None = Field(default=None, ge=0.0, le=40.0)
    maths_problemes: float | None = Field(default=None, ge=0.0, le=20.0)
    esvs_dm: float | None = Field(default=None, ge=0.0, le=24.0)
    esvs_edd: float | None = Field(default=None, ge=0.0, le=24.0)
    epsa_dessin: float | None = Field(default=None, ge=0.0, le=10.0)
    epsa_recitation: float | None = Field(default=None, ge=0.0, le=10.0)
    epsa_eps: float | None = Field(default=None, ge=0.0, le=12.0)
    observation: str | None = None


class EleveCM2Out(EleveCM2Base):
    model_config = ConfigDict(from_attributes=True)
    id: int
    total_lc: float
    total_maths: float
    total_esvs: float
    total_epsa: float
    total_general: float
    moyenne_sur_10: float

    @computed_field
    @property
    def decision(self) -> str:
        return "Admis" if self.total_general >= 100.0 else "Ajourné"
