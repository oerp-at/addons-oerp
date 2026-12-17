"""Remove device logs without user.

19.0 linked ``res.device.log.user_id`` to res.users with ``ON DELETE SET NULL``,
so deleting a user left its device logs without user. 20.0 keeps the user id as
a required integer; the NOT NULL constraint fails on those rows. They belong to
users that no longer exist and are shown nowhere, so they are dropped.
"""
import logging

from odoo.upgrade import util

_logger = logging.getLogger(__name__)


def migrate(cr, version):
    if not util.table_exists(cr, "res_device_log"):
        return
    cr.execute("DELETE FROM res_device_log WHERE user_id IS NULL")
    if cr.rowcount:
        _logger.info("Device logs without user removed: %s", cr.rowcount)
