
from datetime import date, datetime, timedelta
from decimal import Decimal, ROUND_HALF_UP

# ==========================================================
# EGSA2025 LOAN LEVEL CONFIGURATION
# ==========================================================

LOAN_LEVELS = {
    "level_1": {"amount": 5000,   "days": 15,  "rate": 0.05},
    "level_2": {"amount": 10000,  "days": 30,  "rate": 0.08},
    "level_3": {"amount": 15000,  "days": 45,  "rate": 0.10},
    "level_4": {"amount": 25000,  "days": 60,  "rate": 0.15},
    "level_5": {"amount": 50000,  "days": 90,  "rate": 0.15},
    "level_6": {"amount": 100000, "days": 180, "rate": 0.15},
    "level_7": {"amount": 150000, "days": 270, "rate": 0.15},
    "level_8": {"amount": 200000, "days": 360, "rate": 0.15},
}


# ==========================================================
# MONEY ROUNDING
# ==========================================================

def money(value):
    return Decimal(str(value)).quantize(
        Decimal("0.01"),
        rounding=ROUND_HALF_UP
    )


# ==========================================================
# UNIVERSAL UPGRADE / DOWNGRADE CALCULATOR
# ==========================================================

def calculate_loan_revision(
    original_loan_date,
    previous_level,
    new_level,
    revision_date=None
):

    # Default revision date = today
    if revision_date is None:
        revision_date = date.today()

    # Convert string dates
    if isinstance(original_loan_date, str):
        original_loan_date = datetime.strptime(
            original_loan_date, "%Y-%m-%d"
        ).date()

    if isinstance(revision_date, str):
        revision_date = datetime.strptime(
            revision_date, "%Y-%m-%d"
        ).date()

    # Validate loan levels
    if previous_level not in LOAN_LEVELS:
        raise ValueError("Invalid previous loan level.")

    if new_level not in LOAN_LEVELS:
        raise ValueError("Invalid new loan level.")

    if revision_date < original_loan_date:
        raise ValueError("Revision date cannot precede original loan date.")

    old = LOAN_LEVELS[previous_level]
    new = LOAN_LEVELS[new_level]

    # ======================================================
    # PREVIOUS LOAN
    # ======================================================

    old_principal = Decimal(str(old["amount"]))
    old_rate = Decimal(str(old["rate"]))
    old_days = old["days"]

    old_interest = money(old_principal * old_rate)

    old_net_proceeds = money(
        old_principal - old_interest
    )

    old_due_date = original_loan_date + timedelta(days=old_days)

    # ======================================================
    # NEW LOAN
    # ======================================================

    new_principal = Decimal(str(new["amount"]))
    new_rate = Decimal(str(new["rate"]))
    new_days = new["days"]

    new_interest = money(new_principal * new_rate)

    # ======================================================
    # USED AND UNUSED PERIOD
    # ======================================================

    days_used = (revision_date - original_loan_date).days

    if days_used >= old_days:
        raise ValueError(
            "The previous loan period has ended. "
            "A new loan should follow the normal loan process."
        )

    unused_days = old_days - days_used

    # ======================================================
    # UNUSED PREPAID INTEREST CREDIT
    # ======================================================

    unused_interest_credit = money(
        old_interest * Decimal(unused_days) / Decimal(old_days)
    )

    earned_old_interest = money(
        old_interest - unused_interest_credit
    )

    # ======================================================
    # NEW NET LOAN PROCEEDS
    # ======================================================

    new_interest_after_credit = money(
        max(Decimal("0"), new_interest - unused_interest_credit)
    )

    new_net_proceeds = money(
        new_principal - new_interest + unused_interest_credit
    )

    # ======================================================
    # ADDITIONAL CASH
    # ======================================================

    additional_cash = money(
        new_net_proceeds - old_net_proceeds
    )

    cash_to_disburse = max(Decimal("0"), additional_cash)
    cash_to_collect = max(Decimal("0"), -additional_cash)

    # ======================================================
    # NEW MATURITY DATE
    # ======================================================

    new_due_date = revision_date + timedelta(days=new_days)

    # ======================================================
    # REVISION TYPE
    # ======================================================

    if new_principal > old_principal:
        revision_type = "UPGRADE"
    elif new_principal < old_principal:
        revision_type = "DOWNGRADE"
    else:
        revision_type = "SAME LEVEL"

    # ======================================================
    # RESULT
    # ======================================================

    return {
        "revision_type": revision_type,

        "original_loan_date": original_loan_date,
        "revision_date": revision_date,

        "previous_level": previous_level,
        "new_level": new_level,

        "previous_principal": money(old_principal),
        "previous_interest": old_interest,
        "previous_net_proceeds": old_net_proceeds,
        "previous_due_date": old_due_date,

        "days_used": days_used,
        "unused_days": unused_days,

        "earned_old_interest": earned_old_interest,
        "unused_interest_credit": unused_interest_credit,

        "new_principal": money(new_principal),
        "new_interest": new_interest,
        "new_interest_after_credit": new_interest_after_credit,
        "new_net_proceeds": new_net_proceeds,

        "additional_cash": additional_cash,
        "cash_to_disburse": cash_to_disburse,
        "cash_to_collect": cash_to_collect,

        "new_due_date": new_due_date
    }


# ==========================================================
# EXAMPLE
# ==========================================================

if __name__ == "__main__":

    result = calculate_loan_revision(
        original_loan_date="2026-09-28",
        previous_level="level_6",
        new_level="level_8",
        revision_date="2026-12-30"
    )

    print("\n===== EGSA2025 LOAN REVISION =====")

    for key, value in result.items():
        print(f"{key}: {value}")
