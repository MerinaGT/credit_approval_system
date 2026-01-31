from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import Customer, Loan
from datetime import date
import math


def calculate_emi(P, R, N):
    R = R / (12 * 100)
    emi = P * R * ((1 + R) ** N) / (((1 + R) ** N) - 1)
    return round(emi, 2)


# ---------------- ELIGIBILITY CORE LOGIC ----------------
def eligibility_logic(data):
    customer = Customer.objects.get(id=data['customer_id'])

    loan_amount = data['loan_amount']
    interest_rate = data['interest_rate']
    tenure = data['tenure']

    emi = calculate_emi(loan_amount, interest_rate, tenure)
    # Total EMIs of existing loans
    existing_loans = Loan.objects.filter(customer=customer)
    current_emi_total = sum(loan.monthly_installment for loan in existing_loans)
    # New total EMI if this loan is added
    total_emi = current_emi_total + emi

    # Rule: Total EMI should not exceed 50% of monthly income
    if total_emi > (0.5 * customer.monthly_income):
        approval = False
    else:
        approval = True

    return {
        "approval": approval,
        "corrected_interest_rate": interest_rate,
        "monthly_installment": emi
    }


# ---------------- REGISTER CUSTOMER ----------------
@api_view(['POST'])
def register(request):
    data = request.data
    approved_limit = round((36 * data['monthly_income']) / 100000) * 100000

    customer = Customer.objects.create(
        first_name=data['first_name'],
        last_name=data['last_name'],
        age=data['age'],
        phone_number=data['phone_number'],
        monthly_income=data['monthly_income'],
        approved_limit=approved_limit
    )

    return Response({
        "customer_id": customer.id,
        "name": customer.first_name + " " + customer.last_name,
        "approved_limit": approved_limit
    })


# ---------------- CHECK ELIGIBILITY ----------------
@api_view(['POST'])
def check_eligibility(request):
    result = eligibility_logic(request.data)
    return Response(result)


# ---------------- CREATE LOAN ----------------
@api_view(['POST'])
def create_loan(request):
    data = request.data

    result = eligibility_logic(data)

    if not result['approval']:
        return Response({
            "loan_id": None,
            "customer_id": data['customer_id'],
            "loan_approved": False,
            "message": "Loan not approved based on eligibility"
        })

    customer = Customer.objects.get(id=data['customer_id'])

    loan = Loan.objects.create(
        customer=customer,
        loan_amount=data['loan_amount'],
        tenure=data['tenure'],
        interest_rate=result['corrected_interest_rate'],
        monthly_installment=result['monthly_installment'],
        emis_paid_on_time=0,
        start_date=date.today(),
        end_date=date.today(),
        loan_approved=True
    )

    return Response({
        "loan_id": loan.id,
        "customer_id": customer.id,
        "loan_approved": True,
        "monthly_installment": loan.monthly_installment
    })


# ---------------- VIEW ALL LOANS OF CUSTOMER ----------------
@api_view(['GET'])
def view_loans(request, customer_id):
    loans = Loan.objects.filter(customer_id=customer_id)

    data = []
    for loan in loans:
        data.append({
            "loan_id": loan.id,
            "loan_amount": loan.loan_amount,
            "monthly_installment": loan.monthly_installment,
            "interest_rate": loan.interest_rate,
            "loan_approved": loan.loan_approved
        })

    return Response(data)


# ---------------- VIEW SINGLE LOAN ----------------
@api_view(['GET'])
def view_loan(request, loan_id):
    loan = Loan.objects.get(id=loan_id)

    return Response({
        "loan_id": loan.id,
        "customer_id": loan.customer.id,
        "loan_amount": loan.loan_amount,
        "interest_rate": loan.interest_rate,
        "monthly_installment": loan.monthly_installment,
        "tenure": loan.tenure,
        "loan_approved": loan.loan_approved
    })
