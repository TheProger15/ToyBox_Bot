async def save_rating(conn, user_id, toy_id, stars):
    return await conn.fetchval("""
        INSERT INTO ratings (user_id, toy_id, stars)
        SELECT $1::bigint, $2::int, $3::int
        WHERE EXISTS (
            SELECT 1 FROM orders
            WHERE user_id = $1 AND toy_id = $2 AND status IN ('new', 'done')
        )
        ON CONFLICT (user_id, toy_id) DO UPDATE SET stars = EXCLUDED.stars
        RETURNING stars
    """, user_id, toy_id, stars)
