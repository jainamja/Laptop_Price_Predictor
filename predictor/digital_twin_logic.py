import datetime

class DigitalTwinSimulator:
    def __init__(self, data):
        self.brand = data.get('brand', 'Unknown')
        self.model_name = data.get('model', 'Unknown')
        self.processor = data.get('processor', 'Unknown')
        self.gpu = data.get('gpu', 'Integrated')
        self.ram = int(data.get('ram', 8))
        self.storage_type = data.get('storage_type', 'SSD')
        self.storage_capacity = int(data.get('storage_capacity', 512))
        self.display_size = float(data.get('display_size', 15.6))
        self.battery_capacity = float(data.get('battery_capacity', 50.0))
        self.year_of_release = int(data.get('year_of_release', datetime.datetime.now().year))
        self.os_val = data.get('operating_system', 'Windows')
        self.usage_type = data.get('usage_type', 'Office Work')
        self.daily_hours = float(data.get('daily_hours', 5.0))
        
        self.current_year = datetime.datetime.now().year
        self.age = max(0, self.current_year - self.year_of_release)
        
        self._calculate_base_metrics()
        
    def _calculate_base_metrics(self):
        cpu = self.processor.lower()
        if 'i9' in cpu or 'ryzen 9' in cpu or 'm2 max' in cpu or 'm3' in cpu: self.cpu_score = 95
        elif 'i7' in cpu or 'ryzen 7' in cpu or 'm1 pro' in cpu or 'm2 pro' in cpu: self.cpu_score = 85
        elif 'i5' in cpu or 'ryzen 5' in cpu or 'm1' in cpu or 'm2' in cpu: self.cpu_score = 70
        elif 'i3' in cpu or 'ryzen 3' in cpu: self.cpu_score = 50
        else: self.cpu_score = 40
        
        gpu = self.gpu.lower()
        if 'rtx 4090' in gpu or 'rtx 4080' in gpu: self.gpu_score = 98
        elif 'rtx 4070' in gpu or 'rtx 3080' in gpu: self.gpu_score = 88
        elif 'rtx 3060' in gpu or 'rtx 4060' in gpu or 'rx 6700' in gpu: self.gpu_score = 75
        elif 'rtx 3050' in gpu or 'gtx 1660' in gpu: self.gpu_score = 60
        elif 'integrated' not in gpu and gpu != 'none': self.gpu_score = 50
        else: self.gpu_score = 30
        
        if self.ram >= 32: self.ram_score = 95
        elif self.ram >= 16: self.ram_score = 80
        elif self.ram >= 8: self.ram_score = 55
        else: self.ram_score = 30
        
        self.base_power = (self.cpu_score * 0.4) + (self.gpu_score * 0.3) + (self.ram_score * 0.3)
        
    def get_future_performance(self):
        degradation_rate = 0.03
        if self.usage_type in ['Gaming', 'AI/ML', 'Video Editing']:
            degradation_rate += 0.02
        if self.daily_hours > 8:
            degradation_rate += 0.015
            
        if self.age > 3:
            degradation_rate += 0.02
            
        perf_data = []
        labels = ['Current', '1 Year', '2 Years', '3 Years', '5 Years']
        years = [0, 1, 2, 3, 5]
        
        current_perf = min(100, self.base_power + 5)
        
        for y in years:
            val = current_perf * ((1 - degradation_rate) ** y)
            perf_data.append(int(val))
            
        return {
            "labels": labels,
            "data": perf_data
        }
        
    def get_battery_health(self):
        cycles_per_year = (self.daily_hours * 365) / 5
        degradation_per_year = (cycles_per_year / 500) * 20
        
        current_health = max(10, 100 - (self.age * degradation_per_year))
        after_1_yr = max(10, current_health - degradation_per_year)
        after_2_yr = max(10, current_health - (degradation_per_year * 2))
        after_3_yr = max(10, current_health - (degradation_per_year * 3))
        after_5_yr = max(10, current_health - (degradation_per_year * 5))
        
        replacement_year = self.current_year + max(0, int((current_health - 60) / max(degradation_per_year, 1)))
        
        return {
            "current_health": int(current_health),
            "after_1_yr": int(after_1_yr),
            "after_2_yr": int(after_2_yr),
            "after_3_yr": int(after_3_yr),
            "after_5_yr": int(after_5_yr),
            "replacement_year": replacement_year if replacement_year > self.current_year else "Replace Now"
        }
        
    def get_software_compatibility(self):
        def evaluate(req_cpu, req_gpu, req_ram):
            if self.cpu_score >= req_cpu and self.gpu_score >= req_gpu and self.ram >= req_ram:
                return "Excellent"
            elif self.cpu_score >= req_cpu - 15 and self.gpu_score >= req_gpu - 15 and self.ram >= req_ram / 2:
                return "Good"
            elif self.cpu_score >= req_cpu - 30 and self.ram >= req_ram / 2:
                return "Average"
            else:
                return "Poor"
                
        return {
            "Python Development": evaluate(50, 20, 8),
            "Android Studio": evaluate(70, 30, 16),
            "Visual Studio Code": evaluate(40, 20, 8),
            "Docker": evaluate(70, 20, 16),
            "Blender": evaluate(70, 75, 16),
            "TensorFlow / PyTorch": evaluate(80, 80, 16),
            "Large Language Models": evaluate(85, 88, 32),
            "Future Windows Versions": evaluate(50, 30, 8)
        }
        
    def get_gaming_readiness(self):
        def estimate_fps(gpu_score, year_offset):
            adjusted_score = gpu_score - (year_offset * 10)
            if adjusted_score > 85: return {"low": "120+", "med": "90+", "high": "60+", "ultra": "60+"}
            if adjusted_score > 70: return {"low": "90+", "med": "60+", "high": "45+", "ultra": "30+"}
            if adjusted_score > 50: return {"low": "60+", "med": "40+", "high": "30+", "ultra": "Unplayable"}
            if adjusted_score > 30: return {"low": "30+", "med": "Unplayable", "high": "Unplayable", "ultra": "Unplayable"}
            return {"low": "Unplayable", "med": "Unplayable", "high": "Unplayable", "ultra": "Unplayable"}
            
        return {
            "current": estimate_fps(self.gpu_score, 0),
            "after_2_years": estimate_fps(self.gpu_score, 2),
            "after_5_years": estimate_fps(self.gpu_score, 5)
        }
        
    def get_productivity_lifespan(self):
        return {
            "Programming": max(0, int(10 - self.age - (0 if self.ram >= 16 else 3))),
            "College Projects": max(0, int(8 - self.age)),
            "Office Work": max(0, int(10 - self.age)),
            "Video Editing": max(0, int(7 - self.age - (0 if self.gpu_score > 70 else 4))),
            "Graphic Design": max(0, int(8 - self.age - (0 if self.ram >= 16 else 3))),
            "AI Development": max(0, int(6 - self.age - (0 if self.gpu_score > 80 else 4)))
        }
        
    def get_upgrade_recommendations(self):
        bottlenecks = []
        if self.ram < 16:
            bottlenecks.append({
                "component": f"{self.ram} GB RAM",
                "recommendation": "Upgrade to 16 GB or 32 GB RAM",
                "improvement": "+34%",
                "cost": "₹4,000"
            })
        if self.storage_type.upper() == 'HDD':
            bottlenecks.append({
                "component": "HDD Storage",
                "recommendation": "Upgrade to NVMe SSD",
                "improvement": "+200%",
                "cost": "₹5,000"
            })
        if not bottlenecks:
            if self.battery_capacity < 40 or self.age > 3:
                bottlenecks.append({
                    "component": "Aging Battery",
                    "recommendation": "Replace Battery",
                    "improvement": "+100% Battery Life",
                    "cost": "₹3,500"
                })
            else:
                bottlenecks.append({
                    "component": "None",
                    "recommendation": "Your system is well balanced.",
                    "improvement": "N/A",
                    "cost": "₹0"
                })
        return bottlenecks[0]
        
    def get_future_resale_value(self):
        brand_retention = 0.85
        if self.brand.lower() == 'apple': brand_retention = 0.92
        elif self.brand.lower() in ['dell', 'hp', 'lenovo']: brand_retention = 0.82
        else: brand_retention = 0.75
        
        labels = ['Current', '1 Year', '2 Years', '3 Years', '5 Years']
        years = [0, 1, 2, 3, 5]
        data = []
        
        for y in years:
            val = 100 * (brand_retention ** y)
            data.append(int(val))
            
        return {
            "labels": labels,
            "data": data
        }
        
    def get_carbon_impact(self):
        tdp = 15
        if self.cpu_score > 80: tdp += 30
        elif self.cpu_score > 60: tdp += 15
        
        if self.gpu_score > 80: tdp += 100
        elif self.gpu_score > 60: tdp += 50
        
        daily_kwh = (tdp * self.daily_hours) / 1000
        yearly_kwh = daily_kwh * 365
        yearly_co2 = yearly_kwh * 0.4
        
        eff_rating = "A"
        if tdp > 100: eff_rating = "C"
        elif tdp > 50: eff_rating = "B"
        
        return {
            "power_consumption": f"{int(tdp)}W (Active)",
            "carbon_footprint": f"{int(yearly_co2)} kg CO2/year",
            "efficiency_rating": eff_rating,
            "tips": "Enable battery saver mode during light usage. Dim screen brightness by 20% to save ~15W/hr."
        }
        
    def get_health_report(self):
        score = int(min(100, max(0, (self.base_power * 0.7) + (self.get_battery_health()['current_health'] * 0.3))))
        
        strengths = []
        weaknesses = []
        
        if self.cpu_score > 70: strengths.append("Fast Processor")
        else: weaknesses.append("Aging Processor")
            
        if self.gpu_score > 70: strengths.append("Dedicated GPU")
        elif self.gpu_score < 40: weaknesses.append("Weak Integrated Graphics")
            
        if self.ram >= 16: strengths.append("Ample RAM")
        else: weaknesses.append("Limited RAM")
            
        if self.storage_type.upper() == 'SSD': strengths.append("Fast SSD Storage")
        else: weaknesses.append("Slow HDD Storage")
            
        if len(strengths) == 0: strengths.append("Reliable machine")
        if len(weaknesses) == 0: weaknesses.append("No significant bottlenecks")
            
        risk = "Low"
        if score < 50: risk = "High"
        elif score < 70: risk = "Medium"
            
        return {
            "score": score,
            "strengths": strengths[:3],
            "weaknesses": weaknesses[:3],
            "risk_level": risk
        }
        
    def get_buying_advice(self):
        score = self.get_health_report()['score']
        age = self.age
        
        if score > 80 and age <= 1:
            return {"decision": "✅ Buy Now", "reason": "This laptop offers excellent performance and will easily last for years. Highly recommended."}
        elif score > 60:
            return {"decision": "🔄 Upgrade Existing Laptop", "reason": "The core specs are decent, but a RAM or SSD upgrade will significantly improve its lifespan and performance."}
        elif score > 40:
            return {"decision": "⚠ Wait for Price Drop", "reason": "This is an older or budget model. It's only worth buying if available at a deep discount for basic tasks."}
        else:
            return {"decision": "❌ Not Recommended", "reason": "The hardware is too outdated to comfortably handle modern software. Consider newer alternatives."}
            
    def generate_all(self):
        return {
            "performance": self.get_future_performance(),
            "battery": self.get_battery_health(),
            "compatibility": self.get_software_compatibility(),
            "gaming": self.get_gaming_readiness(),
            "lifespan": self.get_productivity_lifespan(),
            "upgrade": self.get_upgrade_recommendations(),
            "resale": self.get_future_resale_value(),
            "carbon": self.get_carbon_impact(),
            "health": self.get_health_report(),
            "advice": self.get_buying_advice()
        }
