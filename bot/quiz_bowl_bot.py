#makes .env work
import os
from dotenv import load_dotenv

from pathlib import Path
import discord
from discord.ext import commands
import random
import asyncio
import pandas as pd
import Levenshtein as lev

#get discord token from .env
load_dotenv()
TOKEN = os.getenv('DISCORD_TOKEN')

#get questions
custom = pd.read_csv(Path(__file__).parent.parent.__str__() + r'\bot\questions\custom_questions.csv')
general = pd.read_csv(Path(__file__).parent.parent.__str__() + r'\bot\questions\general_questions.csv')

#sets up client
intents = discord.Intents.default()
intents.message_content = True
intents.members = True
client = commands.Bot(intents=intents,command_prefix='!')

#ready confirmation
@client.event
async def on_ready():
    print('{0} has connected to discord!'.format(client.user))
    print('"{0}" is connected to the following servers:'.format(client.user))
    for guild in client.guilds:
        print('    - "{0}" with the id: "{1}"'.format(guild.name, guild.id))

    #await client.tree.sync()

#on joining server
@client.event
async def on_guild_join(guild):
    for channel in guild.text_channels:
        if channel.permissions_for(guild.me).send_messages: 
            await channel.send("hey look a random discord bot just joined! (that's crazy)\ndo **!help**")
        break

#levenshtein distance
def is_similar(input, answer):
    print(input)
    print(answer)
    distance = lev.distance(input, answer)
    leniency = round(len(answer) / 4)
    print(f'distance: {distance}\nans diff: {leniency}\n')
    if distance <= leniency:
        print('^^^^^^^^')
        return True
    else:
        return False

q_happening = False
q_end = False
question_answered = False
@client.event
async def on_message(message):

    if message.content.lower() == '!help':
        await message.channel.send("This is an discord bot that will read out quiz bowl questions and take answers in the form of messages. Do '!q' to get a question, and then type the answer in chat.\n"
                                   "- Do '!q ' and then put 'science', 'history', 'literature', 'mythology', 'religion', 'geography', 'philosophy', or 'art' to get a question of that type.\n"
                                   "- Just do '!q' for random general stuff.\n"
                                   "There are currently just under 400 questions, which should be enough for now. Enjoy!")

    global q_happening
    global random_question_num
    global q_end
    global q
    global question_answered
    global answers
    subjects = ['science', 'history', 'literature', 'mythology', 'religion', 'geography', 'philosophy', 'art']#, 'current event', 'trash']
    if '!q' in message.content.lower() and q_happening == False and message.author != client.user:
        q_happening = True
        print('Question started')


        #gets random question from selected spreadsheet
        q = general

        for subject in subjects:
            marker = '!q ' + subject
            if message.content.lower() == marker:
                q = general[general['catagory'] == subject]

        if message.content.lower() == '!q custom':
            q = custom

            
        random_question_num = random.randint(0, len(q)-1)
        random_question = q.iloc[random_question_num]['question']


        #puts all answers into a list (answers)
        answers = []
        answer_num = 0
        while True:
            answer_num = answer_num + 1

            try:
                current_ans = str(q.iloc[random_question_num]['ans' + str(answer_num)])
            except KeyError:
                break

            if current_ans == 'nan':
                break
            else:
                answers.append(current_ans)


        split_words = random_question.split(' ')
        split_words[-1] += '​'
        word_count = 0
        output = ''
        for word in split_words:
            word_count = word_count + 1
            output += word + ' '

            if question_answered == True:
                if word == split_words[-1]:
                    question_answered = False
                    if output != '':
                        await message.channel.send(output)
                        await message.channel.send(f"**>>The correct answer was: {q.iloc[random_question_num]['full_ans']}.**")
            else:
                if word_count == 10:
                    await message.channel.send(output)
                    word_count = 0
                    output = ''
                    await asyncio.sleep(1.75)

                if word == split_words[-1]:
                    if output != '':
                        await message.channel.send(output)
                    await asyncio.sleep(7)
                    await message.channel.send(f"**>>The correct answer was: {q.iloc[random_question_num]['full_ans']}.**")


            
        q_happening = False
        question_answered = False
        print('Question ended\n-------------')

    if q_happening == True and message.author != client.user:
        msgs = message.content.split(' ')
        msgs.append(message.content)

        for ans in answers:
            for msg in msgs:
                ans = ans.lower()
                msg = msg.lower()
                if ans in msg:
                    await message.channel.send(f'**>>{message.author.mention} got the question right! The rest of the question was:**')
                    question_answered = True
                    break

                elif is_similar(msg, ans):
                    await message.channel.send(f'**>>{message.author.mention} got the question right! The rest of the question was:**')
                    question_answered = True
                    break


@client.tree.command()
async def on(interaction: discord.Interaction):
        await interaction.response.send_message("I am pretty sure that I'm on?", ephemeral=True)


client.run(TOKEN) #runs the thingy