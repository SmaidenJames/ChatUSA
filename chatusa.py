import discord
from discord.ext import commands
import json
from datetime import datetime
from discord.utils import get
import os
from dotenv import load_dotenv
import logging

# ---------------- ENV ----------------
load_dotenv()
token = os.getenv("DISCORD_TOKEN")

# Logging
handler = logging.FileHandler(filename="discord.log", encoding="utf-8", mode="w")

# ---------------- CONFIG ----------------
TARGET_CHANNEL_ID = 1343653737176236124
PROFILE_FILE = "profiles.json"

# ---------------- BOT SETUP ----------------
intents = discord.Intents.all()  # Full intents
bot = commands.Bot(command_prefix="!", intents=intents)

# ---------------- HELPERS ----------------
def load_profiles():
    try:
        with open(PROFILE_FILE, "r") as f:
            return json.load(f)
    except FileNotFoundError:
        return {}

def save_profiles(data):
    with open(PROFILE_FILE, "w") as f:
        json.dump(data, f, indent=4)

# ---------------- COMMANDS ----------------
@bot.command()
async def setprofile(ctx, *, profile_text: str):
    """
    Usage:
    !setprofile Joe Biden @thepresident
    """
    if "@" not in profile_text:
        await ctx.send(
            "❌ Include a username with @ (example: Joe Biden @thepresident)",
            delete_after=5
        )
        return

    split_index = profile_text.rfind("@")
    name = profile_text[:split_index].strip()
    username = profile_text[split_index + 1 :].strip()

    profiles = load_profiles()
    profiles[str(ctx.author.id)] = {
        "name": name,
        "username": username
    }
    save_profiles(profiles)

    await ctx.send(
        f"✅ Profile set as **{name} (@{username})**",
        delete_after=5
    )
    await ctx.message.delete()

# ---------------- MESSAGE → EMBED ----------------
@bot.event
async def on_message(message):
    await bot.process_commands(message)

    if message.author.bot:
        return

    if message.channel.id != TARGET_CHANNEL_ID:
        return

    profiles = load_profiles()
    user_profile = profiles.get(str(message.author.id), {})

    name = user_profile.get("name", message.author.display_name)
    username = user_profile.get("username", message.author.name)

    embed = discord.Embed(
        description=f"**Post:**\n{message.content or '\u200b'}",
        color=discord.Color.blue()
    )

    # SERVER profile picture (guild avatar if set, fallback handled by Discord)
    embed.set_author(
        name=f"{name} (@{username})",
        icon_url=message.author.display_avatar.url
    )

    # Attach first image if present
    if message.attachments:
        embed.set_image(url=message.attachments[0].url)

    embed.set_footer(
        text=f"ChatUSA • {datetime.utcnow().strftime('%B %d, %Y • %H:%M UTC')}"
    )

    await message.delete()
    sent_message = await message.channel.send(embed=embed)

    # Reactions
    await sent_message.add_reaction("💙")
    await sent_message.add_reaction("🔁")

# ---------------- BOT READY ----------------
@bot.event
async def on_ready():
    print(f"Logged in as {bot.user}")

# ---------------- RUN BOT ----------------
bot.run(token, log_handler=handler, log_level=logging.DEBUG)
