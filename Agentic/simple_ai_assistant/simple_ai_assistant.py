from types import SimpleNamespace

from openai import OpenAI
from dotenv import load_dotenv
import os
from tools import TOOLS, run_tool
from Utilities.utilities import log


load_dotenv()

client=OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)

messages=[]
MAX_STEPS=5 #safety limit for one user question
messages.append(
    {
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
)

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

#Before starting the chat, offer the user t resume last chat



#chat loop starts here
while True:
    user_input=input("\nKishoriJu: ")

    if user_input.lower() in ["exit","bye","tata"]:
        break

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
        continue

   


    