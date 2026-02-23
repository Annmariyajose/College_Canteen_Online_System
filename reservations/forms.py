from django import forms
from .models import Reservation
from django.utils import timezone


class ReservationForm(forms.ModelForm):
    reservation_date = forms.DateField(
        widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control',
                                      'min': timezone.now().date().isoformat()})
    )
    reservation_time = forms.TimeField(
        widget=forms.TimeInput(attrs={'type': 'time', 'class': 'form-control'})
    )

    class Meta:
        model = Reservation
        fields = ['reservation_date', 'reservation_time', 'num_guests', 'special_requests']
        widgets = {
            'num_guests': forms.NumberInput(attrs={'class': 'form-control', 'min': 1, 'max': 20}),
            'special_requests': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }

    def clean_reservation_date(self):
        date = self.cleaned_data['reservation_date']
        if date < timezone.now().date():
            raise forms.ValidationError('Reservation date cannot be in the past.')
        return date
