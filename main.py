import discord
import requests
import asyncio
import os

TOKEN = os.getenv("TOKEN")
CHANNEL_ID = int(os.getenv("CHANNEL_ID"))

intents = discord.Intents.default()
client = discord.Client(intents=intents)

ITEMS = {
    "Saradomin brew(4)": 6685,
    "Super restore(4)": 3024,
    "Prayer potion(4)": 2434,
    "Ranging potion(4)": 2444,
}

history = {k: [] for k in ITEMS}

def fetch():
    url = "https://prices.runescape.wiki/api/v1/osrs/latest"
    headers = {"User-Agent": "GE-Dump-Bot"}
    return requests.get(url, headers=headers).json()["data"]

async def loop():
    await client.wait_until_ready()
    channel = client.get_channel(CHANNEL_ID)

    while not client.is_closed():
        try:
            data = fetch()

            for name, id_ in ITEMS.items():
                if str(id_) in data:
                    price = data[str(id_)]["high"]

                    history[name].append(price)
                    if len(history[name]) > 6:
                        history[name].pop(0)

                        change = (history[name][-1] - history[name][0]) / history[name][0]

                        if change <= -0.05:
                            await channel.send(
                                f"🚨 DUMP ALERT: {name}\n"
                                f"{change*100:.2f}% drop"
                            )

        except Exception as e:
            print(e)

        await asyncio.sleep(60)

@client.event
async def on_ready():
    print(f"Logged in as {client.user}")
    client.loop.create_task(loop())

client.run(TOKEN)
