import asyncio
import anthropic
import os
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

TELEGRAM_BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN")
ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY")
API_BASE_URL = os.environ.get("API_BASE_URL")

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("有什么想聊的吗？")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_msg = update.message.text
    
    client = anthropic.Anthropic(
        api_key=ANTHROPIC_API_KEY,
        base_url=API_BASE_URL
    )
    
    await context.bot.send_chat_action(chat_id=update.effective_chat.id, action="typing")
    
    buffer = ""
    try:
        with client.messages.stream(
            model="claude-3-5-sonnet-20241022",
            messages=[{"role": "user", "content": user_msg}],
            max_tokens=4096
        ) as stream:
            for text in stream.text_stream:
                buffer += text
                
                while any(p in buffer for p in ['。', '！', '？']):
                    end_pos = min([buffer.find(p) for p in ['。', '！', '？'] if buffer.find(p) != -1])
                    sentence = buffer[:end_pos + 1].strip()
                    if sentence:
                        await update.message.reply_text(sentence)
                        await asyncio.sleep(0.5)
                    buffer = buffer[end_pos + 1:].strip()
            
            if buffer.strip():
                await update.message.reply_text(buffer.strip())
    except Exception as e:
        await update.message.reply_text(f"出错了：{str(e)}")

def main():
    app = Application.builder().token(TELEGRAM_BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start_command))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    print("Bot 启动中...")
    app.run_polling()

if __name__ == "__main__":
    main()
