async def get_kinds(conn):
    return await conn.fetch("""
        SELECT k.id, k.title, COUNT(t.id) AS toys_count
        FROM kinds AS k
        LEFT JOIN toys AS t ON t.kind_id = k.id
        GROUP BY k.id
        ORDER BY k.title
    """)


async def get_toys(conn, kind_id):
    return await conn.fetch("""
        SELECT id, title, price FROM toys
        WHERE kind_id = $1
        ORDER BY title
    """, kind_id)


async def get_toy(conn, toy_id):
    return await conn.fetchrow("""
        SELECT t.id, t.title, t.price, k.title AS kind,
               ROUND(AVG(r.stars), 1) AS rating, COUNT(r.stars) AS ratings_count
        FROM toys AS t
        JOIN kinds AS k ON k.id = t.kind_id
        LEFT JOIN ratings AS r ON r.toy_id = t.id AND EXISTS (
            SELECT 1 FROM orders AS o
            WHERE o.user_id = r.user_id AND o.toy_id = r.toy_id
              AND o.status IN ('new', 'done')
        )
        WHERE t.id = $1
        GROUP BY t.id, k.title
    """, toy_id)
