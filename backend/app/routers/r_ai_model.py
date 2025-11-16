from fastapi import APIRouter, Depends, HTTPException
from schemas.sc_ai_model import *
from ai_model.transcribe_voice import *
from redis.asyncio import Redis
from depends import get_redis
import uuid
import json
from ai_model.ai_model_f import *
from config.data_for_ai_models import *
from config.promt_templates import *
from ai_model.latex import *
import ast

router = APIRouter()


@router.get("/")
async def read_users():
    return [{"router": "ai"}]


@router.post("/transcribe_voice")
async def transcribe_voice(sch: TranscribeVoice):
    try:
        res = await transcribe(sch.file_url)
        return {
            "success": True,
            "data": {"audio_text": res},
            "message": "Транскрибация прошла успешно.",
            "errors": [],
        }
    except:
        raise HTTPException(status_code=500)


@router.post("/dialog_rec/start")
async def dialog_rec_start(start: StartMessage, redis: Redis = Depends(get_redis)):
    try:
        messages = [
            {
                "role": "assistant",
                "content": INITIAL_PROMT,
            },
            {
                "role": "user",
                "content": rec_prompt_template(
                    client_data=start.data, report_text=start.report_text
                ),
            },
        ]

        new_message = await get_answer_from_model(messages)
        messages.append(new_message)
        key = str(uuid.uuid4())
        for msg in messages:
            await redis.rpush(key, json.dumps(msg))

        return {"token": key, "message": new_message}

    except:
        raise HTTPException(status_code=500)


@router.post("/dialog_rec/message")
async def dialog_rec_message(mes: Message, redis: Redis = Depends(get_redis)):
    try:
        user_mes = {"role": "user", "content": mes.message}
        messages = await redis.lrange(mes.token, 0, -1)
        decoded_jsons = []
        for mes_vr in messages:
            decoded_json = json.loads(mes_vr)
            decoded_jsons.append(decoded_json)
        decoded_jsons.append(user_mes)
        new_message = await get_answer_from_model(decoded_jsons)

        await redis.rpush(mes.token, json.dumps(user_mes))
        await redis.expire(mes.token, 86400)  
        return {"message": new_message}

    except:
        raise HTTPException(status_code=500)


@router.post("/compile_tex")
async def compile_tex(data: CompileTexFile):
    try:
        tex_template = get_latex_template_string(necessary_report_items)
        messages = [
            {"role": "assistant", "content": LATEX_INITIAL_PROMT},
            {
                "role": "user",
                "content": latex_promt(
                    tex_template=tex_template,
                    client_data=data.client_data,
                    report_text=data.report_text,
                ),
            },
        ]
        new_message = await get_answer_from_model(messages)
        tex_str = new_message["content"]
        url = generate_latex_compile_url(tex_str, data.download, data.filename)

        return url

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500)


@router.post("/final_report_json")
async def compile_tex(data: FinalReport):
    try:
        prompt = REPORT_PROMPT.format(
            all_voice_text=data.all_voice_text,
            ai_recommendations=data.ai_recommendations,
            client_data=data.client_data
        )

        messages = [
            {"role": "assistant", "content": INITIAL_PROMT},
            {"role": "user", "content": prompt}
        ]
        rez_report = await get_answer_from_model(messages)
        # print(rez_report)
        return {"message":rez_report['content'].replace("`", "").replace("json", "").strip()}
    except Exception as e:
        raise HTTPException(status_code=500)
 
