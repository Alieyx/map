from config import *
from logic import *
import discord
from discord.ext import commands
from config import TOKEN

manager = DB_Map("database.db")
manager.create_user_table()

bot = commands.Bot(command_prefix=".", intents=discord.Intents.all())


@bot.event
async def on_ready():
    print("Bot başlatıldı!")


@bot.command()
async def start(ctx: commands.Context):
    await ctx.send(f"Merhaba, {ctx.author.name}. Mevcut komutların listesini keşfetmek için .help_me yazın.")


@bot.command()
async def help_me(ctx: commands.Context):
    await ctx.send(
        "`.start` - Bot ile çalışmaya başlayın ve hoş geldin mesajı alın.\n"
        "`.help_me` - Mevcut komutların listesini alın.\n"
        "`.show_city <şehir_adı> [renk]` - Belirtilen şehri haritada gösterin (örnek: `.show_city London blue`).\n"
        "`.remember_city <şehir_adı>` - Belirtilen şehri kaydedin.\n"
        "`.show_my_cities [renk]` - Kaydettiğiniz tüm şehirleri haritada gösterin."
    )


@bot.command()
async def show_city(ctx: commands.Context, city_name: str = "", color: str = "red"):
    if not city_name:
        await ctx.send("Hatalı format. Lütfen şehir adını İngilizce olarak girin (örnek: `.show_city London blue`).")
        return

    coords = manager.get_coordinates(city_name)
    if not coords:
        await ctx.send(f"`{city_name}` veritabanında bulunamadı.")
        return

    file_path = f"{ctx.author.id}.png"
    manager.create_graph(file_path, [city_name], marker_color=color)
    await ctx.send(file=discord.File(file_path))


@bot.command()
async def show_my_cities(ctx: commands.Context, color: str = "red"):
    cities = manager.select_cities(ctx.author.id)
    if cities:
        file_path = f"{ctx.author.id}_cities.png"
        manager.create_graph(file_path, cities, marker_color=color)
        await ctx.send(file=discord.File(file_path))
    else:
        await ctx.send("Henüz hiç şehir kaydetmediniz.")


@bot.command()
async def remember_city(ctx: commands.Context, *, city_name=""):
    if not city_name:
        await ctx.send("Hatalı format. Lütfen şehir adını İngilizce olarak ve komuttan sonra bir boşluk bırakarak girin.")
        return

    if manager.add_city(ctx.author.id, city_name):
        await ctx.send(f"`{city_name}` şehri başarıyla kaydedildi!")
    else:
        await ctx.send("Hatalı format veya şehir bulunamadı. Lütfen şehir adını İngilizce olarak girin.")


if __name__ == "__main__":
    bot.run(TOKEN)
