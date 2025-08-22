import asyncio
import discord
from discord.ext import commands
from PIL import Image, ImageDraw, ImageFont
import io
import aiohttp
from duckduckgo_search import DDGS

bot = commands.Bot(command_prefix="!", intents=discord.Intents.all())
rastgele = [12345678901234567, 98765432109876543]
@bot.event
async def on_ready():
    print(f"Bot aktif: {bot.user}")

@bot.command()
async def sticker(ctx, *, mesaj):
    try:
        parts = mesaj.split()
        if len(parts) < 2:
            return await ctx.send("Lütfen hem konu hem yazı belirtin. Örn: `!sticker kedi çok tatlı`")

        arama = parts[0]
        yazi = " ".join(parts[1:])

        def check(msg):
            return msg.author == ctx.author and msg.channel == ctx.channel

        await ctx.send("Lütfen yazının rengini belirtin. (örn: kırmızı, mavi, beyaz)")
        try:
            renk_cevap = await bot.wait_for("message", check=check, timeout=30)
            renk_girilen = renk_cevap.content.lower()
        except asyncio.TimeoutError:
            return await ctx.send("Zaman aşımına uğradı (renk).")

        renkler = {
            "kırmızı": "red",
            "mavi": "blue",
            "yeşil": "green",
            "siyah": "black",
            "beyaz": "white",
            "sarı": "yellow",
            "turuncu": "orange",
            "mor": "purple",
            "gri": "gray"
        }
        renk = renkler.get(renk_girilen, "white")  

        await ctx.send("Lütfen yazı puntosunu (boyutunu) belirtin. (örn: 30)")
        try:
            size_cevap = await bot.wait_for("message", check=check, timeout=30)
            size = int(size_cevap.content)
        except asyncio.TimeoutError:
            return await ctx.send("Zaman aşımına uğradı (punto).")
        except ValueError:
            return await ctx.send("Punto değeri bir sayı olmalıdır.")

      
        with DDGS() as ddgs:
            results = list(ddgs.images(keywords=arama, max_results=1))
        if not results:
            return await ctx.send("Görsel bulunamadı.")

        img_url = results[0]['image']

        async with aiohttp.ClientSession() as session:
            async with session.get(img_url) as resp:
                if resp.status != 200:
                    return await ctx.send("Görsel indirilemedi.")
                data = await resp.read()

     
        image = Image.open(io.BytesIO(data)).convert("RGBA")
        image = image.resize((600, 600))
        draw = ImageDraw.Draw(image)

        try:
            font = ImageFont.truetype("Minecraft.ttf", size=size)  # Minecraft fontu
        except IOError:
            try:
                font = ImageFont.truetype("arial.ttf", size=size)
            except IOError:
                font = ImageFont.load_default()


        bbox = draw.textbbox((0, 0), yazi, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]

   
        image_width, image_height = image.size
        x = (image_width - text_width) // 2
        y = image_height - text_height - 30  

        shadow_color = "black" if renk != "black" else "white"
        shadow_offset = 3

        draw.text((x + shadow_offset, y + shadow_offset), yazi, font=font, fill=shadow_color)

       
        draw.text((x, y), yazi, font=font, fill=renk, stroke_width=2, stroke_fill=shadow_color)

        with io.BytesIO() as output:
            image.save(output, format="PNG")
            output.seek(0)
            await ctx.send(file=discord.File(fp=output, filename="sticker.png"))

    except Exception as e:
        await ctx.send(f"Hata oluştu: {e}")
@bot.command()
async def start(ctx):
    await ctx.send("Merhaba! Ben bir sohbet yöneticisi botuyum!")

@bot.command()
@commands.has_permissions(ban_members=True)
async def ban(ctx, member: discord.Member = None):
    if member:
        if ctx.author.top_role <= member.top_role:
            await ctx.send("Eşit veya daha yüksek rütbeli bir kullanıcıyı banlamak mümkün değildir!")
        else:
            await ctx.guild.ban(member)
            await ctx.send(f"Kullanızı {member.name} banlandı")
    else:
        await ctx.send("Bu komut banlamak istediğiniz kullanıcıyı işaret etmelidir. Örneğin: `!ban @user`")

@ban.error
async def ban_error(ctx, error):
    if isinstance(error, commands.MissingPermissions):
        await ctx.send("Bu komutu çalıştırmak için yeterli izniniz yok.")
    elif isinstance(error, commands.MemberNotFound):
        await ctx.send("Kullanıcı bulunamadı!")
@bot.event
async def on_message(message):
    if message.author == bot.user: 
        return

    if message.channel.id in rastgele:
        if message.content.startswith("https://"):
            try:
               
                if message.author.guild_permissions.ban_members:
                  
                    if message.author.top_role > message.guild.me.top_role: 
                        await message.guild.ban(message.author, reason="https linki göndermek yasaktır.")
                        await message.channel.send(f"{message.author.mention} yasaklılandı! Çünkü https linki gönderdi.")
                        print(f"{message.author.name} yasaklandı.")
                    else:
                        await message.channel.send("Botun yetkisi yetersiz.")
                else:
                    await message.channel.send("Bu komutu kullanmak için 'Üyeleri Yasakla' yetkisine sahip olmanız gerekir.")
            except discord.errors.Forbidden:
                await message.channel.send("Bu kullanıcıyı yasaklayamam. Botumun gerekli yetkileri olduğundan emin olun.")
            except discord.errors.HTTPException:
                await message.channel.send("Yasaklama sırasında bir hata oluştu.")

    await bot.process_commands(message)



bot.run("")
