from openai import OpenAI
from dotenv import load_dotenv
import os
from tools import TOOLS,FUCNTION_NAME_TO_FUNCTION_MAP
import json

load_dotenv()

client=OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)

messages=[]
messages.append(
    {
        "role":"system",
        "content":"you're coding expert, reply in at most 20 words"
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
    while True:
        response=client.chat.completions.create(
                model=os.getenv("MODEL"),
                messages=messages,
                tools=TOOLS       
            )        
        msg=response.choices[0].message
        if not msg.tool_calls:
            break

        messages.append(msg)

        for tool_calll in msg.tool_calls:
            func_name=tool_calll.function.name
            func_args=json.loads(tool_calll.function.arguments or "{}")

            fn=FUCNTION_NAME_TO_FUNCTION_MAP[func_name]
            result=fn(**func_args)

            messages.append(
                {
                    "role":"tool",
                    "tool_call_id":tool_calll.id,
                    "content":str(result)
                }
            )


    messages.append({
        "role":"assistant",
        "content":msg.content
    })


    print("MohanJU: " +msg.content)