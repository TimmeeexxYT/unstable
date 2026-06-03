import discord
import feedparser
import asyncio
import os

TOKEN = os.getenv("TOKEN")

CHANNEL_ID = 1511723302765465708

CHANNELS = {
    "ParrotX2":    "UCPLMPHT-d8GZOqL_AHJFdQQ",
    "SpokIsHere":  "UCk2uxbWi5py_iJXaEsh2YR",
    "Wemmbu":      "UCkzzNLnuM-VsATWC53ehwOQ",
    "FlameFrags":  "UCvYPobTo42NM36X7VC4dLhA",
}

last_videos = {}

intents = discord.Intents.default()
client = discord.Client(intents=intents)


def get_latest_video(channel_id: str):
    """Fetch the most recent video ID from a YouTube RSS feed."""
    feed = feedparser.parse(
        f"https://www.youtube.com/feeds/videos.xml?channel_id={channel_id}"
    )
    if not feed.entries:
        return None, None
    entry = feed.entries[0]
    return entry.yt_videoid, entry.title


async def check_videos():
    await client.wait_until_ready()
    channel = client.get_channel(CHANNEL_ID)

    if channel is None:
        print(f"[ERROR] Could not find channel with ID {CHANNEL_ID}. Check your CHANNEL_ID.")
        return

    # Seed last_videos on startup so we don't spam on first run
    print("[INIT] Seeding last known videos...")
    for name, cid in CHANNELS.items():
        video_id, title = get_latest_video(cid)
        if video_id:
            last_videos[name] = video_id
            print(f"  {name}: {title} ({video_id})")

    print("[READY] Now polling every 5 minutes...")

    while not client.is_closed():
        await asyncio.sleep(300)  # wait first, then check

        for name, cid in CHANNELS.items():
            try:
                video_id, title = get_latest_video(cid)

                if video_id and last_videos.get(name) != video_id:
                    last_videos[name] = video_id
                    print(f"[NEW] {name} uploaded: {title}")
                    await channel.send(
                        f"@everyone 🔴 **{name} just uploaded!**\n"
                        f"**{title}**\n"
                        f"https://youtu.be/{video_id}"
                    )

            except Exception as e:
                print(f"[ERROR] Failed to check {name}: {e}")


@client.event
async def on_ready():
    print(f"[BOT] Logged in as {client.user}")
    client.loop.create_task(check_videos())


client.run(TOKEN)