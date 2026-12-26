import asyncpg


async def create_pool(database_url):
    return await asyncpg.create_pool(database_url, min_size=1, max_size=5)


async def create_tables(conn):
    await conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            telegram_id BIGINT PRIMARY KEY,
            name VARCHAR(50) NOT NULL,
            city VARCHAR(50) NOT NULL
        );

        CREATE TABLE IF NOT EXISTS kinds (
            id SERIAL PRIMARY KEY,
            title VARCHAR(50) NOT NULL UNIQUE
        );

        CREATE TABLE IF NOT EXISTS toys (
            id SERIAL PRIMARY KEY,
            kind_id INT NOT NULL REFERENCES kinds(id),
            title VARCHAR(50) NOT NULL,
            price INT NOT NULL CHECK (price > 0)
        );

        CREATE TABLE IF NOT EXISTS orders (
            id SERIAL PRIMARY KEY,
            user_id BIGINT NOT NULL REFERENCES users(telegram_id),
            toy_id INT NOT NULL REFERENCES toys(id),
            pieces INT NOT NULL CHECK (pieces BETWEEN 1 AND 15),
            status VARCHAR(10) NOT NULL DEFAULT 'new'
                CHECK (status IN ('new', 'done', 'canceled'))
        );

        CREATE TABLE IF NOT EXISTS ratings (
            user_id BIGINT NOT NULL REFERENCES users(telegram_id),
            toy_id INT NOT NULL REFERENCES toys(id),
            stars INT NOT NULL CHECK (stars BETWEEN 1 AND 5),
            PRIMARY KEY (user_id, toy_id)
        );
    """)
