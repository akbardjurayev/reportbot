from typing import Union

import asyncpg
from asyncpg import Connection
from asyncpg.pool import Pool

from data import config


class Database:

    def __init__(self):
        self.pool: Union[Pool, None] = None

    async def create(self):
        self.pool = await asyncpg.create_pool(
            user=config.DB_USER,
            password=config.DB_PASS,
            host=config.DB_HOST,
            database=config.DB_NAME,
            port=config.DB_PORT
        )

    async def execute(self, command, *args,
                      fetch: bool = False,
                      fetchval: bool = False,
                      fetchrow: bool = False,
                      execute: bool = False
                      ):
        async with self.pool.acquire() as connection:
            connection: Connection
            async with connection.transaction():
                if fetch:
                    result = await connection.fetch(command, *args)
                elif fetchval:
                    result = await connection.fetchval(command, *args)
                elif fetchrow:
                    result = await connection.fetchrow(command, *args)
                elif execute:
                    result = await connection.execute(command, *args)
            return result

    @staticmethod
    def format_args(sql, parameters: dict):
        sql += " AND ".join([
            f"{item} = ${num}" for num, item in enumerate(parameters.keys(),
                                                          start=1)
        ])
        return sql, tuple(parameters.values())

    async def create_users_table(self):
        sql = """CREATE TABLE IF NOT EXISTS public.users (         
        id bigserial primary key,
        username    varchar(255),
        name        varchar(255),
        car_number  varchar(255) default null,
        company_name  varchar(255),
        goal  varchar(255),
        term  varchar(255),
        period  varchar(255),
        pass_number  varchar(255),
        status  varchar(255) default 'active',
        departure_time  varchar(255) default null,
        created_at  timestamp(0) default now() not null,
        updated_at  timestamp(0) default now() not null
        );"""
        await self.execute(sql, execute=True)


    async def create_user(self, **kwargs):
        sql = """INSERT INTO public.users (username, name, car_number, company_name, goal, term, period, pass_number, created_at, updated_at) VALUES ($1,$2,$3,$4,$5,$6,$7,$8,$9,$10)"""
        return await self.execute(sql, *kwargs.values(), execute=True)

    async def select_all_users(self):
        sql = "SELECT * FROM public.users"
        return await self.execute(sql, fetch=True)

    async def select_daily_users(self):
        sql = "SELECT * FROM users WHERE created_at >= CURRENT_DATE AND created_at < CURRENT_DATE + INTERVAL '1 day';"
        return await self.execute(sql, fetch=True)

    async def select_weekly_users(self):
        sql = "SELECT * FROM users WHERE created_at >= NOW() - INTERVAL '7 days';"
        return await self.execute(sql, fetch=True)

    async def select_monthly_users(self):
        sql = "SELECT *  FROM users WHERE created_at >= date_trunc('month', NOW()) AND created_at <  date_trunc('month', NOW()) + INTERVAL '1 month';"
        return await self.execute(sql, fetch=True)

    async def select_yearly_users(self):
        sql = "SELECT *  FROM users WHERE created_at >= date_trunc('month', NOW()) AND created_at <  date_trunc('month', NOW()) + INTERVAL '1 year';"
        return await self.execute(sql, fetch=True)

    async def update_user_status(self,  pass_number: str):
        sql = """UPDATE  public.users SET status = 'inactive' WHERE pass_number = $1"""
        return await self.execute(sql, pass_number, execute=True)

    async def select_user_by_number(self, pass_number: str):
        sql = """SELECT * FROM public.users WHERE pass_number = $1 LIMIT 1"""
        return await self.execute(sql, pass_number, fetchrow=True)

    async def change_status(self):
        sql = "SELECT * FROM public.users"
        return await self.execute(sql, fetch=True)

    async def get_pass_number(self):
        sql = "SELECT pass_number FROM public.users"
        return await self.execute(sql, fetch=True)

    async def select_user(self, **kwargs):
        sql = "SELECT * FROM public.users WHERE "
        sql, parameters = self.format_args(sql, parameters=kwargs)
        return await self.execute(sql, *parameters, fetchrow=True)

    async def count_users(self):
        sql = "SELECT COUNT(*) FROM public.users"
        return await self.execute(sql, fetchval=True)

    async def drop_users(self):
        await self.execute("DROP TABLE public.users", execute=True)
