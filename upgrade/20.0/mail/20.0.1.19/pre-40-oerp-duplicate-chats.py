"""Turn duplicate direct chats into group chats.

mail 20.0 stores the member combination of a chat in ``member_indices`` with a
unique index (``channel_type = 'chat'``). 19.0 allowed several chats with the
same members (e.g. two chats of one partner with himself), so computing the new
column hits ``discuss_channel_member_indices_unique``. The oldest chat of each
combination stays a chat, the others become group chats and keep their messages
and members.
"""
import logging

_logger = logging.getLogger(__name__)


def migrate(cr, version):
    cr.execute("""
        WITH chat AS (
            SELECT c.id,
                   (SELECT string_agg(CASE WHEN m.partner_id IS NOT NULL
                                           THEN 'p' || m.partner_id ELSE 'g' || m.guest_id END,
                                      ',' ORDER BY m.partner_id IS NULL, m.partner_id, m.guest_id)
                      FROM discuss_channel_member m
                     WHERE m.channel_id = c.id) AS members
              FROM discuss_channel c
             WHERE c.channel_type = 'chat'
        ), ranked AS (
            SELECT id, row_number() OVER (PARTITION BY members ORDER BY id) AS pos
              FROM chat
             WHERE members IS NOT NULL
        )
        UPDATE discuss_channel c
           SET channel_type = 'group'
          FROM ranked r
         WHERE r.id = c.id AND r.pos > 1
     RETURNING c.id
    """)
    ids = [row[0] for row in cr.fetchall()]
    if ids:
        _logger.info("Duplicate chats turned into group chats: %s", sorted(ids))
