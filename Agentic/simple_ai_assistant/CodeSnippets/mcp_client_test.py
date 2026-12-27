import asyncio
from fastmcp import Client, client
from pathlib import Path

#SERVER_FILE="McpServer/weather_server.py"

#SAMPLE_INPUTS={"get_weather":{"city":"QueenStone"}}

SERVER_FILE="McpServer/KnowledgeBase/knowledgebase_server.py"
SAMPLE_INPUTS={"search_knowledge_base":{"query":"how many interview rounds?"}}

def result_to_text(result):
    parts=[]

    for item in result.content:
        if item.type=="text":
            parts.append(item.text)

    return "\n".join(parts).strip()


async def main():
    async with Client(Path(SERVER_FILE)) as client:
        tools=await client.list_tools()
        print(f"{SERVER_FILE} has {len(tools)} tool(s)\n")

        for tool in tools:
            print("Tool: ",tool.name)
            print("Description: ",tool.description)
            print("Inputs: ",tool.input_schema)

            result=await client.call_tool(tool.name,SAMPLE_INPUTS.get(tool.name,{}))
            print("Result: ",result_to_text(result))
            print()


asyncio.run(main())
