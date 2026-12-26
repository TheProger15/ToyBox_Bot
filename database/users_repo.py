async def add_user(conn, telegram_id, name, city):
    await conn.execute("""
        INSERT INTO users (telegram_id, name, city)
        VALUES ($1, $2, $3)
        ON CONFLICT (telegram_id) DO NOTHING
    """, telegram_id, name, city)


async def get_user(conn, telegram_id):
    return await conn.fetchrow(
        "SELECT * FROM users WHERE telegram_id = $1", telegram_id
    )


async def get_profile(conn, user_id):
    return await conn.fetchrow("""
        SELECT u.name, u.city, COUNT(o.id) AS orders_count,
               COALESCE(SUM(o.pieces * t.price::bigint), 0) AS spent
        FROM users AS u
        LEFT JOIN orders AS o ON o.user_id = u.telegram_id AND o.status <> 'canceled'
        LEFT JOIN toys AS t ON t.id = o.toy_id
        WHERE u.telegram_id = $1
        GROUP BY u.telegram_id
    """, user_id)
