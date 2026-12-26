async def get_top_3(conn):
    return await conn.fetch("""
        SELECT t.title, SUM(o.pieces) AS pieces
        FROM toys AS t
        JOIN orders AS o ON o.toy_id = t.id
        WHERE o.status <> 'canceled'
        GROUP BY t.id
        ORDER BY pieces DESC, t.title
        LIMIT 3
    """)


async def get_no_orders(conn):
    return await conn.fetch("""
        SELECT t.title, k.title AS kind
        FROM toys AS t
        JOIN kinds AS k ON k.id = t.kind_id
        WHERE NOT EXISTS (
            SELECT 1 FROM orders AS o
            WHERE o.toy_id = t.id AND o.status <> 'canceled'
        )
        ORDER BY t.title
    """)

async def get_expensive(conn):
    return await conn.fetch("""
        SELECT t.title, t.price, k.title AS kind
        FROM toys AS t
        JOIN kinds AS k ON k.id = t.kind_id
        WHERE t.price > (
            SELECT AVG(other.price) FROM toys AS other
            WHERE other.kind_id = t.kind_id
        )
        ORDER BY t.price DESC, t.title
    """)


async def get_best_clients(conn):
    return await conn.fetch("""
        SELECT u.name, SUM(o.pieces * t.price::bigint) AS spent
        FROM users AS u
        JOIN orders AS o ON o.user_id = u.telegram_id
        JOIN toys AS t ON t.id = o.toy_id
        WHERE o.status <> 'canceled'
        GROUP BY u.telegram_id
        HAVING SUM(o.pieces * t.price::bigint) > (
            SELECT AVG(totals.amount)
            FROM (
                SELECT SUM(ord.pieces * toy.price::bigint) AS amount
                FROM orders AS ord
                JOIN toys AS toy ON toy.id = ord.toy_id
                WHERE ord.status <> 'canceled'
                GROUP BY ord.user_id
            ) AS totals
        )
        ORDER BY spent DESC, u.name
    """)
