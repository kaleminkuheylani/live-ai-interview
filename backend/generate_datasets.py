import pandas as pd
import numpy as np
import os

shared_dir = os.path.abspath(os.path.join(os.getcwd(), "..", "shared"))
os.makedirs(shared_dir, exist_ok=True)

def save_csv(filename, data):
    pd.DataFrame(data).to_csv(os.path.join(shared_dir, filename), index=False)
    print(f"Saved {filename} to {shared_dir}")

# 1. ecommerce_data.csv
save_csv("ecommerce_data.csv", {
    'OrderID': range(1, 101), 
    'Product': np.random.choice(['Laptop', 'Phone', 'Tablet'], 100), 
    'Sales': np.random.randint(100, 2000, 100), 
    'Category': np.random.choice(['Electronics', 'Office', 'Home'], 100)
})

# 2. customer_behavior.csv
save_csv("customer_behavior.csv", {
    'Name': [f'User_{i}' for i in range(100)], 
    'Age': np.random.randint(18, 70, 100), 
    'SpendingScore': np.random.randint(1, 100, 100), 
    'City': np.random.choice(['İstanbul', 'Ankara', 'İzmir'], 100)
})

# 3. sensor_readings.csv
save_csv("sensor_readings.csv", {
    'timestamp': pd.date_range('2024-01-01', periods=100, freq='h'), 
    'sensor_id': np.random.randint(1, 5, 100), 
    'temp_c': np.random.uniform(20, 35, 100)
})

# 4. marketing_campaign.csv
save_csv("marketing_campaign.csv", {
    'Campaign': np.random.choice(['Social', 'Email', 'TV'], 100), 
    'Spend': np.random.randint(1000, 5000, 100), 
    'Revenue': np.random.randint(800, 8000, 100)
})

# 5. sales_data.csv
save_csv("sales_data.csv", {
    'Date': pd.date_range('2024-01-01', periods=100), 
    'City': np.random.choice(['İstanbul', 'Bursa', 'İzmir', 'Antalya'], 100), 
    'Category': np.random.choice(['Kitap', 'Kırtasiye', 'Elektronik'], 100), 
    'Product': [f'Smart_{i}' if i%3==0 else f'Prod_{i}' for i in range(100)], 
    'Sales': np.random.randint(50, 500, 100)
})

# 6. dirty_data.csv
save_csv("dirty_data.csv", {
    'ID': range(100), 
    'Val': [np.nan if i%10==0 else i for i in range(100)], 
    'Cat': ['A' if i%2==0 else 'A' for i in range(100)], 
    'Price': [f"{i}.5" for i in range(100)]
})

# 7. orders.csv & customers.csv
save_csv("orders.csv", {
    'customer_id': np.random.randint(1, 20, 100), 
    'order_id': range(100), 
    'amount': np.random.randint(10, 1000, 100)
})
save_csv("customers.csv", {
    'customer_id': range(1, 25), 
    'name': [f'User_{i}' for i in range(1, 25)]
})

# 8. stock_prices.csv
save_csv("stock_prices.csv", {
    'Date': pd.date_range('2023-01-01', periods=365), 
    'Close': np.cumsum(np.random.randn(365)) + 100
})

# 9. exam_scores.csv
save_csv("exam_scores.csv", {
    'Student': [f'S_{i}' for i in range(100)], 
    'Score': np.random.normal(70, 15, 100).clip(0, 100), 
    'Class': np.random.choice(['A', 'B', 'C'], 100)
})

# 10. house_pricing.csv
save_csv("house_pricing.csv", {
    'SqFt': np.random.randint(50, 300, 100), 
    'Price': np.random.randint(100000, 900000, 100), 
    'Rooms': np.random.randint(1, 6, 100)
})

# 11. survey_results.csv
save_csv("survey_results.csv", {
    'Level': np.random.choice(['High', 'Mid', 'Low'], 100), 
    'Income': np.random.randint(2000, 10000, 100), 
    'City': np.random.choice(['A', 'B'], 100), 
    'Choice': np.random.choice(['X', 'Y', 'Z'], 100)
})
