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
MAX_STEPS=5 #safety limit for one user question
messages.append(
    {
        "role":"system",
        "content":"You're a coding expert. Reply in at most 20 words. For weather requests about the user's city, call get_city, then call get_weather with that city, and answer using the weather result."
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

        messages.append(msg)

        for tool_calll in msg.tool_calls:
            func_name=tool_calll.function.name
            func_args={}

            try:
                func_args=json.loads(tool_calll.function.arguments or "{}")
                fn=FUCNTION_NAME_TO_FUNCTION_MAP[func_name]
                result=fn(**func_args)
            except Exception as e:
                result=f"Error when running {func_name}:{e}"

            messages.append(
                {
                    "role":"tool",
                    "tool_call_id":tool_calll.id,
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


    print("MohanJU: " +msg.content)