import pandas as pd
import random
from datetime import datetime, timedelta

# Categories and realistic descriptions
transactions = [
    # Food
    ("Starbucks Coffee", -5.25),
    ("Dominos Pizza", -12.40),
    ("Subway Sandwich", -8.15),
    ("KFC Lunch", -10.30),
    ("Local Diner Breakfast", -6.50),

    # Groceries
    ("Walmart Supermarket", -85.90),
    ("Costco Grocery", -110.45),
    ("FreshMart Vegetables", -42.10),
    ("Daily Needs Store", -25.00),
    ("Aldi Grocery", -60.00),

    # Transport
    ("Uber Trip", -14.75),
    ("Metro Train Ticket", -3.50),
    ("Bus Ride", -2.80),
    ("Petrol Station", -45.00),
    ("Lyft Ride", -12.25),

    # Entertainment
    ("Netflix Subscription", -12.99),
    ("Spotify Premium", -7.99),
    ("Movie Theatre Tickets", -22.50),
    ("Concert Entry", -55.00),
    ("Gaming Store Purchase", -40.00),

    # Shopping
    ("Amazon Marketplace", -65.80),
    ("Flipkart Purchase", -48.30),
    ("Zara Fashion Store", -95.00),
    ("Apple Store", -250.00),
    ("Local Electronics Shop", -130.00),

    # Bills
    ("Electricity Bill", -70.50),
    ("Internet Bill", -45.99),
    ("Water Bill", -28.75),
    ("Mobile Recharge", -20.00),
    ("Rent Payment", -800.00),

    # Income
    ("Salary", 3000.00),
    ("Freelance Project", 500.00),
    ("Bonus", 350.00),
    ("Stock Dividend", 120.00),
    ("Refund", 50.00)
]

# Randomly assign dates in last 60 days
start_date = datetime.now() - timedelta(days=60)
rows = []
for i in range(60):
    date = start_date + timedelta(days=i)
    for _ in range(random.randint(1, 3)):  # 1–3 transactions per day
        desc, amt = random.choice(transactions)
        # Add some small noise to make amounts realistic
        amt = round(amt + random.uniform(-5, 5), 2)
        rows.append((date.strftime("%Y-%m-%d"), desc, amt))

# Create DataFrame
df = pd.DataFrame(rows, columns=["date", "description", "amount"])
df.to_csv("transactions.csv", index=False)
print("✅ Created transactions.csv with", len(df), "rows of sample data.")
