"""Make ``web.base.url.freeze`` a real boolean.

19.0 only tested the parameter for truthiness, so any text froze the base URL
(e.g. the URL itself). 20.0 reads it with ``get_bool``: a value that is no
boolean is logged as invalid and counts as false, so the next admin login
overwrites ``web.base.url`` with the host it came from.
"""
import logging

from odoo.tools import str2bool

_logger = logging.getLogger(__name__)


def migrate(cr, version):
    cr.execute("SELECT id, value FROM ir_config_parameter WHERE key = 'web.base.url.freeze'")
    row = cr.fetchone()
    if not row or row[1] is None:
        return
    try:
        str2bool(row[1])
    except ValueError:
        value = 'True' if row[1].strip() else 'False'
        cr.execute("UPDATE ir_config_parameter SET value = %s WHERE id = %s", [value, row[0]])
        _logger.info("web.base.url.freeze %r -> %s", row[1], value)
