async def get_order_preview(conn, toy_id, pieces):
    return await conn.fetchrow("""
        SELECT title, $2::int AS pieces, price::bigint * $2::int AS total
        FROM toys WHERE id = $1 AND $2::int BETWEEN 1 AND 15
    """, toy_id, pieces)

async def create_order(conn, user_id, toy_id, pieces):
    return await conn.fetchval("""
        INSERT INTO orders (user_id, toy_id, pieces)
        VALUES ($1, $2, $3) RETURNING id
    """, user_id, toy_id, pieces)

async def get_user_orders(conn, user_id):
    return await conn.fetch("""
        SELECT o.id, t.title, o.pieces, o.pieces * t.price::bigint AS total, o.status
        FROM orders AS o
        JOIN toys AS t ON t.id = o.toy_id
        WHERE o.user_id = $1
        ORDER BY o.id DESC
    """, user_id)

async def cancel_order(conn, order_id, user_id):
    result = await conn.execute("""
        UPDATE orders SET status = 'canceled'
        WHERE id = $1 AND user_id = $2 AND status = 'new'
    """, order_id, user_id)
    return result == "UPDATE 1"
