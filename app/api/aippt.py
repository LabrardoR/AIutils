
from user import get_current_user
from fastapi import APIRouter, HTTPException, Depends, Request
from app.secret import APPId, APISecret
from app.ppt.aippt import AIPPT
import json
api_ppt = APIRouter()



@api_ppt.post("/create_ppt", description="创建PPT")
async def create_ppt(token: str, text: str, style: str, color: str):
    current_user = get_current_user(token)
    aippt = AIPPT(APPId, APISecret, text, templateId=None)
    theme_list=aippt.getTheme(style=style, color=color, industry='')
    theme_list = json.loads(theme_list)
    data = theme_list.get('data', {})
    if "records" in data and len(data["records"]) > 0:
        templateId = data["records"][0].get("templateIndexId", "")
        print("templateIndexId: ", templateId)
    else:
        print("No theme found")
    aippt.templateId=templateId
    pptUrl=aippt.get_result()
    return {"pptUrl": pptUrl}


