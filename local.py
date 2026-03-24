###Here we import all the libraries we need, OpenAI-compatible client and Discord.py.

from discord import Intents
from discord.ext.commands import Bot
from openai import OpenAI

###We set our token, local API settings, model name and channel id here.

token = "discord token"  # get one at https://discord.com/developers/applications
url = "http://127.0.0.1:8080/v1"  # llama.cpp server OpenAI-compatible endpoint
# model = "local-model"  # set this to the model name your llama.cpp server exposes
channel = 0  # channel id, enable developer mode in discord settings and right-click to copy

###Here we can set the system prompt, basically this is the instructions message and the AI considers this for every response it makes. It is very important.

system_prompt = """
You are Bob, a friendly and helpful assistant. You must be conversational.
You must be very concise to fit in discord message length limit of 2000 chars.
"""

###This is some discord junk we can look over like intents.

intent = Intents.default()
intent.message_content = True

bot = Bot(command_prefix="!", intents=intent)
client = OpenAI(base_url=url, api_key="dummy-api-key") # make sure to change this dummy key if you configured API key in llama.cpp server

###Here we get our chat history, which is a list of a role that is either system, user, assistant or tool, and content which is text.

history = []  # list of role, content pairs

def add_message(role, message):
    history.append({
        "role": role,
        "content": message
    })


add_message("system", system_prompt)


@bot.event
async def on_ready() -> None:
    print(f"Logged in as {bot.user}")
    print("Bot is ready.")


###Here is the main function we're interested in.
#Every time the bot gets a message, this is called.
#We filter for if the message is from a bot or in a wrong channel, return if bad.
#We then create a chat completion - this is the actual "prompt the model" step.
#We also clamp the response to the discord length limit of 2000 characters just in case and then send the response to the channel.

@bot.event
async def on_message(message):
    if message.author.bot:
        return

    if message.channel.id != channel:
        return

    print(f"[{message.author}]> {message.content}")

    add_message("user", message.content)

    response = client.chat.completions.create(
        messages=history,
        model="some-model", #not required by llama.cpp
    ).choices[0].message.content

    add_message("assistant", response)

    print(f"[{bot.user}]> {response}")

    if len(response) > 2000:
        response = response[0:2000]  # clamp to discord length limit

    await message.channel.send(response)


if __name__ == "__main__":
    bot.run(token)
