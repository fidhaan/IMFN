from django.db import models
import uuid
class User(models.Model):
    name=models.CharField(max_length=100)
    address=models.CharField(max_length=1000)
    district=models.CharField(max_length=1000)
    city=models.CharField(max_length=1000)
    contact=models.IntegerField()  
    login_id=models.OneToOneField('Login', on_delete=models.CASCADE, null=True, blank=True, related_name='logy')
    MRnumber = models.CharField(max_length=20, unique=True, null=True, blank=True, default=None)
    def save(self, *args, **kwargs):
        if not self.MRnumber:
            self.MRnumber = self.generate_unique_mrnumber()
        super().save(*args, **kwargs)
    def generate_unique_mrnumber(self):
        while True:
            new_mrnumber = f"MR-{uuid.uuid4().hex[:5].upper()}" 
            if not User.objects.filter(MRnumber=new_mrnumber).exists():
                return new_mrnumber
    def __str__(self):
        return f"{self.name} - {self.MRnumber}"    
class Login(models.Model):
    email=models.EmailField(unique=True)
    password=models.CharField(max_length=20)
    user_type=models.CharField(max_length=20)
class Hospital(models.Model):
    name=models.CharField(max_length=100)
    address=models.CharField(max_length=1000)
    district=models.CharField(max_length=1000)
    city=models.CharField(max_length=1000)
    contact=models.IntegerField()  
    login_id=models.ForeignKey('Login', on_delete=models.CASCADE, null=True, blank=True)
class Doctor(models.Model):
    hos_id=models.ForeignKey('Hospital', on_delete=models.CASCADE, null=True, blank=True,related_name='hos_id')
    name=models.CharField(max_length=100)
    age=models.IntegerField() 
    gender=models.CharField(max_length=100)
    specialization=models.CharField(max_length=1000)
    fee=models.IntegerField()  
    login_id=models.OneToOneField('Login', on_delete=models.CASCADE, null=True, blank=True, related_name='doc_id')
class Ambulance(models.Model):
    hos_id=models.ForeignKey('Hospital', on_delete=models.CASCADE, null=True, blank=True,related_name='hos2_id')
    category=models.CharField(max_length=100)
    vehicleno=models.CharField(max_length=100)
    driver_name=models.CharField(max_length=100)
    contact=models.IntegerField()
    status=models.IntegerField(default=0)  
    login_id=models.ForeignKey('Login', on_delete=models.CASCADE, null=True, blank=True, related_name='ambulance_id')
class Appointment(models.Model):
    date=models.DateField()
    time=models.TimeField()
    user_id=models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True )
    login_id=models.ForeignKey(Doctor, on_delete=models.CASCADE, null=True, blank=True)
    current_date=models.DateField(auto_now_add=True)
    appocancel=models.IntegerField(default=0)
    prescription=models.TextField()
    paystatus=models.IntegerField(default=0)
    link=models.CharField(max_length=100)
class Pay(models.Model):
    name=models.CharField(max_length=100)
    cardno=models.IntegerField()
    expmonth=models.IntegerField()
    expyear=models.IntegerField()
    cvv=models.IntegerField()
    amount=models.IntegerField()
    current_date=models.DateField(auto_now_add=True)
    appoid=models.ForeignKey('Appointment', on_delete=models.CASCADE)
class Record(models.Model):
    docid=models.ForeignKey('Doctor', on_delete=models.CASCADE, null=True, blank=True)
    current_date=models.DateField(auto_now_add=True)
    patid = models.ForeignKey('User', on_delete=models.CASCADE, null=True, blank=True)
    MRnumber = models.CharField(max_length=100, null=True, blank=True)
    file = models.FileField(upload_to='uploads/')
    def __str__(self):
        return self.file.name
class Transfer(models.Model):
    fromhos=models.ForeignKey('Hospital', on_delete=models.CASCADE, null=True, blank=True, related_name='transf')
    tohos=models.ForeignKey('Hospital', on_delete=models.CASCADE, null=True, blank=True, related_name='transt')
    patientid = models.ForeignKey('User', on_delete=models.CASCADE, null=True, blank=True)
    current_date=models.DateField(auto_now_add=True)
class Location(models.Model):
    latitude=models.CharField(max_length=100)
    longitude=models.CharField(max_length=100)
    pat_id=models.ForeignKey('User', on_delete=models.CASCADE, null=True, blank=True)
    amb_login_id=models.ForeignKey('Ambulance', on_delete=models.CASCADE, null=True, blank=True)
    hos_id=models.ForeignKey('Hospital', on_delete=models.CASCADE, null=True, blank=True)
class Xray(models.Model):
    xray=models.FileField(upload_to='uploads/')
    patientid = models.ForeignKey('User', on_delete=models.CASCADE, null=True, blank=True)
    current_date=models.DateField(auto_now_add=True)
# Create your models here.