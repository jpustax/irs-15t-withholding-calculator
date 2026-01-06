import streamlit as st

# ======================
# IRS 15-T (2024) Percentage Method
# Annual Basis
# ======================

def percentage_method_tax_annual(annual_wages, filing_status):

    if filing_status == "Single":
        brackets = [
            (0, 0),
            (11000, 1100),
            (44725, 5147),
            (95375, 16290),
            (182100, 37104),
            (231250, 52832),
            (578125, 174238)
        ]
        rates = [0.10, 0.12, 0.22, 0.24, 0.32, 0.35, 0.37]

    elif filing_status == "Married filing jointly":
        brackets = [
            (0, 0),
            (22000, 2200),
            (89450, 10294),
            (190750, 32580),
            (364200, 74208),
            (462500, 105664),
            (693750, 186601)
        ]
        rates = [0.10, 0.12, 0.22, 0.24, 0.32, 0.35, 0.37]

    else:  # Head of Household
        brackets = [
            (0, 0),
            (15700, 1570),
            (59850, 6868),
            (95350, 14678),
            (182100, 35498),
            (231250, 51226),
            (578100, 172623.50)
        ]
        rates = [0.10, 0.12, 0.22, 0.24, 0.32, 0.35, 0.37]

    for i in range(len(brackets) - 1, -1, -1):
        limit, base_tax = brackets[i]
        if annual_wages > limit:
            return base_tax + (annual_wages - limit) * rates[i]

    return 0


def calculate_annual_withholding(
    annual_salary,
    filing_status,
    step3_credit,
    step4a_other_income,
    step4b_deductions
):
    # ======================
    # 과세소득 계산
    # ======================
    taxable_income = (
        annual_salary
        + step4a_other_income
        - step4b_deductions
    )
    taxable_income = max(0, taxable_income)

    # ======================
    # 연방 연간 원천징수
    # ======================
    federal_tax = percentage_method_tax_annual(
        taxable_income,
        filing_status
    )

    # ======================
    # W-4 Step 3 credit
    # ======================
    federal_tax = max(0, federal_tax - step3_credit)

    # ======================
    # FICA (연봉 기준)
    # ======================
    social_security = min(annual_salary, 168600) * 0.062
    medicare = annual_salary * 0.0145

    total_tax = federal_tax + social_security + medicare
    net_income = annual_salary - total_tax

    effective_rate = (
        total_tax / annual_salary * 100
        if annual_salary > 0 else 0
    )

    return (
        federal_tax,
        social_security,
        medicare,
        total_tax,
        net_income,
        effective_rate
    )


# ======================
# Streamlit UI
# ======================

st.title("IRS 15-T 기반 연봉 원천징수 계산기 (2024)")

annual_salary = st.number_input(
    "연봉 입력 ($)",
    min_value=0.0,
    step=1000.0
)

filing_status = st.selectbox(
    "W-4 Step 1 Filing Status",
    ["Single", "Married filing jointly", "Head of Household"]
)

step3_credit = st.number_input(
    "W-4 Step 3 Dependents Credit (연간)",
    min_value=0.0,
    step=500.0
)

step4a_other_income = st.number_input(
    "W-4 Step 4a Other income (연간)",
    min_value=0.0,
    step=1000.0
)

step4b_deductions = st.number_input(
    "W-4 Step 4b Deductions (연간)",
    min_value=0.0,
    step=1000.0
)

if st.button("Calculate"):
    federal, ss, medicare, total, net, rate = calculate_annual_withholding(
        annual_salary,
        filing_status,
        step3_credit,
        step4a_other_income,
        step4b_deductions
    )

    st.subheader("연봉 기준 원천징수 결과")
    st.write(f"연방 소득세: ${federal:,.2f}")
    st.write(f"사회보장세: ${ss:,.2f}")
    st.write(f"메디케어세: ${medicare:,.2f}")
    st.write(f"총 세금: ${total:,.2f}")
    st.write(f"실수령 연봉: ${net:,.2f}")
    st.write(f"실효 원천징수율: {rate:.2f}%")

    st.caption(
        "IRS Publication 15-T (2024) Percentage Method, 연봉 기준"
    )
