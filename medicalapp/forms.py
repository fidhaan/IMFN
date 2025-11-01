from django import forms
from .models import *
class UserForm(forms.ModelForm):
    class Meta:
        model=User
        fields=['name', 'address', 'district', 'city', 'contact']
class LoginForm(forms.ModelForm):
    class Meta:
        model=Login
        fields=['email', 'password']
class log2(forms.Form):
    email=forms.EmailField()
    password=forms.CharField(max_length=20)
class HospitalForm(forms.ModelForm):
    class Meta:
        model=Hospital
        fields=['name', 'address', 'district', 'city', 'contact']
class DoctorForm(forms.ModelForm):
    gender_choices={
        ('male', 'Male'),
        ('female', 'Female'),
        ('other', 'Other'),
    }
    gender=forms.ChoiceField(choices=gender_choices)
    class Meta:
        model=Doctor
        fields=['name', 'age', 'gender', 'specialization', 'fee']
class AmbuForm(forms.ModelForm):
    category_choices={
        ('icu', 'ICU'),
        ('non-icu', 'Non-ICU'),
    }
    category=forms.ChoiceField(choices=category_choices)
    class Meta:
        model=Ambulance
        fields=['category', 'vehicleno', 'driver_name', 'contact']
class SearchForm(forms.Form):
    query=forms.CharField(label='', max_length=100, required=False)
class AppointmentForm(forms.ModelForm):
    class Meta:
        model=Appointment
        fields=['date', 'time']
        widgets={'date':forms.DateInput(attrs={'type':'date'}),'time':forms.TimeInput(attrs={'type':'time'})}
class DocAppoForm(forms.ModelForm):
    class Meta:
        model=Appointment
        fields=['prescription']
class PayForm(forms.ModelForm):
    class Meta:
        model=Pay
        fields=['name', 'cardno', 'expmonth', 'expyear', 'cvv']
class RecordForm(forms.ModelForm):
    class Meta:
        model=Record
        fields=('file',)
class XrayForm(forms.ModelForm):
    class Meta:
        model=Xray
        fields=['xray']