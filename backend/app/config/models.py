from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    JSON,
    Enum,
    DateTime,
    CheckConstraint,
    BigInteger,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()


class Employee(Base):
    __tablename__ = "employees"
    id = Column(Integer, primary_key=True, index=True)
    tg_id = Column(BigInteger, nullable=False)
    username = Column(String(100), nullable=False)


class Client(Base):
    __tablename__ = "clients"
    id = Column(Integer, primary_key=True, index=True)
    FIO = Column(String(100))


class DepartureInformation(Base):
    __tablename__ = "departure_information"
    id = Column(Integer, primary_key=True, index=True)
    id_client = Column(Integer, nullable=True)
    purpose = Column(
        String(50),
        CheckConstraint(
            "purpose IN ('Урегулирование ПЗ', 'Осмотр места ведения бизнеса', 'Осмотр залога')"
        ),
        nullable=True,
    )
    business_address = Column(Text, nullable=True)
    client_address = Column(Text, nullable=True)
    client_phone_number = Column(String(30), nullable=True)
    information_loan_agreement = Column(Text, nullable=True)
    problematic_criteria = Column(Text, nullable=True)
    availability_agreement_r_m = Column(
        String(5),
        CheckConstraint("availability_agreement_r_m IN ('Да', 'Нет')"),
        nullable=True,
    )
    availability_deposit = Column(
        String(5),
        CheckConstraint("availability_deposit IN ('Да', 'Нет')"),
        nullable=True,
    )
    deposit_things = Column(JSONB, nullable=True)
    deposit_price = Column(Integer, nullable=True)
    date_making = Column(DateTime(timezone=True), nullable=True)
