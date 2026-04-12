"""
One-off lookup: print every TaxCode in the connected QBO company so we can
find the 5% GST code ID and set it as QB_TAX_CODE_GST_ID in Modal secrets.

Run locally (not in Modal):
    cd gpr-surveys-backend
    python3 scripts/find_gst_tax_code.py

Output is one line per tax code:
    <Id> | <Name> | <Description>

Find the entry that represents 5% GST and copy its Id into Modal secrets:
    Modal dashboard > Secrets > gpr-surveys-secrets > add QB_TAX_CODE_GST_ID = <Id>

Once set, create_quickbooks_invoice.py will automatically apply it on every
generated invoice. Until set, the tool falls back to QBO's customer-level
default tax code.
"""

import sys
from pathlib import Path

# Make tools/ importable when running this script directly from anywhere
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from dotenv import load_dotenv  # noqa: E402

load_dotenv()

from quickbooks.objects.taxcode import TaxCode  # noqa: E402

from tools.qb_client import get_qb_client  # noqa: E402


def main() -> None:
    qb = get_qb_client()
    codes = TaxCode.all(qb=qb)
    if not codes:
        print("No tax codes found in this QBO company.")
        return
    print(f"{'Id':<6} {'Name':<30} Description")
    print("-" * 70)
    for tc in codes:
        tc_id = getattr(tc, "Id", "?")
        name  = getattr(tc, "Name", "") or ""
        desc  = getattr(tc, "Description", "") or ""
        print(f"{tc_id:<6} {name:<30} {desc}")


if __name__ == "__main__":
    main()
