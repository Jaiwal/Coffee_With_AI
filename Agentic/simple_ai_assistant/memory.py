import os
from datetime import datetime
from openai import OpenAI
from dotenv import load_dotenv 
import json 

load_dotenv()

CHAT_FOLDER = os.getenv("CHAT_FOLDER")

#save a chat,path=None means a brand new chat so we create new file name
#returns the path of the saved chat file
def save_chat(path,messages):
    os.makedirs(CHAT_FOLDER,exist_ok=True)
    if path is None:
        filename=datetime.now().strftime("%Y%m%d_%H%M%S")
        path=os.path.join(CHAT_FOLDER,f"{filename}.json")

    data={
        "title":messages[0]["content"][:42] if messages else "Untitled",
        "messages":messages,
        "updated":datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }

    tmp_path=path+".tmp"
    with open(tmp_path,"w",encoding="utf-8") as f:
        json.dump(data,f,ensure_ascii=False,indent=2)
    os.replace(tmp_path,path)

    return path

#load one chats. Returns None if failed to load
def load_chat(path):
    
    with open(path,"r",encoding="utf-8") as f:
        data=json.load(f)
    return data
    
#list saved chats, most recetly used first
def list_chats():
    if not os.path.exists(CHAT_FOLDER):
        return []
    
    chats=[]
    for chat_file_name in os.listdir(CHAT_FOLDER):
        if not chat_file_name.endswith(".json"):
            continue
        path=os.path.join(CHAT_FOLDER,chat_file_name)
        data=load_chat(path)
        if data is None:
            print(f"Failed to load chat from {path}")
            continue
        chats.append({
            "path":path,
            "title":data.get("title","Untitled"),
            "updated":data.get("updated",""),
            "count":len(data["messages"])
        })

    chats.sort(key=lambda x:x["updated"],reverse=True)
    return chats