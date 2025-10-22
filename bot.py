import json
import asyncio
from telethon import TelegramClient
from html import unescape
from google import genai
from telethon import events

# ------------------ Load Config ------------------
with open("config.json") as f:
    config = json.load(f)

API_ID = config["API_ID"]
API_HASH = config["API_HASH"]
PHONE = config["PHONE"]
FUN_GROUP_ID = config["FUN_GROUP_ID"]
ANSWER_GROUP_ID = config["ANSWER_GROUP_ID"]
GEMINI_API_KEY = config["GEMINI_API_KEY"]

# ------------------ Init Clients ------------------
client = TelegramClient("userbot", API_ID, API_HASH)
gemini_client = genai.Client(api_key=GEMINI_API_KEY)

# ------------------ Cache for Processed Messages ------------------
processed_msgs = set()

# ------------------ AI Helper using Gemini SDK ------------------
async def get_ai_answer(question, options):
    prompt = f"""
You are a quiz solver bot. Answer in this format:
🅑 Option Text

Question:
{question}

Options:
{chr(10).join(options)}

Return only one line with the correct option.
"""
    try:
        response = gemini_client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
            config=genai.types.GenerateContentConfig(
                temperature=0
            )
        )
        answer_text = response.text.strip()
    except Exception as e:
        answer_text = f"⚠️ Gemini Error: {e}"

    return answer_text

# ------------------ Quiz Processing ------------------
async def process_quiz(msg):
    if msg.id in processed_msgs:
        return

    if not msg.buttons:
        return

    question = unescape(msg.text or "❓ (No question text)")
    options = [unescape(btn.text) for row in msg.buttons for btn in row if btn.text]

    if not options:
        return

    print("📩 QUIZ DETECTED:", question)
    print("Options:", options)

    answer_text = await get_ai_answer(question, options)

    # Generate link to quiz message
    msg_link = f"https://t.me/c/{str(msg.chat_id)[4:]}/{msg.id}"

    # 💎 ULTRA-PREMIUM & ORDERED FORMAT IMPLEMENTATION 💎
    formatted = f"""
👑 **QUIZ SOLVER REPORT | PREMIUM** 👑
▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬

❓ **(Question):**
*{question}*

━━━━━━━━━━━━━━━
📋 *OPTIONS:*
{chr(10).join(options)}

━━━━━━━━━━━━━━━
🏆 **(CORRECT ANSWER):**
#️⃣ **{answer_text}** 🥇

🌐 **DIRECT LINK:**
[➡️ Tap To View Quiz]({msg_link})

▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬
✨ *Powered by:*𝐀𝐇𝐌𝐀𝐃 𝐀𝐋𝚰 𝐒𝐀𝐅𝐃𝐀𝐑
⚠️ _Note: MY OWNER IS:𝐀𝐇𝐌𝐀𝐃 𝐀𝐋𝚰 𝐒𝐀𝐅𝐃𝐀𝐑._
"""

    try:
        await client.send_message(ANSWER_GROUP_ID, formatted)
        processed_msgs.add(msg.id)
        print("✅ Answer sent to Answer Group")
    except Exception as e:
        print("⚠️ Error sending answer:", e)

# ------------------ Polling Task ------------------
async def poll_fun_group():
    while True:
        try:
            msgs = await client.get_messages(FUN_GROUP_ID, limit=10)
            for msg in msgs:
                await process_quiz(msg)
        except Exception as e:
            print("⚠️ Polling error:", e)
        await asyncio.sleep(2)  # check every 2 seconds

# ------------------ Commands ------------------
@client.on(events.NewMessage(pattern=r"^/test"))
async def test_handler(event):
    await event.reply("✅ Bot is connected and working fine with Gemini 2.5 Flash!") # ⬅️ Updated message

@client.on(events.NewMessage(pattern=r"^/last5"))
async def last5_handler(event):
    try:
        msgs = await client.get_messages(FUN_GROUP_ID, limit=5)
        text = "📜 Last 5 messages in FUN Group:\n\n"
        for m in msgs:
            text += f"- {m.text}\n"
        await event.reply(text)
    except Exception as e:
        await event.reply(f"⚠️ Error: {e}")

# ------------------ Main ------------------
async def main():
    await client.start(PHONE)
    print("🚀 Solver Bot Started! Polling FUN group in background...")
    asyncio.create_task(poll_fun_group())
    await client.run_until_disconnected()

if __name__ == "__main__":
    asyncio.run(main())
    
