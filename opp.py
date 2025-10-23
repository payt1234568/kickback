import discord
from discord.ext import tasks, commands
from datetime import datetime, timedelta

# --- CONFIGURATION ---
TOKEN = "MTQwNjMzNTkzMDY4NzU1MzY1OQ.GfukQ0.U9RpN58Z_QbAYzKtYfxcbvld3Y3POsL1rk0ZL0"
ROLE_NAME = "Verified"           # Role to give
TIME_REQUIREMENT_DAYS = 0      # How long they must be in the server
CHECK_INTERVAL_MINUTES = 1    # How often to check (in minutes)
# -----------------------

intents = discord.Intents.default()
intents.members = True  # Needed to track join dates
bot = commands.Bot(command_prefix="!", intents=intents)

@bot.event
async def on_ready():
    print(f"✅ Logged in as {bot.user}")
    check_members.start()  # Start background task

@tasks.loop(minutes=CHECK_INTERVAL_MINUTES)
async def check_members():
    """Check all members and assign the role if they've been in long enough."""
    for guild in bot.guilds:
        role = discord.utils.get(guild.roles, name=ROLE_NAME)
        if role is None:
            print(f"⚠️ Role '{ROLE_NAME}' not found in {guild.name}.")
            continue

        for member in guild.members:
            if member.bot:
                continue
            if role in member.roles:
                continue  # Already has role

            joined_at = member.joined_at  # UTC datetime
            if joined_at and datetime.utcnow() - joined_at >= timedelta(days=TIME_REQUIREMENT_DAYS):
                try:
                    await member.add_roles(role)
                    print(f"🎉 Gave {role.name} to {member.name}")
                except discord.Forbidden:
                    print(f"🚫 Missing permissions to give {role.name} to {member.name}")

@check_members.before_loop
async def before_check_members():
    await bot.wait_until_ready()

bot.run(TOKEN)
