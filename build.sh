#!/usr/bin/env bash
# exit on error
set -o errexit

pip install -r requirements.txt

# Generate the dataset and train the model dynamically during deployment
cd ml
python dataset_generator.py
python train_model.py
cd ..

python manage.py collectstatic --no-input
python manage.py migrate
