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
        "content":"You're a coding expert. Reply in at most 20 words."
    }
)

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
        response=client.chat.completions.create(
                model=os.getenv("MODEL"),
                messages=messages,
                tools=TOOLS       
            )        
        msg=response.choices[0].message
        if not msg.tool_calls:
            break

        log(f"Step {step+1}: model requested {len(msg.tool_calls)} tool calls")
        messages.append(msg)

        for tool_call in msg.tool_calls:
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
        print("MohanJu"+fallback)
        continue

    messages.append({
        "role":"assistant",
        "content":msg.content
    })


    print("MohanJU: " +(msg.content or ""))