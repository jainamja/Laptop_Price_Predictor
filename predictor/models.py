from django.db import models
from django.utils import timezone
from django.contrib.auth.models import User

class PredictionHistory(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    brand = models.CharField(max_length=50)
    processor = models.CharField(max_length=100)
    ram = models.IntegerField(help_text="RAM in GB")
    storage = models.IntegerField(help_text="Storage in GB")
    gpu = models.CharField(max_length=100)
    operating_system = models.CharField(max_length=50)
    predicted_price = models.DecimalField(max_digits=12, decimal_places=2)
    prediction_date = models.DateTimeField(default=timezone.now)
    
    # Store complete JSON of the specs if needed for advanced details
    details = models.JSONField(null=True, blank=True)

    class Meta:
        verbose_name_plural = "Prediction Histories"
        ordering = ['-prediction_date']

    def __str__(self):
        return f"{self.brand} {self.processor} - ₹{self.predicted_price}"
