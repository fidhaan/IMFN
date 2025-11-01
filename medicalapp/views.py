from django.shortcuts import render, redirect, get_object_or_404, HttpResponse
from .forms import *
from .models import *
from django.contrib import messages
from django.db.models import Q
import json, os
from django.http import JsonResponse
from django.conf import settings
from .utils import *





def landingpagefn(request):
    return render(request, 'landingpage.html')
def homefn(request):
    return render(request, 'user.html')
def admintemplatefn(request):
    return render(request, 'admintemplate.html')
def loginfn(request):
    return render(request, 'logintemplate.html')
def departfn(request):
    return render(request, 'department.html')
def log(request):
    if request.method=='POST':
        loginform=log2(request.POST)
        if loginform.is_valid():
            email=loginform.cleaned_data['email']
            password=loginform.cleaned_data['password']
            try:
                user=Login.objects.get(email=email)
                if user.password==password:
                    if user.user_type=='public': 
                        request.session['user_id']=user.id
                        return redirect('homefn') 
                    elif user.user_type=='hospital': 
                        request.session['hospital_id']=user.id
                        return redirect('hospitalm')
                    elif user.user_type=='doctor': 
                        request.session['doc_id']=user.id
                        return redirect('doctorm')
                    elif user.user_type=='ambulance': 
                        request.session['ambulance_id']=user.id
                        return redirect('ambufn')
                else:
                    messages.error(request, 'Invalid password')
            except Login.DoesNotExist:
                messages.error(request, 'User does not exist')
    else:
        loginform=log2()
    return render(request, 'loginpage.html', {'loginform':loginform})
def userregfn(request):
    if request.method=='POST':
        form=UserForm(request.POST)
        loginform=LoginForm(request.POST)
        if form.is_valid() and loginform.is_valid():
            plog=loginform.save(commit=False)
            plog.user_type='public'
            plog.save()
            f=form.save(commit=False) 
            f.login_id=plog
            f.save()
            messages.success(request, 'Data saved successfully.')
            return redirect('log')
    else:
        form=UserForm()
        loginform=LoginForm()
    return render(request, 'userregi.html', {'form':form, 'loginform':loginform})
def profilefn(request):
    id=request.session.get('user_id')
    log=Login.objects.get(id=id)
    user=User.objects.get(login_id=log)
    if request.method=='POST':
        form=UserForm(request.POST, instance=user)
        loginform=LoginForm(request.POST, instance=log)
        if form.is_valid() and loginform.is_valid():
            form.save()
            loginform.save()
            return redirect('profilefn')
    else:
        form=UserForm(instance=user)
        loginform=LoginForm(instance=log)
    return render(request, 'userprofile.html', {'form':form, 'loginform':loginform})


def hospitalm(request):
    hospital_id = request.session.get('hospital_id')
    if not hospital_id:
        return redirect('login')  # fallback if user isn't logged in

    try:
        login_user = Login.objects.get(id=hospital_id)
        hospital = Hospital.objects.get(login_id=login_user)
        available_ambulances = Ambulance.objects.filter(hos_id=hospital, status=0)
    except (Login.DoesNotExist, Hospital.DoesNotExist):
        available_ambulances = []

    context = {
        'available_ambulances': available_ambulances
    }
    return render(request, 'hospital.html', context)


def hospitalregfn(request):
    if request.method=='POST':
        form=HospitalForm(request.POST)
        loginform=LoginForm(request.POST)
        if form.is_valid() and loginform.is_valid():
            plog=loginform.save(commit=False)
            plog.user_type='hospital'
            plog.save()
            f=form.save(commit=False) 
            f.login_id=plog
            f.save()
            messages.success(request, 'Data saved successfully.')
            return redirect('hospitalregfn')
    else:
        form=HospitalForm()
        loginform=LoginForm()
    return render(request, 'hospitalreg.html', {'form':form, 'loginform':loginform})
def hospitalprofilefn(request):
    id=request.session.get('hospital_id')
    log=Login.objects.get(id=id)
    user=Hospital.objects.get(login_id=log)
    if request.method=='POST':
        form=HospitalForm(request.POST, instance=user)
        loginform=LoginForm(request.POST, instance=log)
        if form.is_valid() and loginform.is_valid():
            form.save()
            loginform.save()
            return redirect('hospitalprofilefn')
    else:
        form=HospitalForm(instance=user)
        loginform=LoginForm(instance=log)
    return render(request, 'hospitalprofile.html', {'form':form, 'loginform':loginform})

def doctorm(request):
    return render(request,'doctor.html')
def docregfn(request):
    id=request.session.get('hospital_id')
    log=Login.objects.get(id=id)
    l=Hospital.objects.get(login_id=log)
    if request.method=='POST':
        form=DoctorForm(request.POST)
        loginform=LoginForm(request.POST)
        if form.is_valid() and loginform.is_valid():
            plog=loginform.save(commit=False)
            plog.user_type='doctor'
            plog.save()
            f=form.save(commit=False) 
            f.login_id=plog
            f.hos_id=l
            f.save()
            messages.success(request, 'Data saved successfully.')
            return redirect('docregfn')
    else:
        form=DoctorForm()
        loginform=LoginForm()
    return render(request, 'docreg.html', {'form':form, 'loginform':loginform})
def docprofilefn(request):
    id=request.session.get('doc_id')
    log=get_object_or_404(Login, id=id)
    user=get_object_or_404(Doctor, login_id=log)
    if request.method=='POST':
        form=DoctorForm(request.POST, instance=user)
        loginform=LoginForm(request.POST, instance=log)
        if form.is_valid() and loginform.is_valid():
            form.save()
            loginform.save()
            return redirect('docprofilefn')
    else:
        form=DoctorForm(instance=user)
        loginform=LoginForm(instance=log)
    return render(request, 'docprofile.html', {'form':form, 'loginform':loginform})
def deletefn(request, id):
    user=Login.objects.get(id=id)
    user=user.delete()
    return redirect('user_list_view')
def amburegfn(request):
    id=request.session.get('hospital_id')
    log=Login.objects.get(id=id)
    l=Hospital.objects.get(login_id=id)
    if request.method=='POST':
        form=AmbuForm(request.POST)
        loginform=LoginForm(request.POST)
        if form.is_valid() and loginform.is_valid():
            plog=loginform.save(commit=False)
            plog.user_type='ambulance'
            plog.save()
            f=form.save(commit=False) 
            f.login_id=plog
            f.hos_id=l
            f.save()
            messages.success(request, 'Data saved successfully.')
            return redirect('amburegfn')
    else:
        form=AmbuForm()
        loginform=LoginForm()
    return render(request, 'ambureg.html', {'form':form, 'loginform':loginform})
def ambufn(request):
    return render(request,'ambu.html')
def ambuprofilefn(request):
    id=request.session.get('ambulance_id')
    log=Login.objects.get(id=id)
    user=Ambulance.objects.get(login_id=log)
    if request.method=='POST':
        form=AmbuForm(request.POST, instance=user)
        loginform=LoginForm(request.POST, instance=log)
        if form.is_valid() and loginform.is_valid():
            form.save()
            loginform.save()
            return redirect('ambuprofilefn')
    else:
        form=AmbuForm(instance=user)
        loginform=LoginForm(instance=log)
    return render(request, 'ambuprofile.html', {'form':form, 'loginform':loginform})
def searchfn(request):
    form=SearchForm(request.GET)
    results=[]
    if form.is_valid():
        query=form.cleaned_data['query']
        if query:
            results=Hospital.objects.filter(Q(name__icontains=query)|Q(address__icontains=query))
        # else:
            # results=Hospital.objects.all()
        return render(request, 'hos_search.html', {'form':form, 'results':results})
def doc_datafn(request, hos_id):
    hospital=get_object_or_404(Hospital, id=hos_id)
    doctors=Doctor.objects.filter(hos_id=hospital)
    context={'hospital': hospital, 'doctors': doctors}
    return render(request, 'doc_data.html', context)
def user_list_view(request):
    users=User.objects.all()   
    return render(request, 'adminuserview.html', {'users':users})
def doctor_list_view(request):
    users=Doctor.objects.all()   
    return render(request, 'admindoctorview.html', {'users':users})
def hospital_list_view(request):
    users=Hospital.objects.all()   
    return render(request, 'adminhospitalview.html', {'users':users})
def ambulance_list_view(request):
    users=Ambulance.objects.all()   
    return render(request, 'adminambulanceview.html', {'users':users})
def appointmentfn(request, login_id):
    userid=request.session.get('user_id')
    user=get_object_or_404(User, login_id=userid)
    # doctor=get_object_or_404(Login, id=login_id)
    dfee=get_object_or_404(Doctor,id=login_id)
    fee=int(dfee.fee)
    if request.method=='POST':
        form=AppointmentForm(request.POST)
        if form.is_valid():
            a=form.save(commit=False)
            a.user_id=user
            a.login_id=dfee
            a.save()
            return redirect('process_payment', id=a.id, fees=fee)
    else:
        form=AppointmentForm()
    return render(request, 'appointment.html', {'form':form})
def checkappointfn(request):
    docid=request.session.get('doc_id')
    doctor=get_object_or_404(Doctor, login_id=docid)
    appointments=Appointment.objects.filter(login_id=doctor, paystatus=1)
    # appointment_details= []
    # for appointment in appointments:
    #     patient=User.objects.get(login_id=appointment.user_id) 
    #     appointment_details.append({
    #         'appointment': appointment,
    #         'patient': patient,
    #     })
    return render(request, 'checkappoint.html', {'appointment_details': appointments})
def userappointfn(request):
    user_id = request.session.get('user_id')
    user = get_object_or_404(User,login_id=user_id)
    user_appointments = Appointment.objects.filter(user_id=user)
    # appointments_with_doctors = []
    # for appointment in user_appointments:
    #     try:
    #         doctor = Doctor.objects.get(id=appointment.login_id)
    #         doctor_name = doctor.name
    #         doctor_spec= doctor.specialization
    #     except Doctor.DoesNotExist:
    #         doctor_name = "Doctor Not Found"
    #     appointments_with_doctors.append({
    #         'date': appointment.date,
    #         'time': appointment.time,
    #         'id': appointment.id,
    #         'pre': appointment.prescription,
    #         'appocancel': appointment.appocancel,
    #         'doctor_name': doctor_name,
    #         'doctor_spec': doctor_spec,
    #         'url':appointment.link
    #     })
    return render(request, 'userappoint.html', {'appointments': user_appointments})
def delete_appointment(request, appointment_id):
    appointment = get_object_or_404(Appointment, id=appointment_id)
    appointment.delete()
    return redirect('userappointfn')
def edit_appointment(request, appointment_id):
    appointment = get_object_or_404(Appointment, id=appointment_id)
    if request.method == 'POST':
        form = AppointmentForm(request.POST or None, instance=appointment)
        if form.is_valid():
            form.save()
            return redirect('userappointfn')
    else:
        form = AppointmentForm(instance=appointment)
    return render(request,'edit_appointment.html', {'form': form})
def logoo(request):
    return render(request, 'loginpage.html')
def appocancelfn(request, appointment_id):
    appointment = get_object_or_404(Appointment, id=appointment_id)
    if request.method == 'GET':
        appointment.appocancel = 1
        appointment.save()
        return redirect('userappointfn')
    return redirect('userappointfn')
def addpre(request,appointment_id):
    appointment=get_object_or_404(Appointment, id=appointment_id)
    if request.method == 'POST':
        form = DocAppoForm(request.POST, instance=appointment)
        if form.is_valid():
            form.save()
            return redirect('checkappointfn')
    else:
        form = DocAppoForm(instance=appointment)
    return render(request, 'addpre.html', {'form': form, 'appointment': appointment})
def viewpre(request, appointment_id):
    appointment = get_object_or_404(Appointment, id=appointment_id)
    return render(request, 'viewpre.html', {'appointment': appointment})
def payment(request,id,fees):
    appid = get_object_or_404(Appointment, id=id)
    doctor=get_object_or_404(Doctor, login_id=appid.login_id)
    fees=doctor.fee
    context = {
        'fees': fees,
        'appid': appid,
    }
    return render(request, 'pay.html', context)
def process_payment(request, id, fees):
    appointment = get_object_or_404(Appointment, id=id)
    if request.method == 'POST':
        form = PayForm(request.POST)
        if form.is_valid():
            payment = form.save(commit=False)
            payment.appoid = appointment 
            payment.amount =fees
            payment.save()
            appointment.paystatus = 1
            appointment.save()
            return redirect('userappointfn') 
       
    else:
        form = PayForm()
    return render(request, 'pay.html', {'form': form, 'fees':fees})
def videocallfn(request, appointment_id):
    appointment=get_object_or_404(Appointment, id=appointment_id)
    return render(request, 'videocall.html', {'appointment': appointment})
def save(request, id):
    if request.method == 'POST':
        data = json.loads(request.body)
        url = data.get('url')
        if url:
            appointment = get_object_or_404(Appointment, id=id)          
            appointment.link = url            
            appointment.save()
            return JsonResponse({'success': True, 'message': 'URL saved successfully'})
        return JsonResponse({'success': False, 'message': 'No URL provided'}, status=400)
    return JsonResponse({'success': False, 'message': 'Invalid request'}, status=400)
def search_user_appointments(request):
    doct=request.session.get('doc_id')
    doctu=get_object_or_404(Doctor, login_id=doct)
    form = SearchForm(request.GET or None)
    users_with_appointments = []
    if form.is_valid() and form.cleaned_data['query']:
        query = form.cleaned_data['query']
        users = User.objects.filter(models.Q(name__icontains=query) | models.Q(MRnumber__icontains=query))
        for user in users:
            appointments = Appointment.objects.filter(user_id=user, paystatus=1, appocancel=0)
            user_data = {
                'user': user,
                'appointments': appointments,
                'records': Record.objects.filter(patid=user),
                }
            users_with_appointments.append(user_data)
    context = {
                'form': form,
                'users_with_appointments': users_with_appointments,
                }
    return render(request, 'docviewuser.html', context)
def upload_file(request, id):
    docid = request.session.get('doc_id')
    doctor_login = get_object_or_404(Doctor, login_id=docid)
    patlogin = get_object_or_404(User,id=id)
    existing_record = Record.objects.filter(docid=doctor_login, patid=patlogin).first()

    if existing_record:
        # A record already exists, so don't allow uploading again
        return render(request, 'errr.html', {'message': 'File already uploaded for this patient by this doctor.'})
    if request.method == 'POST':
        form = RecordForm(request.POST, request.FILES)
        if form.is_valid():
            record = form.save(commit=False)
            record.docid = doctor_login
            record.patid = patlogin
            record.MRnumber = patlogin.MRnumber
            record.save()
            return redirect('search_user_appointments')
    else:
        form = RecordForm()
    return render(request, 'upload.html', {'form': form})
def view_record(request, id):
    record = get_object_or_404(Record, patid=id)
    context = {'record': record}
    return render(request, 'record.html', context)
def download_record(request, record_id):
    record = get_object_or_404(Record, id=record_id)
    file_path = record.file.path
    if os.path.exists(file_path):
        with open(file_path, 'rb') as file:
            response = FileResponse(file, as_attachment=True, filename=os.path.basename(file_path)) 
            return response
    else:
        return render(request, 'file_not_found.html', {'file_name': record.file})
def editrecfn(request, id):
    record = get_object_or_404(Record, patid=id)
    if request.method == 'POST':
        form = RecordForm(request.POST, request.FILES, instance=record)
        if form.is_valid():
            form.save()
            return redirect('search_user_appointments')
    else:
        form = RecordForm()
        context = {'form': form, 'record': record}
        return render(request, 'editrec.html', context) 
def search_user_data(request):
    hosid = request.session.get('hospital_id')
    hospital = get_object_or_404(Hospital, login_id=hosid)
    doctors = Doctor.objects.filter(hos_id=hospital)
    appointments = Appointment.objects.filter(login_id__in=doctors)
    search_term = request.GET.get('query')
    if search_term:
        appointments = Appointment.objects.filter(
            user_id__MRnumber=search_term
        )
    user_ids_with_appointments = appointments.values_list('user_id', flat=True).distinct()
    users = User.objects.filter(id__in=user_ids_with_appointments)
    context = {
        'users': users,
        'search_form': SearchForm(),
        'search_query': search_term,
    }
    return render(request, 'searchuser.html', context)
def searchhosfn(request, id):
    hospital=request.session.get('hospital_id')
    curhos=get_object_or_404(Hospital, login_id=hospital)
    user=get_object_or_404(User, id=id)
    form=SearchForm(request.GET)
    results=[]
    if form.is_valid():
        query=form.cleaned_data['query']
        if query:
            results=Hospital.objects.filter(Q(name__icontains=query)|Q(address__icontains=query))
        return render(request, 'searchhos.html', {'form':form, 'results':results, 'curhos':curhos, 'hospital':hospital, 'user':user})
def initiate_transfer(request, patient_id, from_hospital_id, to_hospital_id):
    from_hospital = get_object_or_404(Hospital, id=from_hospital_id)
    to_hospital = get_object_or_404(Hospital, id=to_hospital_id)
    patient = get_object_or_404(User, id=patient_id)
    transfer = Transfer(
        fromhos=from_hospital,
        tohos=to_hospital,
        patientid=patient
    )
    transfer.save()
    messages.success(request, f"Transfer initiated from {from_hospital.name} to {to_hospital.name} for patient {patient.name}.")
    return redirect('hospitalm')
def pathosfn(request):
    hospital = request.session.get('hospital_id')
    hosp = get_object_or_404(Hospital, login_id=hospital)
    doctors = Doctor.objects.filter(hos_id=hosp.id)
    doctor_ids = doctors.values_list('id', flat=True)
    appointments = Appointment.objects.filter(login_id__in=doctor_ids)
    return render(request, 'pathos.html', {'patients': appointments})
def logoutfn(request):
    request.session.flush()
    return redirect('landingpagefn')
def transhisfn(request):
    hoses = request.session.get('hospital_id')
    hosid=get_object_or_404(Hospital, login_id=hoses)
    tr=Transfer.objects.filter(fromhos=hosid)
    return render(request, 'transhis.html', {'tr':tr})
def transfn(request):
    hoses = request.session.get('hospital_id')
    hosid=get_object_or_404(Hospital, login_id=hoses)
    tr=Transfer.objects.filter(tohos=hosid)
    search_form = SearchForm(request.GET)
    query = None

    if search_form.is_valid():
        query = search_form.cleaned_data.get('query')
        if query:
            tr = tr.filter(patientid__MRnumber__icontains=query)

    return render(request, 'trans.html', {'tr': tr, 'search_form': search_form, 'query': query})
def ambulistfn(request):
    hoses=request.session.get('hospital_id')
    hosid=get_object_or_404(Hospital, login_id=hoses)
    ambu=Ambulance.objects.filter(hos_id=hosid)
    return render(request, 'ambulist.html', {'ambu':ambu})
def shieldfn(request):
    hosid = request.session.get('hospital_id')
    hospital = get_object_or_404(Hospital, login_id=hosid)
    doctors = Doctor.objects.filter(hos_id=hospital)
    appointments = Appointment.objects.filter(login_id__in=doctors)
    search_term = request.GET.get('query')
    if search_term:
        appointments = Appointment.objects.filter(
            user_id__MRnumber=search_term
        )
    user_ids_with_appointments = appointments.values_list('user_id', flat=True).distinct()
    users = User.objects.filter(id__in=user_ids_with_appointments)
    context = {
        'users': users,
        'search_form': SearchForm(),
        'search_query': search_term,
    }
    return render(request, 'shield.html', context)
def shieldambufn(request, id):
    hoses=request.session.get('hospital_id')
    hosid=get_object_or_404(Hospital, login_id=hoses)
    user=get_object_or_404(User, id=id)
    ambu=Ambulance.objects.filter(hos_id=hosid, status=0)
    return render(request, 'shieldambu.html', {'ambu':ambu, 'user':user})
def save_location(request):
    hoses=request.session.get('hospital_id')
    hosid=get_object_or_404(Hospital, login_id=hoses)
    if request.method == 'POST':
        data = json.loads(request.body)
        latitude = data.get('latitude')
        longitude = data.get('longitude')
        patid= data.get('patid')
        ambid= data.get('ambid')

        p=get_object_or_404(User, id=patid)
        amb=get_object_or_404(Ambulance, id=ambid)
        amb.status=1
        amb.save()
        if not all([latitude, longitude, patid, ambid]):
            return JsonResponse({"status": "error", "message": "Missing required fields"}, status=400)
        location = Location(
            latitude=latitude,
            longitude=longitude,
            pat_id=p,
            amb_login_id=amb,
            hos_id=hosid,
        )
        location.save()

        return JsonResponse({"status": "success"})
    
    return JsonResponse({"status": "error", "message": "Invalid request method"}, status=400)
def ambuorfn(request):
    ambuses=request.session.get('ambulance_id')
    ambuid=get_object_or_404(Ambulance, login_id=ambuses)
    a=Location.objects.filter(amb_login_id=ambuid)
    return render(request, 'openmap.html', {'a':a})
def sheildhisfn(request):
    hoses=request.session.get('hospital_id')
    hosid=get_object_or_404(Hospital, login_id=hoses)
    loc=Location.objects.filter(hos_id=hosid)
    return render(request, 'shieldhis.html', {'loc':loc})
def busybtnfn(request):
    ambuses=request.session.get('ambulance_id')
    ambuid=get_object_or_404(Ambulance, login_id=ambuses)
    if request.method == 'GET':
        ambuid.status=0
        ambuid.save()
    return redirect('ambuorfn')
def xrayfn(request):
    userses=request.session.get('user_id')
    userid=get_object_or_404(User, login_id=userses)
    print(userid)
    predicted_disease = None  # Initialize variable to avoid UnboundLocalError

    if request.method == 'POST':
        form = XrayForm(request.POST, request.FILES)
        if form.is_valid():
            xray = form.save(commit=False)
            xray.patientid=userid
            xray.save()
            image_path = xray.xray.path  # Get full image path
            predicted_disease = predict_disease(image_path)
    else:
        form =XrayForm()
    return render(request, 'xray.html', {'form': form, 'predicted_disease': predicted_disease})
def view_xray(request):
    userses=request.session.get('user_id')
    userid=get_object_or_404(User, login_id=userses)
    x = Xray.objects.filter(patientid=userid)
    return render(request, 'xview.html', {'x':x})
def xdeletefn(request):
    userses=request.session.get('user_id')
    userid=get_object_or_404(User, login_id=userses)
    xray = Xray.objects.filter(patientid=userid)
    return render(request, 'xdelete.html', {'xray':xray})
def xdelfn(request, id):
    x=get_object_or_404(Xray, id=id)
    x.delete()
    return redirect('xdeletefn')
def xviewfn(request, id):
    x=Xray.objects.filter(patientid=id)
    return render(request, 'xview copy.html', {'x':x})
def vrec(request, id):
    record = get_object_or_404(Record, patid=id)
    context = {'record': record}
    return render(request, 'record copy.html', context)
