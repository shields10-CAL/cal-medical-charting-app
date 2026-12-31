from django.core.management.base import BaseCommand, CommandError
from django.contrib.auth import get_user_model
from django.db import transaction
from chart.models import Case, Cohort, Student, CaseVersion
from chart.views import make_chart, audit

class Command(BaseCommand):
    help="Create two fictional students and two sample cases for a staff user (idempotent)."
    def add_arguments(self,parser): parser.add_argument("username")
    def handle(self,*args,**opts):
        user=get_user_model().objects.filter(username=opts["username"],is_staff=True).first()
        if not user: raise CommandError("Create a teacher via createsuperuser first.")
        with transaction.atomic():
            cohort,_=Cohort.objects.get_or_create(teacher=user,name="Health Sciences · Demo")
            students=[]
            for first,last in [("Avery","Demo"),("Morgan","Demo")]:
                s,_=Student.objects.get_or_create(cohort=cohort,first_name=first,last_name=last,defaults={"email":f"{first.lower()}@example.invalid"})
                students.append(s)
            scenarios=[
                ("Patient interview practice","Riley Jordan",{"intake":{"name":"Riley Jordan","dob":"1987-06-14","pronouns":"they/them"}}, "Fictional role-play. Instructor supplies encounter details; student documents the interview."),
                ("SOAP synthesis practice","Taylor Morgan",{"intake":{"name":"Taylor Morgan","dob":"1968-02-21","pronouns":"she/her"},"hpi":{"chief":"Patient reports intermittent fatigue over the past week."},"history":{"medical":"History is incompletely documented."},"allergies":{"status":"Unknown"},"vitals":{"status":"Not obtained"}}, "Provide any additional fictional findings verbally. Do not infer normal findings."),
            ]
            for title,name,data,notes in scenarios:
                c,_=Case.objects.get_or_create(owner=user,title=title,defaults={"patient":name,"data":data,"private_notes":notes,"shared":True})
                v=c.versions.first() or CaseVersion.objects.create(case=c,number=1,title=c.title,patient=c.patient,data=c.data,private_notes=c.private_notes)
                for s in students:
                    if not s.charts.filter(version__case=c).exists():
                        ch=make_chart(s,v); audit(ch,user.username,"distributed",detail={"version":v.number})
        self.stdout.write(self.style.SUCCESS("Demo class, students and fictional cases are ready."))
