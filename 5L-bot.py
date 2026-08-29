import random
import string
import discord
from discord import app_commands
from discord.ext import commands

# Initialize bot with standard intents
intents = discord.Intents.default()
bot = commands.Bot(command_prefix="!", intents=intents)


@bot.event
async def on_ready():
    print(f"Logged in as {bot.user} (ID: {bot.user.id})")
    
    # Sync slash commands with Discord
    try:
        synced = await bot.tree.sync()
        print(f"Successfully synced {len(synced)} command(s).")
    except Exception as e:
        print(f"Failed to sync slash commands: {e}")


def generate_username(length: int = 4) -> str:
    """Generates a random username prefixed with a dot."""
    characters = string.ascii_lowercase + string.digits
    random_str = "".join(random.choice(characters) for _ in range(length))
    return f".{random_str}"


def check_availability(username: str) -> bool:
    """Simulates availability logic."""
    return random.choice([True, False, False, True, False])


@bot.tree.command(
    name="usrgn", description="Generate a batch of username suggestions"
)
@app_commands.describe(
    count="Number of usernames to generate (1-100, default: 20)",
    length="Length of each username (4-10, default: 4)",
)
@app_commands.checks.cooldown(1, 5.0, key=lambda i: i.user.id)
async def usrgn(
    interaction: discord.Interaction, count: int = 20, length: int = 4
):
    # Enforce count between 1 and 100, and minimum length of 4
    count = max(1, min(count, 100))
    length = max(4, min(length, 10))

    results = []
    available_count = 0

    # Generate the requested batch
    for _ in range(count):
        uname = generate_username(length)
        is_avail = check_availability(uname)

        if is_avail:
            available_count += 1
            results.append(f"🟢 `{uname}` — **Available**")
        else:
            results.append(f"🔴 `{uname}` — **Unavailable**")

    # Split results into chunks of 25 items so each embed fits safely in Discord
    chunk_size = 25
    chunks = [
        results[i : i + chunk_size] for i in range(0, len(results), chunk_size)
    ]

    embeds = []
    for idx, chunk in enumerate(chunks):
        embed = discord.Embed(
            title=f"Username Results (Part {idx + 1}/{len(chunks)})"
            if len(chunks) > 1
            else "Username Results",
            description="\n".join(chunk),
            color=discord.Color.green()
            if available_count > 0
            else discord.Color.red(),
        )
        if idx == len(chunks) - 1:
            embed.set_footer(
                text=f"Total Generated: {count} | Available: {available_count} | Only you can see this message."
            )
        embeds.append(embed)

    # Discord allows sending up to 10 embeds per response message
    await interaction.response.send_message(embeds=embeds, ephemeral=True)


@usrgn.error
async def on_usrgn_error(
    interaction: discord.Interaction, error: app_commands.AppCommandError
):
    if isinstance(error, app_commands.CommandOnCooldown):
        await interaction.response.send_message(
            f"Please wait `{error.retry_after:.1f}s` before generating large batches again.",
            ephemeral=True,
        )
    else:
        await interaction.response.send_message(
            "An error occurred while processing the command.", ephemeral=True
        )


BOT_TOKEN = "MTU0MzI5NzcyNTg4ODQ2Mjg1OA.Ga5eET.OyQrvJ3tCQSboBh_ctINZzZvwCHUlCuq44VmPU"

if __name__ == "__main__":
    bot.run(BOT_TOKEN)