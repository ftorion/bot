from aiogram import Bot, executor, Dispatcher, types
from dotenv import load_dotenv, dotenv_values
from loguru import logger
from aiogram.dispatcher.filters.state import State, StatesGroup
from aiogram.dispatcher import FSMContext
import inline_key
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from aiogram.contrib.fsm_storage.memory import MemoryStorage

load_dotenv()

msg = MIMEMultipart()


class User_info(StatesGroup):
    user_name = State()
    user_link = State()
    user_phone = State()
    user_message = State()



async def Initlog(_):
    logger.add("logs/{time: YYYY-MM-DD}.log", colorize=True, format="[{time: YYYY-MM-DD HH:mm:ss}] | {level} | {message}", rotation="20KB", compression="zip")

config = dotenv_values(".env")
bot = Bot(token=config.get("TOKEN"))
dp = Dispatcher(bot,  storage=MemoryStorage())

to_email = str(config.get('EMAIL'))
password = str(config.get('PASSWORD'))
server = smtplib.SMTP("smtp.gmail.com: 587")


@dp.message_handler(commands=['start'])
async def message_start(message: types.Message):
    await bot.send_message(message.chat.id, "Привет я бот ТехноСофт могу тебе помочь?", reply_markup= inline_key.inline_menu)

@dp.callback_query_handler(lambda c: c.data == 'info')
async def inline_button(callbac : types.CallbackQuery):
    await bot.send_message(callbac.from_user.id, "инфо")

@dp.callback_query_handler( lambda c: c.data == 'create', state=None)
async def inline_button(callbac : types.CallbackQuery):
    await bot.send_message(callbac.from_user.id, "пришлите свой номер телефона для обратной связи в форме \n 71112223344")
    await User_info.user_name.set()

@dp.message_handler(state=User_info.user_name)
async def user_name_user_link(callbac: types.Message, state: FSMContext):
    print(1231)
    try:
        async with state.proxy() as data:
            data["user_name"] = callbac.from_user.full_name 
            data["user_link"] ="@" + str(callbac.from_user.username)
            if isinstance(int(callbac.text), int):
                data["user_phone"] = callbac.text
                await bot.send_message(callbac.from_user.id, "опишите ваш заказ одним сообщением")
                await User_info.next()
            else:
                await bot.send_message(callbac.from_user.id, "введите верно")
    except:
        await bot.send_message(callbac.from_user.id, "введите верно")

@dp.message_handler(state=User_info.user_link)
async def user_name_user_link(callbac: types.Message, state: FSMContext):
    async with state.proxy() as data:
        data["user_message"] = callbac.text
        await msg.attach(MIMEText(data, 'plain'))
        await server.starttls()
        await server.login(to_email, password)
        await server.sendmail(to_email, to_email, msg.as_string())
        await server.quit()
        await state.finish()
        await bot.send_message(callbac.from_user.id, "запрос отправлен ожидайте обратной связи ")
if __name__ == "__main__":
    executor.start_polling(dispatcher=dp, skip_updates=True, on_startup=Initlog ,timeout=2)