from sqlalchemy import Boolean, Column, DateTime, Float, Integer, String
from database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    email = Column(String, unique=True, index=True, nullable=True)
    hashed_password = Column(String, nullable=False)
    role = Column(String, default="enseignant")
    is_active = Column(Boolean, default=True)


class Eleve_cm2(Base):
    __tablename__ = "cm2_eleves"

    id = Column(Integer, primary_key=True, index=True)
    matricule = Column(String, unique=True, index=True, nullable=True)
    prenom = Column(String, nullable=False)
    nom = Column(String, nullable=False)
    sexe = Column(String, default="M")
    datnais = Column(DateTime, nullable=True)
    lieunais = Column(String, nullable=True)
    email = Column(String, nullable=True)
    phone = Column(String, nullable=True)
    adresse = Column(String, nullable=True)

    # 1. Langue et Communication (/60)
    lc_comprehension = Column(Float, default=0.0)   # /10
    lc_ressources = Column(Float, default=0.0)      # /30
    lc_production = Column(Float, default=0.0)      # /20

    # 2. Mathématiques (/60)
    maths_ressources = Column(Float, default=0.0)   # /40
    maths_problemes = Column(Float, default=0.0)    # /20

    # 3. ESVS (/48)
    esvs_dm = Column(Float, default=0.0)            # /24
    esvs_edd = Column(Float, default=0.0)           # /24

    # 4. EPSA (/32)
    epsa_dessin = Column(Float, default=0.0)        # /10
    epsa_recitation = Column(Float, default=0.0)    # /10
    epsa_eps = Column(Float, default=0.0)           # /12

    observation = Column(String, default="")

    @property
    def total_lc(self) -> float:
        return round((self.lc_comprehension or 0) + (self.lc_ressources or 0) + (self.lc_production or 0), 2)

    @property
    def total_maths(self) -> float:
        return round((self.maths_ressources or 0) + (self.maths_problemes or 0), 2)

    @property
    def total_esvs(self) -> float:
        return round((self.esvs_dm or 0) + (self.esvs_edd or 0), 2)

    @property
    def total_epsa(self) -> float:
        return round((self.epsa_dessin or 0) + (self.epsa_recitation or 0) + (self.epsa_eps or 0), 2)

    @property
    def total_general(self) -> float:
        return round(self.total_lc + self.total_maths + self.total_esvs + self.total_epsa, 2)

    @property
    def moyenne_sur_10(self) -> float:
        return round(self.total_general / 20.0, 2)
