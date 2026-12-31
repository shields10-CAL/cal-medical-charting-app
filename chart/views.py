import csv, io, hashlib, json
from datetime import timedelta
from functools import wraps
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.core.exceptions import ValidationError
from django.db import transaction, IntegrityError
from django.db.models import Max, Q
from django.http import HttpResponse, HttpResponseForbidden, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.template.loader import render_to_string
from django.utils import timezone
from django.views.decorators.http import require_POST, require_http_methods
from .models import Cohort, Student, Case, CaseVersion, Chart, Section, SignedEntry, Audit, LoginThrottle
from .fields import MODULES, LOOKUP, fields, cleaned, nav

def teacher(request): return request.user.is_authenticated and request.user.is_staff
def student(request):
    pk=request.session.get("student_id")
    if not pk: return None
    s=Student.objects.select_related("cohort").filter(pk=pk,active=True,cohort__archived=False).first()
    if not s or request.session.get("student_epoch")!=s.session_epoch:
        request.session.flush(); return None
    return s
def teacher_required(view):
    @wraps(view)
    def wrapped(request,*a,**kw):
        if not teacher(request): return HttpResponseForbidden("Teacher access required.")
        return view(request,*a,**kw)
    return wrapped
def actor(request,s=None): return request.user.get_username() if teacher(request) else (s or student(request)).name
def audit(chart,who,action,key="",detail=None): Audit.objects.create(chart=chart,actor=who,action=action,section=key,detail=detail or {})
def owned_cohort(request,pk): return get_object_or_404(Cohort,pk=pk,teacher=request.user)
def owned_student(request,pk): return get_object_or_404(Student,pk=pk,cohort__teacher=request.user)
def case_visible(request,pk): return get_object_or_404(Case.objects.filter(Q(owner=request.user)|Q(shared=True)),pk=pk)
def case_owned(request,pk): return get_object_or_404(Case,pk=pk,owner=request.user)
def chart_for(request,pk,lock=False):
    qs=Chart.objects.select_related("student__cohort","version__case")
    if lock: qs=qs.select_for_update(of=("self",))
    if teacher(request): qs=qs.filter(student__cohort__teacher=request.user)
    else:
        s=student(request)
        qs=qs.filter(student=s).exclude(status=Chart.ARCHIVED) if s else qs.none()
    return get_object_or_404(qs,pk=pk)
def base(request, **ctx):
    return {"is_teacher":teacher(request),"learner":None if teacher(request) else student(request),**ctx}
def health(request):
    from django.db import connection
    try:
        with connection.cursor() as c: c.execute("SELECT 1"); c.fetchone()
        return JsonResponse({"status":"ok"})
    except Exception: return JsonResponse({"status":"unavailable"},status=503)

@require_http_methods(["GET","POST"])
def signin(request):
    if teacher(request): return redirect("home")
    if request.method=="POST":
        username=request.POST.get("username","")[:150].strip()
        key=hashlib.sha256((request.META.get("REMOTE_ADDR","unknown")).encode()).hexdigest()
        with transaction.atomic():
            record,_=LoginThrottle.objects.get_or_create(key=key)
            record=LoginThrottle.objects.select_for_update().get(pk=record.pk)
            if record.since<timezone.now()-timedelta(minutes=10):
                record.since=timezone.now(); record.failures=0; record.save()
            if record.failures>=15:
                return render(request,"chart/login.html",base(request,error="Too many sign-in attempts. Try again in ten minutes."),status=429)
            user=authenticate(request,username=username,password=request.POST.get("password",""))
            if user and user.is_staff:
                record.delete(); request.session.flush(); login(request,user); return redirect("home")
            record.failures+=1; record.save()
        return render(request,"chart/login.html",base(request,error="Incorrect teacher credentials."),status=401)
    return render(request,"chart/login.html",base(request))

@require_POST
def signout(request):
    logout(request); return redirect("signin")
def home(request):
    if teacher(request):
        cohorts=Cohort.objects.filter(teacher=request.user).prefetch_related("students")
        cases=Case.objects.filter(Q(owner=request.user)|Q(shared=True)).order_by("-updated")
        charts=Chart.objects.filter(student__cohort__teacher=request.user).exclude(status=Chart.ARCHIVED)
        return render(request,"chart/dashboard.html",base(request,cohorts=cohorts,cases=cases,charts=charts[:8],total_students=Student.objects.filter(cohort__teacher=request.user,active=True).count(),active_charts=charts.filter(status=Chart.DRAFT).count(),submitted_charts=charts.filter(status=Chart.SUBMITTED).count()))
    s=student(request)
    if not s: return redirect("signin")
    charts=Chart.objects.filter(student=s).exclude(status=Chart.ARCHIVED).select_related("version")
    return render(request,"chart/workspace.html",base(request,charts=charts))

@teacher_required
@require_POST
def cohort_create(request):
    name=request.POST.get("name","").strip()[:100]
    if not name: messages.error(request,"Enter a class name."); return redirect("home")
    c=Cohort.objects.create(teacher=request.user,name=name)
    return redirect("cohort",pk=c.pk)

@teacher_required
def cohort_detail(request,pk):
    c=owned_cohort(request,pk)
    students=c.students.prefetch_related("charts__version").all()
    return render(request,"chart/cohort.html",base(request,cohort=c,students=students))

def parse_roster(upload):
    if not upload or upload.size>262144: raise ValueError("Select a CSV under 256 KB.")
    reader=csv.DictReader(io.StringIO(upload.read().decode("utf-8-sig")))
    if not reader.fieldnames or not {"first_name","last_name"}.issubset(reader.fieldnames):
        raise ValueError("CSV needs first_name,last_name and optional email columns.")
    result=[]; emails=set()
    from django.core.validators import validate_email
    for i,row in enumerate(reader,2):
        first=(row.get("first_name") or "").strip(); last=(row.get("last_name") or "").strip(); email=(row.get("email") or "").strip().lower()
        if not first or not last or len(first)>80 or len(last)>80: raise ValueError(f"Row {i}: invalid name.")
        if email:
            try: validate_email(email)
            except ValidationError: raise ValueError(f"Row {i}: invalid email.")
            if email in emails: raise ValueError(f"Row {i}: duplicate email.")
            emails.add(email)
        result.append({"first_name":first,"last_name":last,"email":email})
        if len(result)>200: raise ValueError("Use at most 200 rows.")
    if not result: raise ValueError("No student rows.")
    return result

@teacher_required
@require_POST
def roster(request,pk):
    c=owned_cohort(request,pk)
    if c.archived: return HttpResponseForbidden("Archived class.")
    if request.POST.get("action")=="confirm":
        rows=request.session.pop("roster_preview",None)
        if not rows or rows["cohort"]!=pk: messages.error(request,"Preview the CSV first."); return redirect("cohort",pk=pk)
        added=0
        with transaction.atomic():
            c=Cohort.objects.select_for_update().get(pk=pk)
            if c.archived: return HttpResponseForbidden("Archived class.")
            for row in rows["rows"]:
                if row["email"]:
                    if c.students.filter(email=row["email"]).exists(): continue
                elif c.students.filter(first_name=row["first_name"],last_name=row["last_name"]).exists(): continue
                Student.objects.create(cohort=c,**row); added+=1
        messages.success(request,f"Imported {added} students. Existing identities were preserved.")
        return redirect("cohort",pk=pk)
    try: rows=parse_roster(request.FILES.get("csv"))
    except (ValueError,UnicodeDecodeError) as exc:
        messages.error(request,str(exc)); return redirect("cohort",pk=pk)
    request.session["roster_preview"]={"cohort":pk,"rows":rows}
    return render(request,"chart/roster.html",base(request,cohort=c,rows=rows))

@teacher_required
@require_POST
def student_create(request,pk):
    c=owned_cohort(request,pk)
    if c.archived: return HttpResponseForbidden("Archived class.")
    first=request.POST.get("first_name","").strip()[:80]; last=request.POST.get("last_name","").strip()[:80]; email=request.POST.get("email","").strip().lower()[:254]
    from django.core.validators import validate_email
    try:
        if not first or not last: raise ValidationError("Names required.")
        if email: validate_email(email)
        if (email and c.students.filter(email=email).exists()) or (not email and c.students.filter(first_name=first,last_name=last).exists()):
            raise ValidationError("Student already exists.")
        Student.objects.create(cohort=c,first_name=first,last_name=last,email=email)
        messages.success(request,"Student added.")
    except (ValidationError,IntegrityError): messages.error(request,"Check the names, email and duplicates.")
    return redirect("cohort",pk=pk)

@teacher_required
@require_POST
def cohort_action(request,pk):
    c=owned_cohort(request,pk); action=request.POST.get("action")
    with transaction.atomic():
        c=Cohort.objects.select_for_update().get(pk=pk)
        if action=="rename":
            name=request.POST.get("name","").strip()[:100]
            if name: c.name=name; c.save(update_fields=["name"])
        elif action in ("archive","restore"):
            c.archived=action=="archive"; c.save(update_fields=["archived"])
            from django.db.models import F
            c.students.update(session_epoch=F("session_epoch")+1)
        elif action=="delete":
            if request.POST.get("confirm")!=f"DELETE {c.name}":
                messages.error(request,"The deletion confirmation did not match."); return redirect("cohort",pk=pk)
            c.delete(); messages.success(request,"Class and its associated student records deleted; templates retained."); return redirect("home")
    return redirect("cohort",pk=pk)

@teacher_required
@require_POST
def student_start(request,pk):
    s=owned_student(request,pk)
    if s.cohort.archived or not s.active: return HttpResponseForbidden("Student unavailable.")
    # The teacher authorizes this browser, invalidating any earlier student browser.
    with transaction.atomic():
        s=Student.objects.select_for_update().get(pk=pk)
        s.session_epoch+=1; s.save(update_fields=["session_epoch"])
    logout(request)
    request.session.cycle_key()
    request.session["student_id"]=s.pk; request.session["student_epoch"]=s.session_epoch
    request.session.set_expiry(8*3600)
    return redirect("home")

@teacher_required
@require_POST
def student_revoke(request,pk):
    s=owned_student(request,pk)
    from django.db.models import F
    Student.objects.filter(pk=pk).update(session_epoch=F("session_epoch")+1)
    messages.success(request,f"Session revoked for {s.name}.")
    return redirect("cohort",pk=s.cohort_id)

@teacher_required
@require_http_methods(["GET","POST"])
def case_create(request):
    if request.method=="POST":
        title=request.POST.get("title","").strip()[:120]; patient=request.POST.get("patient","").strip()[:120]
        if not title or not patient:
            messages.error(request,"Case title and fictional patient name are required."); return redirect("case_create")
        c=Case.objects.create(owner=request.user,title=title,patient=patient,data={"intake":{"name":patient}},shared=request.POST.get("shared")=="on")
        return redirect("case_edit",pk=c.pk,key="intake")
    return render(request,"chart/case_create.html",base(request))

@teacher_required
@require_POST
def case_duplicate(request,pk):
    c=case_visible(request,pk)
    n=Case.objects.create(owner=request.user,title=f"{c.title} (copy)"[:120],patient=c.patient,data=c.data,private_notes=c.private_notes,shared=False)
    return redirect("case_edit",pk=n.pk,key="intake")

def form_groups(module,values,baseline=None):
    result=[]
    for g in module["groups"]:
        result.append({**g,"fields":[{**f,"value":values.get(f["key"],""),"baseline":(baseline or {}).get(f["key"],"")} for f in g["fields"]]})
    return result

@teacher_required
@require_http_methods(["GET","POST"])
def case_edit(request,pk,key):
    c=case_visible(request,pk); own=c.owner_id==request.user.pk
    m=LOOKUP.get(key)
    if not m: return HttpResponse("Unknown section",status=404)
    if request.method=="POST":
        if not own: return HttpResponseForbidden("Duplicate a shared case to edit it.")
        try: vals=cleaned(m,request.POST)
        except (ValidationError,ValueError) as exc: messages.error(request,"Invalid fields. Check the date and lengths."); return redirect("case_edit",pk=pk,key=key)
        with transaction.atomic():
            c=Case.objects.select_for_update().get(pk=pk)
            c.data={**c.data,key:vals}
            if key=="intake" and vals.get("name"): c.patient=vals["name"][:120]
            c.save()
        messages.success(request,"Starting record saved; distributed charts are unchanged.")
        return redirect("case_edit",pk=pk,key=key)
    return render(request,"chart/case_edit.html",base(request,case=c,own=own,module=m,groups=form_groups(m,c.data.get(key,{})),navigation=nav(),cohorts=Cohort.objects.filter(teacher=request.user,archived=False),versions=c.versions.order_by("-number")[:5]))

@teacher_required
@require_POST
def case_settings(request,pk):
    c=case_owned(request,pk); title=request.POST.get("title","").strip()[:120]
    with transaction.atomic():
        c=Case.objects.select_for_update().get(pk=pk)
        if title: c.title=title
        c.shared=request.POST.get("shared")=="on"
        c.private_notes=request.POST.get("private_notes","")[:12000]; c.save()
    messages.success(request,"Case settings saved.")
    return redirect("case_edit",pk=pk,key="intake")

def make_chart(s,version,attempt=1):
    ch=Chart.objects.create(student=s,version=version,attempt=attempt)
    Section.objects.bulk_create([Section(chart=ch,key=m["key"],values=version.data.get(m["key"],{})) for m in MODULES])
    return ch

@teacher_required
@require_POST
def publish(request,pk):
    c=case_visible(request,pk)
    try: cohort_id=int(request.POST.get("cohort",""))
    except ValueError: messages.error(request,"Select a valid class."); return redirect("case_edit",pk=pk,key="intake")
    cohort=owned_cohort(request,cohort_id)
    if cohort.archived: return HttpResponseForbidden("Archived class.")
    with transaction.atomic():
        c=Case.objects.select_for_update().get(pk=pk)
        cohort=Cohort.objects.select_for_update().get(pk=cohort.pk)
        if cohort.archived: return HttpResponseForbidden("Archived class.")
        latest=c.versions.order_by("-number").first()
        if latest and latest.title==c.title and latest.patient==c.patient and latest.data==c.data and latest.private_notes==c.private_notes:
            v=latest
        else:
            v=CaseVersion.objects.create(case=c,number=(latest.number+1 if latest else 1),title=c.title,patient=c.patient,data=c.data,private_notes=c.private_notes)
        count=0
        selected=request.POST.get("student_id")
        students=cohort.students.filter(active=True)
        if selected:
            students=students.filter(pk=selected)
        for s in students:
            if not s.charts.filter(version__case=c).exists():
                ch=make_chart(s,v); audit(ch,actor(request),"distributed",detail={"version":v.number}); count+=1
    messages.success(request,f"Published version {v.number}: {count} new chart(s). Existing work was not modified.")
    return redirect("cohort",pk=cohort.pk)

def chart_context(request,ch,key):
    sections={s.key:s for s in ch.sections.all()}
    module=LOOKUP.get(key)
    intake=sections.get("intake"); allergy=sections.get("allergies")
    patient=(intake.values.get("name") if intake else None) or ch.version.patient
    filled=sum(bool(s.values) for s in sections.values())
    return base(request,record=ch,module=module,navigation=[(cat,[{**m,"state":"signed" if sections[m["key"]].signed else ("draft" if sections[m["key"]].values else "empty")} for m in mods]) for cat,mods in nav()],
        patient=patient,dob=intake.values.get("dob","") if intake else "",allergy=allergy.values.get("status","") if allergy else "",filled=filled,total=len(MODULES),readonly=teacher(request) or ch.status!=Chart.DRAFT,sections=sections,teacher_view=teacher(request))

def chart_view(request,pk,key="overview"):
    ch=chart_for(request,pk); ctx=chart_context(request,ch,key)
    if key=="overview": return render(request,"chart/overview.html",ctx)
    m=LOOKUP.get(key)
    if not m: return HttpResponse("Unknown section",status=404)
    section=get_object_or_404(ch.sections,key=key)
    ctx.update(section=section,groups=form_groups(m,section.values,ch.version.data.get(key,{})),signatures=section.signatures.all(),editable=not ctx["readonly"] and not section.signed)
    return render(request,"chart/record.html",ctx)

def error_save(request,pk,key,message,status):
    if request.headers.get("X-Chart-Autosave")=="1": return JsonResponse({"error":message},status=status)
    messages.error(request,message); return redirect("chart",pk=pk,key=key)

@require_POST
def save_section(request,pk,key):
    m=LOOKUP.get(key)
    if not m: return HttpResponse("Unknown section",status=404)
    if teacher(request) or not student(request): return HttpResponseForbidden("Student session required.")
    try:
        revision=int(request.POST.get("revision","-1"))
        values=cleaned(m,request.POST)
    except (ValidationError,ValueError): return error_save(request,pk,key,"Invalid value or revision; check fields.",400)
    action=request.POST.get("action","save")
    with transaction.atomic():
        ch=chart_for(request,pk,True)
        if ch.status!=Chart.DRAFT: return error_save(request,pk,key,"This chart is not editable.",409)
        section=get_object_or_404(Section.objects.select_for_update(),chart=ch,key=key)
        # Reject stale tabs, including tabs opened before an addendum.
        if section.revision!=revision: return error_save(request,pk,key,"This record changed elsewhere. Reload before making further changes.",409)
        if action=="addendum":
            if not section.signed: return error_save(request,pk,key,"Sign a record before adding a correction.",409)
            reason=request.POST.get("reason","").strip()[:1000]
            if not reason: return error_save(request,pk,key,"Provide a reason for the addendum.",400)
            section.signed=False; section.addendum_reason=reason; section.revision+=1; section.save()
            audit(ch,actor(request),"addendum_started",key,{"reason":reason})
        elif action in ("save","sign"):
            if section.signed: return error_save(request,pk,key,"Signed records are read-only.",409)
            if section.values!=values:
                before=section.values
                changed={k:{"before":before.get(k,""),"after":values.get(k,"")} for k in set(before)|set(values) if before.get(k,"")!=values.get(k,"")}
                section.values=values; section.revision+=1; section.save()
                audit(ch,actor(request),"saved",key,{"changes":changed})
            if action=="sign":
                if not section.values: return error_save(request,pk,key,"Record at least one field before signing.",400)
                previous=section.signatures.last()
                SignedEntry.objects.create(section=section,previous=previous,values=section.values,author=actor(request),reason=section.addendum_reason)
                section.signed=True; section.addendum_reason=""; section.revision+=1; section.save()
                audit(ch,actor(request),"signed",key)
        else: return HttpResponse("Unknown action",status=400)
        ch.updated=timezone.now(); ch.save(update_fields=["updated"])
    if request.headers.get("X-Chart-Autosave")=="1": return JsonResponse({"revision":section.revision,"saved":timezone.localtime(section.updated).strftime("%I:%M %p")})
    messages.success(request,"Record signed." if action=="sign" else ("Addendum opened; original signature preserved." if action=="addendum" else "Draft saved."))
    return redirect("chart",pk=pk,key=key)

@require_POST
def submit_chart(request,pk):
    if teacher(request) or not student(request): return HttpResponseForbidden()
    with transaction.atomic():
        ch=chart_for(request,pk,True)
        if ch.status!=Chart.DRAFT: return HttpResponseForbidden("Chart not active.")
        ch.status=Chart.SUBMITTED; ch.updated=timezone.now(); ch.save(update_fields=["status","updated"])
        audit(ch,actor(request),"submitted")
    messages.success(request,"Chart submitted. You can still export or review it.")
    return redirect("overview",pk=pk)

@teacher_required
@require_POST
def chart_action(request,pk):
    with transaction.atomic():
        ch=chart_for(request,pk,True); action=request.POST.get("action")
        if ch.status==Chart.ARCHIVED: return HttpResponseForbidden("Archived attempts are read-only.")
        if action=="pause" and ch.status==Chart.DRAFT: ch.status=Chart.PAUSED
        elif action=="reopen" and ch.status in (Chart.PAUSED,Chart.SUBMITTED): ch.status=Chart.DRAFT
        elif action=="reset":
            if request.POST.get("confirm")!="RESET": messages.error(request,"Type RESET to confirm."); return redirect("overview",pk=pk)
            ch.status=Chart.ARCHIVED
            attempt=Chart.objects.filter(student=ch.student,version=ch.version).aggregate(n=Max("attempt"))["n"]+1
            new=make_chart(ch.student,ch.version,attempt)
            audit(ch,actor(request),"archived_by_reset"); audit(new,actor(request),"reset_created",detail={"previous":str(ch.pk)})
            ch.updated=timezone.now(); ch.save(update_fields=["status","updated"]); return redirect("overview",pk=new.pk)
        else: return HttpResponse("Invalid transition",status=400)
        ch.updated=timezone.now(); ch.save(update_fields=["status","updated"]); audit(ch,actor(request),action)
    messages.success(request,"Chart status updated.")
    return redirect("overview",pk=pk)

@teacher_required
def audit_view(request,pk):
    ch=chart_for(request,pk)
    return render(request,"chart/audit.html",base(request,record=ch,events=ch.audit.all()[:500]))

def pdf(request,pk):
    from weasyprint import HTML
    ch=chart_for(request,pk)
    ctx=chart_context(request,ch,"overview")
    with transaction.atomic():
        ch=chart_for(request,pk,True)
        sections={s.key:s for s in ch.sections.prefetch_related("signatures")}
        portfolio=[]
        for m in MODULES:
            sec=sections[m["key"]]
            portfolio.append({"module":m,"section":sec,"groups":form_groups(m,sec.values,ch.version.data.get(m["key"],{})),
                 "history":[{"entry":entry,"groups":form_groups(m,entry.values)} for entry in sec.signatures.all()]})
        ctx=chart_context(request,ch,"overview")
        html=render_to_string("chart/pdf.html",{**ctx,"portfolio":portfolio,"export_time":timezone.now()})
        audit(ch,actor(request),"exported")
    def deny_external(url,*a,**kw): raise ValueError("External PDF resource blocked")
    data=HTML(string=html,url_fetcher=deny_external).write_pdf()
    response=HttpResponse(data,content_type="application/pdf")
    response["Content-Disposition"]=f'attachment; filename="clinical-chart-{str(ch.pk)[:8]}.pdf"'
    response["Cache-Control"]="no-store"
    return response
