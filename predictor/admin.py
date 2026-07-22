from django.contrib import admin
from .models import PredictionHistory

@admin.register(PredictionHistory)
class PredictionHistoryAdmin(admin.ModelAdmin):
    list_display = ('brand', 'processor', 'ram', 'storage', 'predicted_price', 'prediction_date', 'user')
    list_filter = ('brand', 'prediction_date', 'operating_system')
    search_fields = ('brand', 'processor', 'gpu')
    ordering = ('-prediction_date',)
