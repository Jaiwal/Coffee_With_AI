import atexit
from types import SimpleNamespace

from openai import OpenAI
from dotenv import load_dotenv
import os
from memory import list_chats, load_chat, save_chat
from tools import TOOLS as LOCAL_TOOLS, run_tool as run_local_tool
from Utilities.utilities import log
import mcp_client

load_dotenv()

client=OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)

mcp_client.start() #connect to mcp server
atexit.register(mcp_client.stop) #make sure it stops when program ends


TOOLS=LOCAL_TOOLS+mcp_client.TOOLS


messages=[]
MAX_STEPS=5 #safety limit for one user question
SYSTEM_MESSAGE={
        "role":"system",
        "content": (
        "You are a helpful, humble assistant for Zorvex Technologies employees. "
        "Answer general questions (programming, science, advice) from your own knowledge. "
        "Use get_current_time, get_weather and get_city only for the current time, the weather, or the user's city. "
        "For ANY question about Zorvex policies, benefits, leave, medical cover, HR, hiring, tech processes, incident reports or travel expenses, "
        "you MUST first call search_knowledge_base. "
        "Answer company questions ONLY from the text that search_knowledge_base returns. Do not use outside knowledge for company facts. "
        "After the answer, cite the source like (leave_policy.txt #3). "
        "If the returned text does not contain the answer, say exactly: I could not find this in the knowledge base. "
        "Keep answers under 100 words."
)
    }

messages.append(SYSTEM_MESSAGE)
chat_file_path=None

def stream_chat(history):
    "returns the full response and any tool calls made by the model"
    stream=client.chat.completions.create(
        model=os.getenv("MODEL"),
        messages=history,
        tools=TOOLS,
        stream=True
    )   

    full_response=""
    calls={} #indexed by tool_call.index
    label_printed=False
    try:
        for chunk in stream:
            if not chunk.choices:
                continue
            delta=chunk.choices[0].delta

            #content steaming
            if delta.content:
                if not label_printed:
                    print("MohanJU: ",end="",flush=True)
                    label_printed=True
                full_response+=delta.content
                print(delta.content, end="", flush=True)

            #tool call streaming
            for tc in (delta.tool_calls or []):
                obj=calls.setdefault(tc.index, SimpleNamespace(id=None,function=SimpleNamespace(name="", arguments="")))

                if tc.id:
                    obj.id=tc.id
                if tc.function and tc.function.name:
                    obj.function.name+=tc.function.name
                if tc.function and tc.function.arguments:
                    obj.function.arguments+=tc.function.arguments
    except KeyboardInterrupt as e:
        log(f"Stopped by You kishoriJu: {e}")
        call_list={}


    if label_printed:
        print() #newline after the response is done

    call_list=[]
    for key in sorted(calls.keys()):
        call_list.append(calls[key])

    return full_response,call_list


def build_tool_calls_payload(tool_calls):
    "converts our collected tool calls into dict format that the API expects inside assistant messages"
    payload=[]
    for tool_call in tool_calls:
        payload.append({
            "id":tool_call.id,
            "function":{
                "name":tool_call.function.name,
                "arguments":tool_call.function.arguments
            }
        })
    return payload

#router b/w local or mcp server tool call
def run_tool(tool_call):
    if tool_call.function.name in mcp_client.NAMES:
        return mcp_client.run_tool(tool_call)
    return run_local_tool(tool_call)

def show_chats(chats):
    chat_number=1
    for chat in chats:
        title=chat["title"]
        count=chat["count"]
        updated=chat["updated"]

        print(f"{chat_number}.{title}- {count} messages (last updated on :{updated})")
        chat_number+=1

#Before starting the chat, offer the user t resume last chat
existing_chats=list_chats()

if existing_chats:
    last_chat=existing_chats[0]
    answer = input(f"Continue your last chat \"{last_chat['title']}\"? (y/n): ")

    if answer=="y":
        data=load_chat(last_chat["path"])
        messages=[SYSTEM_MESSAGE]+data["messages"]
        chat_file_path=last_chat["path"]
        print(f"Resumed: {last_chat['title']} ({len(data['messages'])} messages)")

    
#chat loop starts here
while True:
    user_input=input("\nKishoriJu: ")

    if user_input.lower() in ["exit","bye","tata"]:
        break

    #user can now give commands and not just plain text input
    
    command=user_input.strip().lower()
    if command=="/new":
        messages=[SYSTEM_MESSAGE]
        chat_file_path=None
        print("Starting new chat, old one is still saved")
        continue
    if command=="/chats":
        chats=list_chats()
        if chats:
            show_chats(chats)
        else:
            print("No saved chats found")       
        continue
    if command=="/resume":
        chats=list_chats()
        if not chats:
            print("No chats to resume")
            continue
        show_chats(chats)
        choice=input("Chat number to resume (Press enter to cancel)")

        choice.strip()
        if not choice:
            continue

        if not choice.isdigit() or not (1<=int(choice)<=len(chats)):
            print("Invalid choice")
            continue

        picked_chat=chats[int(choice)-1]
        data=load_chat(picked_chat["path"])
        
        if data is None:
            print("Chat you've chosen isnt loaded")
            continue

        messages=[SYSTEM_MESSAGE]+data["messages"]

        chat_file_path=picked_chat["path"]
        print(f"Resume: {picked_chat['title']} ({len(data['messages'])} messages)")
        continue



    messages.append(
        {
            "role":"user",
            "content":user_input
        }       
    )
    #chain tool calling
    for step in range(MAX_STEPS):
        full_response,tool_calls=stream_chat(messages)
             
        
        if not tool_calls:
            break

        log(f"Step {step+1}: model requested {len(tool_calls)} tool calls")
        messages.append({
            "role":"assistant",
            "content":full_response,
            "tool_calls":build_tool_calls_payload(tool_calls)
        })

        for tool_call in tool_calls:
            result=run_tool(tool_call)
            messages.append(
                {
                    "role":"tool",
                    "tool_call_id":tool_call.id,
                    "content":str(result)
                }
            )
    else:
        #we ran out of steps, model never gave the ans
        fallback="Sorry, I could not finsih this within the allowed limit"
        messages.append({
            "role":"assistant",
            "content":fallback})
        print("MohanJu: " + fallback)
        chat_file_path=save_chat(chat_file_path,messages[1:])
        continue

    messages.append({
        "role":"MohanJu",
        "content":full_response
    })
    chat_file_path=save_chat(chat_file_path,messages[1:])


    