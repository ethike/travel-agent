import os
from langchain_openai import ChatOpenAI
from dotenv import load_dotenv

load_dotenv()

llm = ChatOpenAI(
        model="openai/gpt-5-nano",
        api_key=os.getenv("OPENAI_API_KEY"),
        base_url=os.getenv("OPENAI_BASE_URL"),
        temperature=0,
    )

# Test simple
if __name__ == "__main__":
    response = llm.invoke("Dis bonjour en français")
    print(response.content)