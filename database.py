import asyncpg
import os
from dotenv import load_dotenv

load_dotenv()
conn=None

async def connect():
    global conn
    try:
        conn=await asyncpg.create_pool(
            database=os.getenv('database'),
            password=os.getenv('password'),
            user='postgres',
            host='localhost',
            port=5432
        )
        print('Connected!')
    except Exception as e:
        print('Not connected!', e)

async def create_tables():
    try:
        await conn.execute('''
        create table if not exists events(
        id serial primary key,
        title varchar(255) not null,
        description text,
        ticket_price numeric(10,2) check (ticket_price>0)
        );
        create table if not exists booking(
        id serial primary key, 
        tg_id bigint,
        event_id int references events(id),
        full_name varchar(255) not null,
        phone varchar(255)
        )''')

        print('Table created!')
    except Exception as e:
        print('Not created!', e)
        
async def add_events(title, description, ticket_price):
    try:
        await conn.execute('''Insert into events (title, description, ticket_price) values($1,$2,$3)''', title, description, ticket_price)
        print('Event is added to database')
        return True
    except Exception as e:
        print('Event is not added to database', e)
        return False


async def view_events():
    try:
            item = await conn.fetch("SELECT * FROM events")
            print('all events')
            return item
    except Exception as e:
             print(e, 'no events')
             return False


async def show_event_info(id):
        try:
            item = await conn.fetchrow("SELECT * FROM events where id = $1", id)
            print('added to db an event')
            return item
        except Exception as e:
             print(e, 'didnt add event')
             return False