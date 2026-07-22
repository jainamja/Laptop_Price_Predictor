import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LinearRegression
from sklearn.tree import DecisionTreeRegressor
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
import joblib
import os
import sys

def train_and_evaluate():
    data_path = '../dataset/laptops.csv'
    if not os.path.exists(data_path):
        print(f"Error: Dataset not found at {data_path}")
        sys.exit(1)
        
    print("Loading dataset...")
    df = pd.read_csv(data_path)
    
    # Basic EDA & Cleaning
    print("Initial Data Shape:", df.shape)
    
    # Handle missing values
    # For numerical columns, fill with median
    num_cols = df.select_dtypes(include=np.number).columns
    for col in num_cols:
        if df[col].isnull().sum() > 0:
            df[col] = df[col].fillna(df[col].median())
            
    # For categorical columns, fill with mode
    cat_cols = df.select_dtypes(include=['object']).columns
    for col in cat_cols:
        if df[col].isnull().sum() > 0:
            df[col] = df[col].fillna(df[col].mode()[0])
            
    # Remove duplicates
    df = df.drop_duplicates()
    print("Data Shape after cleaning:", df.shape)
    
    # Separate Features and Target
    X = df.drop(columns=['Price'])
    y = df['Price']
    
    # Preprocessing pipelines
    categorical_features = ['Brand', 'Model', 'Processor Brand', 'Processor Name', 
                           'RAM Type', 'Storage Type', 'GPU', 'Operating System', 
                           'IPS Display', 'Touchscreen']
                           
    numerical_features = ['Processor Generation', 'Processor Speed', 'RAM', 
                         'Storage Capacity', 'Display Size', 'Refresh Rate', 
                         'Weight', 'Battery Capacity']
                         
    # Using OneHotEncoder for categorical and StandardScaler for numerical
    preprocessor = ColumnTransformer(
        transformers=[
            ('num', StandardScaler(), numerical_features),
            ('cat', OneHotEncoder(handle_unknown='ignore', sparse_output=False), categorical_features)
        ])
        
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    # Define models
    models = {
        'Linear Regression': LinearRegression(),
        'Decision Tree': DecisionTreeRegressor(random_state=42),
        'Random Forest': RandomForestRegressor(n_estimators=100, random_state=42),
        'Gradient Boosting': GradientBoostingRegressor(n_estimators=100, random_state=42)
    }
    
    # Also add XGBoost if available
    try:
        from xgboost import XGBRegressor
        models['XGBoost'] = XGBRegressor(n_estimators=100, random_state=42)
    except ImportError:
        pass
        
    best_model_name = ""
    best_r2 = -float('inf')
    best_pipeline = None
    
    results = []
    
    print("\nTraining models...")
    for name, model in models.items():
        pipeline = Pipeline(steps=[('preprocessor', preprocessor),
                                  ('model', model)])
        
        # Train
        pipeline.fit(X_train, y_train)
        
        # Predict
        y_pred = pipeline.predict(X_test)
        
        # Evaluate
        mae = mean_absolute_error(y_test, y_pred)
        rmse = np.sqrt(mean_squared_error(y_test, y_pred))
        r2 = r2_score(y_test, y_pred)
        
        results.append({
            'Model': name,
            'MAE': mae,
            'RMSE': rmse,
            'R2': r2
        })
        
        print(f"{name} - R2 Score: {r2:.4f}, MAE: {mae:.2f}")
        
        if r2 > best_r2:
            best_r2 = r2
            best_model_name = name
            best_pipeline = pipeline
            
    print(f"\nBest Model: {best_model_name} with R2 Score: {best_r2:.4f}")
    
    # Save the best model
    # We save the pipeline which contains both the preprocessor and the trained model
    os.makedirs('.', exist_ok=True)
    joblib.dump(best_pipeline, 'model.pkl')
    print("Model saved to ml/model.pkl")

if __name__ == "__main__":
    train_and_evaluate()
