import pandas as pd
from .models import Customer, Loan

def load_initial_data():
    customers = pd.read_excel("customer_data.xlsx")
    loans = pd.read_excel("loan_data.xlsx")

    for _, row in customers.iterrows():
        Customer.objects.create(
            first_name=row['first_name'],
            last_name=row['last_name'],
            phone_number=row['phone_number'],
            monthly_income=row['monthly_salary'],
            approved_limit=row['approved_limit'],
            current_debt=row['current_debt'],
            age=30
        )
