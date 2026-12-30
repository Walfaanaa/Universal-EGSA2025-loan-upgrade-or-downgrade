from datetime import date, timedelta
from decimal import Decimal, ROUND_HALF_UP


LOAN_LEVELS = {
    "level_1": {"amount": 5000, "days": 15, "rate": "0.05"},
    "level_2": {"amount": 10000, "days": 30, "rate": "0.08"},
    "level_3": {"amount": 15000, "days": 45, "rate": "0.10"},
    "level_4": {"amount": 25000, "days": 60, "rate": "0.15"},
    "level_5": {"amount": 50000, "days": 90, "rate": "0.15"},
    "level_6": {"amount": 100000, "days": 180, "rate": "0.15"},
    "level_7": {"amount": 150000, "days": 270, "rate": "0.15"},
    "level_8": {"amount": 200000, "days": 360, "rate": "0.15"},
}


def money(value):
    return Decimal(str(value)).quantize(
        Decimal("0.01"),
        rounding=ROUND_HALF_UP
    )


def calculate_loan_revision(
    old_level,
    new_level,
    original_date,
    revision_date,
    principal_paid=0,
    interest_paid=None
):
    """
    Universal EGSA2025 loan revision calculator.

    Assumptions:
    - Interest is deducted upfront.
    - Unused prepaid interest is credited proportionally.
    - Outstanding old principal is settled internally.
    - New interest is deducted upfront.
    - New repayment period starts on revision date.
    """

    if old_level not in LOAN_LEVELS:
        raise ValueError("Invalid previous loan level.")

    if new_level not in LOAN_LEVELS:
        raise ValueError("Invalid new loan level.")

    if revision_date < original_date:
        raise ValueError("Revision date cannot precede loan date.")

    old = LOAN_LEVELS[old_level]
    new = LOAN_LEVELS[new_level]

    old_principal = Decimal(str(old["amount"]))
    new_principal = Decimal(str(new["amount"]))

    old_period = old["days"]
    new_period = new["days"]

    old_rate = Decimal(old["rate"])
    new_rate = Decimal(new["rate"])

    old_interest = money(old_principal * old_rate)
    new_interest = money(new_principal * new_rate)

    principal_paid = money(principal_paid)

    if principal_paid < 0 or principal_paid > old_principal:
        raise ValueError("Invalid principal payment.")

    if interest_paid is None:
        interest_paid = old_interest

    interest_paid = money(interest_paid)

    if interest_paid < 0 or interest_paid > old_interest:
        raise ValueError("Invalid interest payment.")

    days_used = (revision_date - original_date).days

    if days_used >= old_period:
        raise ValueError(
            "Original loan period has ended. "
            "Use the normal loan completion workflow."
        )

    unused_days = old_period - days_used

    old_outstanding = money(
        old_principal - principal_paid
    )

    # Reconcile previously paid upfront interest
    unused_interest_credit = money(
        interest_paid * Decimal(unused_days)
        / Decimal(old_period)
    )

    earned_interest = money(
        interest_paid - unused_interest_credit
    )

    # Deduct new interest, applying old interest credit
    new_interest_deduction = money(
        max(
            Decimal("0"),
            new_interest - unused_interest_credit
        )
    )

    excess_interest_credit = money(
        max(
            Decimal("0"),
            unused_interest_credit - new_interest
        )
    )

    # Settle old principal and calculate cash adjustment
    additional_cash = money(
        new_principal
        - old_outstanding
        - new_interest
        + unused_interest_credit
    )

    new_due_date = revision_date + timedelta(
        days=new_period
    )

    return {
        "old_level": old_level,
        "new_level": new_level,

        "old_principal": money(old_principal),
        "new_principal": money(new_principal),

        "old_interest": old_interest,
        "interest_paid": interest_paid,
        "earned_interest": earned_interest,
        "unused_interest_credit": unused_interest_credit,

        "old_outstanding_principal": old_outstanding,
        "new_interest": new_interest,
        "new_interest_deduction": new_interest_deduction,
        "excess_interest_credit": excess_interest_credit,

        "principal_paid": principal_paid,
        "days_used": days_used,
        "unused_days": unused_days,

        "additional_cash": additional_cash,
        "cash_to_disburse": max(
            Decimal("0"), additional_cash
        ),
        "cash_to_collect": max(
            Decimal("0"), -additional_cash
        ),

        "revision_date": revision_date,
        "new_due_date": new_due_date,

        "revision_type": (
            "Upgrade"
            if new_principal > old_principal
            else "Downgrade"
            if new_principal < old_principal
            else "Same Level"
        )
    }