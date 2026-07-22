import pandas as pd
import numpy as np
import random
import os

def generate_dataset(num_samples=1500):
    brands = ['Dell', 'HP', 'Lenovo', 'Asus', 'Acer', 'Apple', 'MSI']
    models_dict = {
        'Dell': ['Inspiron', 'XPS', 'Alienware', 'Vostro', 'Latitude'],
        'HP': ['Pavilion', 'Envy', 'Spectre', 'Omen', 'ProBook'],
        'Lenovo': ['IdeaPad', 'ThinkPad', 'Legion', 'Yoga'],
        'Asus': ['ZenBook', 'VivoBook', 'ROG', 'TUF'],
        'Acer': ['Swift', 'Aspire', 'Predator', 'Nitro'],
        'Apple': ['MacBook Air', 'MacBook Pro'],
        'MSI': ['Prestige', 'Modern', 'Stealth', 'Raider']
    }
    
    processor_brands = ['Intel', 'AMD', 'Apple']
    processor_names_dict = {
        'Intel': ['Core i3', 'Core i5', 'Core i7', 'Core i9', 'Celeron', 'Pentium'],
        'AMD': ['Ryzen 3', 'Ryzen 5', 'Ryzen 7', 'Ryzen 9', 'Athlon'],
        'Apple': ['M1', 'M2', 'M3', 'M1 Pro', 'M2 Pro', 'M3 Max']
    }
    
    ram_options = [4, 8, 16, 32, 64]
    ram_types = ['DDR4', 'DDR5', 'LPDDR4X', 'LPDDR5', 'Unified']
    storage_types = ['SSD', 'HDD']
    storage_capacity = [256, 512, 1024, 2048]
    gpu_brands = ['Intel', 'NVIDIA', 'AMD', 'Apple']
    os_options = ['Windows 11 Home', 'Windows 11 Pro', 'macOS', 'DOS', 'Ubuntu']
    resolutions = ['1920x1080', '2560x1440', '2560x1600', '3024x1964', '3840x2160']
    
    data = []
    
    for _ in range(num_samples):
        brand = random.choice(brands)
        model = random.choice(models_dict[brand])
        
        if brand == 'Apple':
            proc_brand = 'Apple'
            proc_name = random.choice(processor_names_dict['Apple'])
            os_val = 'macOS'
            gpu = 'Apple'
            ram_type = 'Unified'
        else:
            proc_brand = random.choice(['Intel', 'AMD'])
            proc_name = random.choice(processor_names_dict[proc_brand])
            os_val = random.choice([o for o in os_options if o != 'macOS'])
            gpu = random.choice(['Intel', 'NVIDIA', 'AMD'])
            ram_type = random.choice(['DDR4', 'DDR5', 'LPDDR4X', 'LPDDR5'])
            
        gen = random.randint(10, 14) if proc_brand == 'Intel' else random.randint(3, 7)
        if proc_brand == 'Apple':
            gen = int(proc_name.replace('M', '').split()[0]) if 'M' in proc_name else 1
            
        speed = round(random.uniform(1.1, 4.5), 1)
        ram = random.choice(ram_options)
        storage_type = random.choice(storage_types) if brand != 'Apple' else 'SSD'
        storage = random.choice(storage_capacity)
        display_size = random.choice([13.3, 14.0, 15.6, 16.0, 17.3])
        resolution = random.choice(resolutions)
        refresh_rate = random.choice([60, 90, 120, 144, 165, 240])
        ips = random.choice(['Yes', 'No'])
        touch = random.choice(['Yes', 'No'])
        weight = round(random.uniform(1.1, 2.8), 2)
        battery = random.randint(40, 99)
        
        # Determine base price based on specs
        base_price = 20000
        
        # Processor impact
        if 'i5' in proc_name or 'Ryzen 5' in proc_name: base_price += 15000
        elif 'i7' in proc_name or 'Ryzen 7' in proc_name: base_price += 30000
        elif 'i9' in proc_name or 'Ryzen 9' in proc_name: base_price += 50000
        elif 'M' in proc_name: base_price += 40000
        
        # RAM impact
        base_price += (ram * 1200)
        
        # Storage impact
        base_price += (storage * 15)
        if storage_type == 'SSD': base_price += 5000
        
        # Brand impact
        if brand == 'Apple': base_price += 25000
        elif brand in ['Alienware', 'ROG', 'Predator']: base_price += 30000
        
        # GPU impact
        if gpu == 'NVIDIA': base_price += 20000
        
        # Other factors
        if touch == 'Yes': base_price += 5000
        if refresh_rate > 60: base_price += (refresh_rate - 60) * 100
        
        # Random noise
        price = base_price + random.randint(-5000, 10000)
        
        # Add some missing values for realistic cleaning
        if random.random() < 0.05:
            battery = np.nan
        if random.random() < 0.02:
            weight = np.nan
            
        data.append({
            'Brand': brand,
            'Model': model,
            'Processor Brand': proc_brand,
            'Processor Name': proc_name,
            'Processor Generation': gen,
            'Processor Speed': speed,
            'RAM': ram,
            'RAM Type': ram_type,
            'Storage Type': storage_type,
            'Storage Capacity': storage,
            'GPU': gpu,
            'Operating System': os_val,
            'Display Size': display_size,
            'Resolution': resolution,
            'Refresh Rate': refresh_rate,
            'IPS Display': ips,
            'Touchscreen': touch,
            'Weight': weight,
            'Battery Capacity': battery,
            'Price': price
        })
        
    df = pd.DataFrame(data)
    
    # Save to CSV
    os.makedirs('../dataset', exist_ok=True)
    df.to_csv('../dataset/laptops.csv', index=False)
    print(f"Dataset generated with {len(df)} rows.")
    return df

if __name__ == "__main__":
    generate_dataset()
