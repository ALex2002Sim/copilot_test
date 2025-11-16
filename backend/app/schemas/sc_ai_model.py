from pydantic import BaseModel
from typing import Dict

class TranscribeVoice(BaseModel):
    file_url: str

class Message(BaseModel):
    message: str
    token: str

class StartMessage(BaseModel):
    data: Dict
    report_text: str

class CompileTexFile(BaseModel):
    report_text: str
    client_data: Dict
    download: bool = False
    filename: str = None

class FinalReport(BaseModel):
    all_voice_text: str
    ai_recommendations: str
    client_data: Dict
