"""Optional: copy every new booking to a Google Sheet.

Enabled only when GOOGLE_SHEET_ID and GOOGLE_CREDENTIALS_FILE are set.
Without them the bot works the same and keeps bookings in SQLite.
"""

import logging

from storage import COLUMNS, Booking

log = logging.getLogger(__name__)


class SheetsExporter:
    def __init__(self, sheet_id: str, credentials_file: str):
        import gspread  # imported here so gspread stays optional

        client = gspread.service_account(filename=credentials_file)
        self.worksheet = client.open_by_key(sheet_id).sheet1
        if not self.worksheet.row_values(1):
            self.worksheet.append_row(COLUMNS)

    def append(self, booking: Booking) -> None:
        row = [getattr(booking, column) for column in COLUMNS]
        self.worksheet.append_row(row, value_input_option="USER_ENTERED")


def make_exporter(sheet_id: str | None, credentials_file: str | None):
    if not (sheet_id and credentials_file):
        return None
    try:
        return SheetsExporter(sheet_id, credentials_file)
    except Exception:
        log.exception("Google Sheets disabled: could not connect")
        return None
