# src/scraper.py
import os
import asyncio
import argparse
from telethon import TelegramClient
from datetime import datetime
from src.db import init_db, insert_message

# Directly set your Telegram API credentials
API_ID = 21540832
API_HASH = "20ac07d9a610fcf43e77507f0d59e577"
SESSION = "teletrack_session"   # will create a .session file on first login

async def fetch_history(target: str, limit: int = 500):
    client = TelegramClient(SESSION, API_ID, API_HASH)
    await client.start()
    print(f"Fetching last {limit} messages from {target} ...")
    async for msg in client.iter_messages(target, limit=limit):
        try:
            text = msg.message or ""
            chat_id = getattr(msg.chat, "id", None) or msg.chat_id
            chat_username = getattr(msg.chat, "username", None)
            sender_id = msg.sender_id
            date = msg.date.isoformat() if msg.date else None
            raw = msg.to_dict()
            # insert into sqlite
            insert_message(
                message_id=msg.id,
                chat_id=chat_id,
                chat_username=chat_username,
                sender_id=sender_id,
                text=text,
                date=date,
                raw=raw
            )
        except Exception as e:
            print("Error saving message:", e)
    await client.disconnect()
    print("Done fetching.")

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("target", help="channel username or id (e.g. 'GreatLearningAcademy')")
    parser.add_argument("--limit", type=int, default=500)
    args = parser.parse_args()

    init_db()
    asyncio.run(fetch_history(args.target, args.limit))

if __name__ == "__main__":
    main()
