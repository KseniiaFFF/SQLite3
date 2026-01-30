import telebot
import sqlite3
import random


bot = telebot.TeleBot(TOKEN)

games = {}

def db(str, params = ()):

  connection = sqlite3.connect('num.db', check_same_thread=False)
  cursor = connection.cursor()
  cursor.execute(str,params)
  connection.commit()

db("""
CREATE TABLE IF NOT EXISTS users (
    chat_id_num INTEGER,
    nums INTEGER,
    attempts_num INTEGER 
)
""")  

def start_new_game(chat_id):
    
    number = random.randint(1, 100)
    games[chat_id] = {"number": number,"attempts": 0,"active": True}
    db("""
        INSERT INTO users (chat_id_num, nums, attempts_num) 
        VALUES (?,?,?)
        """,(chat_id, None, None)
        )

@bot.message_handler(commands=["start"])
def start(message):
    
    chat_id = message.chat.id
    start_new_game(chat_id)
    bot.send_message(chat_id,"Я загадал число от 1 до 100.\nПопробуй угадать!")

@bot.message_handler(commands=["restart"])
def restart(message):
    
    chat_id = message.chat.id
    start_new_game(chat_id)
    db("DELETE FROM users WHERE chat_id_num=?", (chat_id,))
    bot.send_message(chat_id, "Игра перезапущена. Угадывай число заново.")

@bot.message_handler(func=lambda m: m.text and m.text.isdigit())
def guess(message):
    
    chat_id = message.chat.id

    if chat_id not in games:
        bot.send_message(chat_id, "Напиши /start, чтобы начать игру.")
        return

    game = games[chat_id]

    if not game["active"]:
        bot.send_message(chat_id, "Игра окончена. Напиши /restart.")
        return

    guess_number = int(message.text)
    game['attempts'] += 1
    x = game['attempts']

    db("""
        INSERT INTO users (chat_id_num, nums, attempts_num) 
        VALUES (?,?,?)
        """,(chat_id, guess_number, x)
        )

    if guess_number < game["number"]:
        bot.send_message(chat_id, "Моё число больше.")
        db(
        "UPDATE users SET nums = ? WHERE attempts_num = ?", 
        (guess_number, x)
        )
    elif guess_number > game["number"]:
        bot.send_message(chat_id, "Моё число меньше.")
        db(
        "UPDATE users SET nums = ? WHERE attempts_num = ?", 
        (guess_number, x)
        )
    else:
        game["active"] = False
        bot.send_message(chat_id,f"Ты угадал число {game['number']} за {x} попыток!")
        db(
            "UPDATE users SET nums = ? WHERE attempts_num = ?", 
            (guess_number, x)
            )
       

@bot.message_handler(func=lambda m: True)
def wrong_input(message):
    chat_id = message.chat.id
    bot.send_message(chat_id, "Введи число от 1 до 100.")

bot.infinity_polling()