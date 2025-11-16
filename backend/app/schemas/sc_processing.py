from typing import List, Optional
from pydantic import BaseModel


class DepositThing(BaseModel):
    type: str
    thing: str    
    cost: int            
    address: str    


class DepartureInfo(BaseModel):
    id_client: str
    purpose: str
    business_address: str
    client_address: str
    client_phone_number: str
    information_loan_agreement: str
    problematic_criteria: str
    availability_agreement_r_m: str
    availability_deposit: str
    deposit_things: List[DepositThing]

class ExcelFileUrl(BaseModel):
    file_url: str