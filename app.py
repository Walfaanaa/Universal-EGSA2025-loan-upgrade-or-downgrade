from datetime import date, datetime, timedelta
from decimal import Decimal, ROUND_HALF_UP

import streamlit as st
import pandas as pd


# ==========================================================
# PAGE CONFIGURATION
# ==========================================================

st.set_page_config(
    page_title="EGSA2025 | Universal Loan Revision",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded"
)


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
# MONEY FUNCTIONS
# ==========================================================

def money(value):
    return Decimal(str(value)).quantize(
        Decimal("0.01"),
        rounding=ROUND_HALF_UP
    )


def format_etb(value):
    return f"{money(value):,.2f} ETB"


def level_label(level):
    details = LOAN_LEVELS[level]

    return (
        f"{level.replace('_', ' ').title()} | "
        f"{details['amount']:,.0f} ETB | "
        f"{details['days']} days | "
        f"{details['rate'] * 100:.0f}%"
    )


# ==========================================================
# UNIVERSAL LOAN REVISION CALCULATOR
# ==========================================================

def calculate_loan_revision(
    original_loan_date,
    previous_level,
    new_level,
    revision_date=None
):

    if revision_date is None:
        revision_date = date.today()

    if isinstance(original_loan_date, str):
        original_loan_date = datetime.strptime(
            original_loan_date, "%Y-%m-%d"
        ).date()

    if isinstance(revision_date, str):
        revision_date = datetime.strptime(
            revision_date, "%Y-%m-%d"
        ).date()

    if previous_level not in LOAN_LEVELS:
        raise ValueError("Invalid previous loan level.")

    if new_level not in LOAN_LEVELS:
        raise ValueError("Invalid new loan level.")

    if revision_date < original_loan_date:
        raise ValueError(
            "Revision date cannot precede original loan date."
        )

    old = LOAN_LEVELS[previous_level]
    new = LOAN_LEVELS[new_level]

    # Previous loan
    old_principal = Decimal(str(old["amount"]))
    old_rate = Decimal(str(old["rate"]))
    old_days = old["days"]

    old_interest = money(old_principal * old_rate)

    old_net_proceeds = money(
        old_principal - old_interest
    )

    old_due_date = original_loan_date + timedelta(days=old_days)

    # New loan
    new_principal = Decimal(str(new["amount"]))
    new_rate = Decimal(str(new["rate"]))
    new_days = new["days"]

    new_interest = money(new_principal * new_rate)

    # Used and unused days
    days_used = (revision_date - original_loan_date).days

    if days_used >= old_days:
        raise ValueError(
            "The previous loan period has ended. "
            "Please use the normal new-loan process."
        )

    unused_days = old_days - days_used

    # Unused interest credit
    unused_interest_credit = money(
        old_interest
        * Decimal(unused_days)
        / Decimal(old_days)
    )

    earned_old_interest = money(
        old_interest - unused_interest_credit
    )

    # New loan proceeds
    new_interest_after_credit = money(
        max(
            Decimal("0"),
            new_interest - unused_interest_credit
        )
    )

    new_net_proceeds = money(
        new_principal - new_interest + unused_interest_credit
    )

    # Additional cash: confirmed EGSA calculation policy
    additional_cash = money(
        new_net_proceeds - old_net_proceeds
    )

    cash_to_disburse = max(
        Decimal("0"), additional_cash
    )

    cash_to_collect = max(
        Decimal("0"), -additional_cash
    )

    # New due date
    new_due_date = revision_date + timedelta(days=new_days)

    # Revision classification
    if new_principal > old_principal:
        revision_type = "UPGRADE"

    elif new_principal < old_principal:
        revision_type = "DOWNGRADE"

    else:
        revision_type = "SAME LEVEL"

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
# SIDEBAR
# ==========================================================

with st.sidebar:

    st.title("💰 EGSA2025")

    st.caption("Universal Loan Upgrade / Downgrade")

    st.divider()

    st.subheader("Loan Levels")

    for level, details in LOAN_LEVELS.items():

        st.write(
            f"**{level.replace('_', ' ').title()}**"
        )

        st.caption(
            f"{details['amount']:,.0f} ETB | "
            f"{details['days']} days | "
            f"{details['rate'] * 100:.0f}% interest"
        )

    st.divider()

    st.caption("EGSA2025 Loan Management System")


# ==========================================================
# MAIN DASHBOARD
# ==========================================================

st.title("EGSA2025 Loan Upgrade / Downgrade Calculator")

st.write(
    "Calculate the financial difference when a member "
    "changes from one loan level to another."
)

st.info(
    "Enter the original loan date, previous loan level "
    "and new loan level. The revision date is automatically "
    "set to today."
)

st.divider()


# ==========================================================
# INPUT SECTION
# ==========================================================

st.subheader("1. Loan Information")

col1, col2, col3 = st.columns(3)

with col1:

    original_loan_date = st.date_input(
        "Original Loan Date",
        value=date.today(),
        max_value=date.today(),
        format="YYYY-MM-DD"
    )

with col2:

    previous_level = st.selectbox(
        "Previous Loan Level",
        options=list(LOAN_LEVELS.keys()),
        index=0,
        format_func=level_label
    )

with col3:

    new_level = st.selectbox(
        "New Loan Level",
        options=list(LOAN_LEVELS.keys()),
        index=1,
        format_func=level_label
    )


revision_date = date.today()

st.caption(
    f"Revision calculation date: {revision_date.strftime('%d-%b-%Y')}"
)


# ==========================================================
# CALCULATE BUTTON
# ==========================================================

st.divider()

calculate_button = st.button(
    "🧮 Calculate Loan Upgrade / Downgrade",
    type="primary",
    use_container_width=True
)


if calculate_button:

    try:

        result = calculate_loan_revision(
            original_loan_date=original_loan_date,
            previous_level=previous_level,
            new_level=new_level,
            revision_date=revision_date
        )

        st.session_state["loan_revision_result"] = result

    except ValueError as error:

        st.session_state.pop("loan_revision_result", None)

        st.error(str(error))


# ==========================================================
# DISPLAY CALCULATION RESULTS
# ==========================================================

if "loan_revision_result" in st.session_state:

    result = st.session_state["loan_revision_result"]

    st.divider()

    st.subheader("2. Loan Revision Result")

    if result["revision_type"] == "UPGRADE":

        st.success("⬆️ UPGRADE")

    elif result["revision_type"] == "DOWNGRADE":

        st.warning("⬇️ DOWNGRADE")

    else:

        st.info("↔️ SAME LEVEL REVISION")

    # ------------------------------------------------------
    # FINANCIAL SUMMARY
    # ------------------------------------------------------

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Previous Net Proceeds",
        format_etb(result["previous_net_proceeds"])
    )

    col2.metric(
        "New Net Proceeds",
        format_etb(result["new_net_proceeds"])
    )

    col3.metric(
        "Additional Cash",
        format_etb(result["additional_cash"])
    )

    # ------------------------------------------------------
    # CASH RESULT
    # ------------------------------------------------------

    st.divider()

    st.subheader("3. Cash Settlement")

    col1, col2 = st.columns(2)

    col1.metric(
        "Cash to Disburse",
        format_etb(result["cash_to_disburse"])
    )

    col2.metric(
        "Cash to Collect",
        format_etb(result["cash_to_collect"])
    )

    # ------------------------------------------------------
    # PREVIOUS LOAN DETAILS
    # ------------------------------------------------------

    st.divider()

    st.subheader("4. Previous Loan Details")

    old_data = {
        "Description": [
            "Previous Loan Level",
            "Original Loan Date",
            "Previous Principal",
            "Previous Interest",
            "Previous Net Proceeds",
            "Previous Loan Duration",
            "Previous Due Date"
        ],

        "Value": [
            result["previous_level"].replace("_", " ").title(),
            result["original_loan_date"].strftime("%d-%b-%Y"),
            format_etb(result["previous_principal"]),
            format_etb(result["previous_interest"]),
            format_etb(result["previous_net_proceeds"]),
            f"{LOAN_LEVELS[previous_level]['days']} days",
            result["previous_due_date"].strftime("%d-%b-%Y")
        ]
    }

    st.dataframe(
        pd.DataFrame(old_data),
        use_container_width=True,
        hide_index=True
    )

    # ------------------------------------------------------
    # INTEREST CALCULATION
    # ------------------------------------------------------

    st.divider()

    st.subheader("5. Unused Interest Calculation")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Days Used",
        result["days_used"]
    )

    col2.metric(
        "Unused Days",
        result["unused_days"]
    )

    col3.metric(
        "Unused Interest Credit",
        format_etb(result["unused_interest_credit"])
    )

    st.write(
        "Earned Previous Interest:",
        format_etb(result["earned_old_interest"])
    )

    # ------------------------------------------------------
    # NEW LOAN DETAILS
    # ------------------------------------------------------

    st.divider()

    st.subheader("6. New Loan Details")

    new_data = {
        "Description": [
            "New Loan Level",
            "New Principal",
            "New Interest",
            "Unused Interest Credit",
            "New Interest After Credit",
            "New Net Proceeds",
            "New Loan Duration",
            "Revision Date",
            "New Due Date"
        ],

        "Value": [
            result["new_level"].replace("_", " ").title(),
            format_etb(result["new_principal"]),
            format_etb(result["new_interest"]),
            format_etb(result["unused_interest_credit"]),
            format_etb(result["new_interest_after_credit"]),
            format_etb(result["new_net_proceeds"]),
            f"{LOAN_LEVELS[new_level]['days']} days",
            result["revision_date"].strftime("%d-%b-%Y"),
            result["new_due_date"].strftime("%d-%b-%Y")
        ]
    }

    st.dataframe(
        pd.DataFrame(new_data),
        use_container_width=True,
        hide_index=True
    )

    # ------------------------------------------------------
    # FORMULA
    # ------------------------------------------------------

    st.divider()

    st.subheader("7. Calculation Explanation")

    st.write(
        "Additional Cash = New Net Proceeds - Previous Net Proceeds"
    )

    st.code(
        f"{format_etb(result['new_net_proceeds'])} "
        f"- {format_etb(result['previous_net_proceeds'])} "
        f"= {format_etb(result['additional_cash'])}"
    )

    if result["additional_cash"] > 0:

        st.success(
            f"Additional amount payable to the member: "
            f"{format_etb(result['cash_to_disburse'])}"
        )

    elif result["additional_cash"] < 0:

        st.warning(
            f"Amount to collect from the member: "
            f"{format_etb(result['cash_to_collect'])}"
        )

    else:

        st.info("No additional cash is required.")

    # ------------------------------------------------------
    # EXPORT RESULT
    # ------------------------------------------------------

    st.divider()

    st.subheader("8. Export Calculation")

    export_data = {
        key: str(value)
        for key, value in result.items()
    }

    export_df = pd.DataFrame(
        list(export_data.items()),
        columns=["Description", "Value"]
    )

    csv_data = export_df.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="📥 Download Loan Revision Report",
        data=csv_data,
        file_name=(
            f"EGSA2025_Loan_Revision_"
            f"{result['revision_date']}.csv"
        ),
        mime="text/csv",
        use_container_width=True
    )

    st.caption(
        "Calculation preview only. No database records, "
        "loan balances, or member payments are changed."
    )


# ==========================================================
# FOOTER
# ==========================================================

st.divider()

st.caption(
    "EGSA2025 | Universal Loan Upgrade / Downgrade System"
)
