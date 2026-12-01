from aiogram import Bot, Dispatcher, F
import os
from dotenv import load_dotenv
import asyncio
from aiogram.fsm.state import StatesGroup, State
from aiogram.fsm.context import FSMContext
from decimal import Decimal
from aiogram.types import (Message, ReplyKeyboardMarkup, KeyboardButton,
                           InlineKeyboardMarkup, InlineKeyboardButton,
                           CallbackQuery)
from database import connect, create_tables, add_events, view_events, show_event_info




class AddEvent(StatesGroup):
    title=State()
    description=State()
    ticket_price=State()


load_dotenv()

bot=Bot(os.getenv('Bot_Token'))
dp=Dispatcher()



@dp.message(F.text=='/start')
async def start_bot(message: Message):
    buttons=ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text='📅 View Events')],
            [KeyboardButton(text='🎟 My Bookings')],
            [KeyboardButton(text='➕ Add Event')]
        ], resize_keyboard=True
    )
    await message.answer(f'😊 You are welcomed to book events with me,{message.from_user.first_name}!', reply_markup=buttons)


# @dp.message(F.text == 'Cancel')
# async def start_bot(message: Message, state: FSMContext):
#     await state.clear()
#     user = message.from_user
#     await message.answer('Canceled the operation', reply_markup=menu_buttons(user.id)) 


@dp.message(F.text=='➕ Add Event')
async def add_events(message: Message, state: FSMContext):

    await message.answer("Send event title: ")
    await state.set_state(AddEvent.title)

@dp.message(AddEvent.title)
async def get_title(message: Message, state: FSMContext):
    await state.update_data(title=message.text)
    await message.answer("Send event description: ")
    await state.set_state(AddEvent.description)

@dp.message(AddEvent.description)
async def set_description(message: Message, state: FSMContext):
    await state.update_data(description=message.text)
    await message.answer("Send event's ticket price: ")
    await state.set_state(AddEvent.ticket_price)


@dp.message(AddEvent.ticket_price)
async def set_price(message: Message, state: FSMContext):
    await state.update_data(ticket_price=Decimal(message.text))
    data= await state.get_data()
    result=await add_events(data['title'], data['description'], data['ticket_price'])
    if result:
        await message.answer('Event is added to database')
    else:
        await message.answer('Event is not added to database')
    await state.clear()
    print(data)




@dp.message(F.text == "📅 View Events")
async def view_events(message: Message):
    events = await view_events()
    buttons=[]

    for i in events:
        print(i)
        button = InlineKeyboardButton(text=f"{i['title']} | {i['ticket_price']}tjs", callback_data=f"event:{i['id']}") 
        buttons.append([button])

    keyboard = InlineKeyboardMarkup(inline_keyboard=buttons)
    await message.answer("📅 Available Events:", reply_markup=keyboard)


dp.callback_query(F.data.startswith('event:'))
async def event_details(callback: CallbackQuery):
    event_id = int(callback.data.split(":")[1])
    event = await show_event_info(event_id)

    if not event:
        await callback.answer("Event not found.", show_alert=True)
        return
    book_keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="✅ Book Now", callback_data=f"book:{event.id}")]
        ]
    )

    text = (
        f"🎭 <b>{event.title}</b>\n"
        f"💵 Price: <b>{event.ticket_price}</b>\n\n"
        f"{event.description}"
    )
    await callback.message.answer(text, parse_mode="HTML", reply_markup=book_keyboard)
    await callback.answer()


async def main():
    print('Bot Started')
    await connect()
    await create_tables()
    await dp.start_polling(bot)

if __name__=='__main__':
    asyncio.run(main())