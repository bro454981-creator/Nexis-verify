import discord
import asyncio
from discord.ext import commands, tasks
import aiohttp
import os  # Importation essentielle pour lire les variables secrètes de Render

# -------- INTENTS --------
intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(command_prefix="!", intents=intents)

active_sequences = set()
verify_cache = {}

# -------- EMBED --------
def build_verify_embed():
    embed = discord.Embed(
        title="✅ Verify",
        description=(
            "Click **Verify** to unlock the server.\n\n"
            "• Protect the server from raids and fake accounts.\n"
            "• Unlock all channels.\n"
            "• Quick step."
        ),
        color=0x0f0f0f
    )

    # 🎨 BANNIÈRE GIF (Style guns.lol - Nex1s Giveaway)
    embed.set_image(url="https://www.image2url.com/r2/default/gifs/1782934645455-a425bdac-78c2-40c2-a03f-9536e9a67137.gif")

    return embed


# -------- VIEW --------
class VerifyView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

        # ⚠️ Remplace "https://google.com" par ton vrai lien de vérification si besoin
        verify_button = discord.ui.Button(
            label="Verify",
            style=discord.ButtonStyle.link,
            url="https://google.com"
        )
        self.add_item(verify_button)

        why_button = discord.ui.Button(
            label="Why?",
            style=discord.ButtonStyle.gray,
            custom_id="why_button_main"
        )
        why_button.callback = self.why_callback
        self.add_item(why_button)

    async def why_callback(self, interaction: discord.Interaction):
        await interaction.response.send_message(
            "✅ Why verify?\n\n"
            "• Protect server\n"
            "• Unlock channels and you robux\n"
            "• Quick step",
            ephemeral=True
        )


# -------- DM SYSTEM --------
async def send_full_sequence(member: discord.Member):
    if member.id in active_sequences:
        return

    active_sequences.add(member.id)

    try:
        dm = await member.create_dm()

        async for msg in dm.history(limit=20):
            if msg.author == bot.user:
                try:
                    await msg.delete()
                except:
                    pass

        await dm.send(embed=build_verify_embed(), view=VerifyView())

    except discord.Forbidden:
        print(f"Impossible d'envoyer un MP à {member}")
    except Exception as e:
        print(f"Erreur : {e}")
    finally:
        active_sequences.discard(member.id)


# -------- EVENTS --------
@bot.event
async def on_ready():
    print(f"Logged in as {bot.user}")
    await bot.change_presence(status=discord.Status.online)

    bot.add_view(VerifyView())
    print("Bot prêt et bouton persistant activé !")


@bot.event
async def on_member_join(member):
    if not member.bot:
        asyncio.create_task(send_full_sequence(member))


# -------- COMMAND --------
@bot.command()
async def verify(ctx):
    await send_full_sequence(ctx.author)


# -------- RUN BOT (SÉCURISÉ) --------
# Render ira lire cette variable secrète "DISCORD_TOKEN" que tu vas lui donner sur son site
TOKEN = os.environ.get("DISCORD_TOKEN")

if TOKEN:
    bot.run(TOKEN)
else:
    print("Erreur : La variable DISCORD_TOKEN est introuvable. Configure-la sur Render !")
