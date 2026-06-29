import asyncio
from telethon import TelegramClient, events
from TelethonClient.models.settings import RelayerSettings
from TelethonClient.constants import CHAT_TARGETS


service = RelayerSettings()
api_id = service.API_ID
api_hash = service.API_HASH

client = TelegramClient("TelethonClient/session.session", api_id, api_hash)


@client.on(events.NewMessage(chats=CHAT_TARGETS))
async def channel_listener(event):
    print(f"Новый пост в {event.chat.title}: {event.text}")
    

async def main():
    await client.start()
    print("✅ Релейер запущен и слушает события...")
    

    await client.run_until_disconnected()
    

if __name__ == '__main__':
    asyncio.run(main())