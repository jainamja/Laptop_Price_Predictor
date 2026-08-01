from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.http import JsonResponse
from .models import PredictionHistory
import pandas as pd
import joblib
import os
import json
from .digital_twin_logic import DigitalTwinSimulator

# Pre-load the model pipeline at startup to improve performance
MODEL_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'ml', 'model.pkl')
try:
    if os.path.exists(MODEL_PATH):
        model_pipeline = joblib.load(MODEL_PATH)
    else:
        model_pipeline = None
except Exception as e:
    print(f"Error loading model: {e}")
    model_pipeline = None

def home(request):
    return render(request, 'predictor/home.html')

def predict(request):
    if request.method == 'POST':
        try:
            # Extract form data
            brand = request.POST.get('brand')
            model_name = request.POST.get('model', 'Unknown')
            proc_brand = request.POST.get('processor_brand')
            proc_name = request.POST.get('processor_name')
            proc_gen = int(request.POST.get('processor_generation', 0))
            proc_speed = float(request.POST.get('processor_speed', 0))
            ram = int(request.POST.get('ram', 0))
            ram_type = request.POST.get('ram_type')
            storage_type = request.POST.get('storage_type')
            storage = int(request.POST.get('storage_capacity', 0))
            gpu = request.POST.get('gpu')
            os_val = request.POST.get('operating_system')
            display_size = float(request.POST.get('display_size', 0))
            resolution = request.POST.get('resolution', '1920x1080')
            refresh_rate = int(request.POST.get('refresh_rate', 60))
            ips = request.POST.get('ips_display')
            touch = request.POST.get('touchscreen')
            weight = float(request.POST.get('weight', 0))
            battery = float(request.POST.get('battery_capacity', 50))
            
            # Prepare data for model
            input_data = pd.DataFrame([{
                'Brand': brand,
                'Model': model_name,
                'Processor Brand': proc_brand,
                'Processor Name': proc_name,
                'Processor Generation': proc_gen,
                'Processor Speed': proc_speed,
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
                'Battery Capacity': battery
            }])
            
            predicted_price = 0
            
            if model_pipeline:
                # Predict
                predicted_price = float(model_pipeline.predict(input_data)[0])
                predicted_price = round(predicted_price, 2)
            else:
                # Fallback if model not trained yet
                predicted_price = 50000.00
                messages.warning(request, "Model not found. Showing fallback estimate.")
                
            # Save to DB
            history = PredictionHistory.objects.create(
                user=request.user if request.user.is_authenticated else None,
                brand=brand,
                processor=f"{proc_brand} {proc_name} Gen {proc_gen}",
                ram=ram,
                storage=storage,
                gpu=gpu,
                operating_system=os_val,
                predicted_price=predicted_price,
                details=input_data.to_dict(orient='records')[0]
            )
            
            # Formulate explanation based on key specs
            reasons = []
            if ram >= 16: reasons.append("High RAM capacity increases value.")
            if 'i7' in proc_name or 'i9' in proc_name or 'M' in proc_name or 'Ryzen 7' in proc_name or 'Ryzen 9' in proc_name:
                reasons.append("Premium processor adds significant cost.")
            if gpu in ['NVIDIA', 'Apple']: reasons.append("Dedicated/Premium GPU increases price.")
            if brand in ['Apple', 'Alienware']: reasons.append("Premium brand markup applies.")
            
            # Similar Laptops Logic
            similar_laptops = []
            try:
                data_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'dataset', 'laptops.csv')
                if os.path.exists(data_path):
                    df = pd.read_csv(data_path)
                    
                    # Filter by same brand or fallback to all
                    df_filtered = df[df['Brand'] == brand]
                    if len(df_filtered) < 3:
                        df_filtered = df # Not enough of same brand, use all
                        
                    # Calculate price difference
                    df_filtered = df_filtered.copy()
                    df_filtered['Price_Diff'] = abs(df_filtered['Price'] - predicted_price)
                    
                    # Get top 3 closest in price
                    top_similar = df_filtered.sort_values('Price_Diff').head(3)
                    
                    for _, row in top_similar.iterrows():
                        similar_laptops.append({
                            'brand': row['Brand'],
                            'model': row['Model'],
                            'processor': f"{row['Processor Brand']} {row['Processor Name']}",
                            'ram': row['RAM'],
                            'storage': row['Storage Capacity'],
                            'price': row['Price']
                        })
            except Exception as sim_err:
                print(f"Error finding similar laptops: {sim_err}")

            context = {
                'price': predicted_price,
                'formatted_price': f"₹{int(predicted_price):,}",
                'reasons': reasons,
                'specs': history,
                'similar_laptops': similar_laptops
            }
            
            return render(request, 'predictor/result.html', context)
            
        except Exception as e:
            messages.error(request, f"Error processing prediction: {str(e)}")
            return redirect('predict')
            
    return render(request, 'predictor/predict.html')

def history(request):
    if request.user.is_authenticated:
        predictions = PredictionHistory.objects.filter(user=request.user)
    else:
        # For demo purposes, just show all if not authenticated, or require login
        predictions = PredictionHistory.objects.all()[:50]
        
    return render(request, 'predictor/history.html', {'predictions': predictions})

def delete_history(request, pk):
    if request.method == 'POST':
        obj = get_object_or_404(PredictionHistory, pk=pk)
        if request.user.is_authenticated and obj.user == request.user:
            obj.delete()
            messages.success(request, "Prediction record deleted.")
        elif not request.user.is_authenticated:
            obj.delete() # allow demo users to delete
            messages.success(request, "Prediction record deleted.")
    return redirect('history')

def analytics(request):
    try:
        data_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'dataset', 'laptops.csv')
        df = pd.read_csv(data_path)
        
        # Brand Frequency
        brand_counts = df['Brand'].value_counts().to_dict()
        
        # Average Price by Brand
        avg_price = df.groupby('Brand')['Price'].mean().round(2).to_dict()
        
        # RAM vs Price
        ram_price = df.groupby('RAM')['Price'].mean().round(2).to_dict()
        
        context = {
            'brands': list(brand_counts.keys()),
            'brand_counts': list(brand_counts.values()),
            'avg_prices': [avg_price.get(b, 0) for b in brand_counts.keys()],
            'rams': list(ram_price.keys()),
            'ram_prices': list(ram_price.values())
        }
    except Exception as e:
        context = {
            'brands': ['Dell', 'HP', 'Lenovo', 'Apple'],
            'brand_counts': [150, 120, 110, 80],
            'avg_prices': [60000, 55000, 58000, 120000],
            'rams': [4, 8, 16, 32],
            'ram_prices': [30000, 50000, 80000, 150000]
        }
        
    return render(request, 'predictor/analytics.html', context)

def about(request):
    return render(request, 'predictor/about.html')

# API Endpoint
def api_predict(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            # Create DataFrame
            df = pd.DataFrame([data])
            if model_pipeline:
                price = float(model_pipeline.predict(df)[0])
                return JsonResponse({'status': 'success', 'predicted_price': round(price, 2)})
            return JsonResponse({'status': 'error', 'message': 'Model not loaded'}, status=503)
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)}, status=500)
    return JsonResponse({'status': 'error', 'message': 'Method not allowed'}, status=405)

def digital_twin(request):
    return render(request, 'predictor/digital_twin.html')

def api_digital_twin_simulate(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            simulator = DigitalTwinSimulator(data)
            results = simulator.generate_all()
            return JsonResponse({'status': 'success', 'data': results})
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)}, status=500)
    return JsonResponse({'status': 'error', 'message': 'Method not allowed'}, status=405)
