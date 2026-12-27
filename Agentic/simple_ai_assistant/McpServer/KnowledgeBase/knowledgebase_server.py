from fastmcp import FastMCP
import logging
from rag import search

logger=logging.getLogger(__name__)
mcp=FastMCP("KB server")

@mcp.tool()
def search_knowledge_base(query):
    """searches the zorvex technology company knowledge base for relevant information like: leave, medical, HR, maternity, paternity, benefits, policies and returns the most relevant passage with their source"""
    result=search(query, top_k=2)
    logger.info(f"knowledge base search for {query}")

    for r in result:
        logger.info(f"{r['source']} -#{r['chunk_id']}-{r['score']:.2f}")

    blocks=[]
    for r in result:
        sourcefilename=r["source"]
        chunk_id=r["chunk_id"]
        chunktext=r["text"]

        header=f"[{sourcefilename} -#{chunk_id}]"
        block=f"{header}\n{chunktext}"
        blocks.append(block)

    return "\n\n".join(blocks)


mcp.run(show_banner=False)