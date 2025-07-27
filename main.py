import os
from dotenv import load_dotenv
import chainlit as cl
from openai import AsyncOpenAI
from agents import OpenAIChatCompletionsModel, Agent

# Load environment variables from .env
load_dotenv()

# Configure OpenAI-compatible Gemini Proxy
client = AsyncOpenAI(
    api_key=os.getenv("GEMINI_API_KEY"),
    base_url=os.getenv("BASE_URL")  
)

# Define Gemini model via OpenAI-compatible interface
model_name = OpenAIChatCompletionsModel(
    model="gemini-1.5-flash",
    openai_client=client
)

# Define Agent
career_agent = Agent(
    name="Smart Student Assistant",
    instructions="You are a helpful and encouraging Smart Student Assistant. Help users with study tips, summaries, academic questions, and learning strategies.",
    model=model_name
)

# Study tip function
def get_tip():
    return "🎓 Study Smart Tip:\nUse *spaced repetition*! Break your study sessions into small intervals and repeat over time to boost memory retention."

# Summary function
def summarize(text):
    if len(text.strip()) < 30:
        return "⚠️ Please provide a longer paragraph for a useful summary."
    return f"📄 Here's a quick summary:\n{text.strip()[:60]}..."

# Chat start event
@cl.on_chat_start
async def start():
    await cl.Message("👋 Welcome to the Aqeel Ahmed Baloch AI **Smart Student Assistant**").send()

# Chat message handler
@cl.on_message
async def handle_message(msg: cl.Message):
    user_input = msg.content.lower()

    try:
        if user_input in ["hi", "hello", "hey"]:
            await cl.Message(
                "I'm here to support your learning journey! 🚀\n"
                "✨ Type `tip` for a quick study hack.\n"
                "✍️ Need a summary? Use `summarize: your paragraph...`\n"
                "🔍 Got a question? Ask me anything academic. I'll do my best to explain!"
            ).send()

        elif "summarize:" in user_input:
            passage = user_input.split("summarize:")[1].strip()
            await cl.Message(summarize(passage)).send()

        elif "tip" in user_input:
            await cl.Message(get_tip()).send()

        else:
            # Use Gemini's OpenAI-compatible chat API (Async with await)
            completion = await client.chat.completions.create(
                model=model_name.model,
                messages=[
                    {"role": "system", "content": "You are a helpful Smart Student Assistant."},
                    {"role": "user", "content": user_input}
                ],
                max_tokens=1024
            )
            await cl.Message(completion.choices[0].message.content).send()

    except Exception as e:
        await cl.Message(f"❌ Error:\n{str(e)}").send()
