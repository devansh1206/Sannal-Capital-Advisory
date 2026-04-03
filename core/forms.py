from django import forms
from .models import Lead

class LeadForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        from .models import Service
        self.fields['service'].queryset = Service.objects.filter(is_active=True)

    class Meta:
        model = Lead
        fields = [
            'full_name',
            'mobile',
            'city',
            'service',
            'monthly_income',
            'remarks',
        ]
