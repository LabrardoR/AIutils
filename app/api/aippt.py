
from app.utils.user import get_current_user
from fastapi import APIRouter
from app.secret import APPId, APISecret
from app.utils.ppt.aippt import AIPPT
import json
import random
api_ppt = APIRouter()



@api_ppt.post("/create_ppt", description="创建PPT")
async def create_ppt( text: str, style: str,color:str):
    aippt = AIPPT(APPId, APISecret, text, templateId=None)
    theme_list=aippt.getTheme(style=style, color=color, industry='')
    theme_list = json.loads(theme_list)
    data = theme_list.get('data', {})
    if "records" in data and len(data["records"]) > 0:
        length=len(data["records"])
        #随机一个主题
        index=random.randint(0,length-1)
        templateId = data["records"][index].get("templateIndexId", "")
        print("templateIndexId: ", templateId)
    else:
        return {"No theme found"}
    aippt.templateId=templateId
    pptUrl=aippt.get_result()
    return {"pptUrl": pptUrl}


