from django.test import TestCase, Client
from django.contrib.auth import get_user_model
from django.urls import reverse
from django.core.files.uploadedfile import SimpleUploadedFile
from .models import Cohort,Student,Case,CaseVersion,Chart,Section,Audit,SignedEntry
from .views import make_chart
from .fields import MODULES

class ChartTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        User=get_user_model()
        cls.teacher=User.objects.create_user("teacher",password="Test-only-Teacher-129!",is_staff=True)
        cls.other=User.objects.create_user("teacher2",password="Test-only-Teacher-130!",is_staff=True)
        cls.cohort=Cohort.objects.create(name="Demo",teacher=cls.teacher)
        cls.a=Student.objects.create(cohort=cls.cohort,first_name="A",last_name="Demo",email="a@example.invalid")
        cls.b=Student.objects.create(cohort=cls.cohort,first_name="B",last_name="Demo",email="b@example.invalid")
        cls.case=Case.objects.create(owner=cls.teacher,title="Interview",patient="Fictional Patient",data={"intake":{"name":"Fictional Patient"}},private_notes="PRIVATE_ROLEPLAY_ANSWER")
        cls.v=CaseVersion.objects.create(case=cls.case,number=1,title=cls.case.title,patient=cls.case.patient,data=cls.case.data,private_notes=cls.case.private_notes)
        cls.ca=make_chart(cls.a,cls.v);cls.cb=make_chart(cls.b,cls.v)
    def setUp(self):
        self.tc=Client();self.tc.force_login(self.teacher)
        self.sc=Client();self.sc.force_login(self.teacher)
        self.sc.post(reverse("student_start",args=[self.a.pk]))
    def url(self,key="soap",chart=None):
        return reverse("chart",args=[(chart or self.ca).pk,key])
    def save(self,revision,action="save",**values):
        return self.sc.post(reverse("save_section",args=[self.ca.pk,"soap"]),{"revision":revision,"action":action,**values},HTTP_X_CHART_AUTOSAVE="1")
    def test_workspace_and_all_sections(self):
        self.assertContains(self.sc.get("/"),"Fictional Patient")
        for mod in MODULES:
            self.assertEqual(self.sc.get(self.url(mod["key"])).status_code,200)
        self.assertEqual(self.tc.get(reverse("cohort",args=[self.cohort.pk])).status_code,200)
        self.assertEqual(self.tc.get(reverse("case_edit",args=[self.case.pk,"ros"])).status_code,200)
    def test_isolation_and_csrf(self):
        self.assertEqual(self.sc.get(self.url(chart=self.cb)).status_code,404)
        self.assertEqual(self.sc.get(reverse("pdf",args=[self.cb.pk])).status_code,404)
        self.assertEqual(self.sc.get(reverse("case_edit",args=[self.case.pk,"intake"])).status_code,403)
        self.assertEqual(self.sc.get(reverse("audit",args=[self.ca.pk])).status_code,403)
        foreign=Client();foreign.force_login(self.other)
        self.assertEqual(foreign.get(reverse("overview",args=[self.ca.pk])).status_code,404)
        self.assertEqual(foreign.get(reverse("cohort",args=[self.cohort.pk])).status_code,404)
        strict=Client(enforce_csrf_checks=True);strict.force_login(self.teacher)
        self.assertEqual(strict.post(reverse("student_start",args=[self.a.pk])).status_code,403)
    def test_independent_and_stale_writes(self):
        r=self.save(0,subjective="A draft");self.assertEqual(r.status_code,200)
        self.assertEqual(self.sc.get(self.url()).status_code,200)
        self.assertContains(self.sc.get(self.url()),"A draft")
        self.assertEqual(self.save(0,subjective="stale overwrite").status_code,409)
        self.assertEqual(self.cb.sections.get(key="soap").values,{})
    def test_sign_addendum(self):
        self.assertEqual(self.save(0,"sign",subjective="First note").status_code,200)
        sec=self.ca.sections.get(key="soap");self.assertTrue(sec.signed);self.assertEqual(sec.signatures.count(),1)
        self.assertEqual(self.save(sec.revision,subjective="overwrite").status_code,409)
        self.assertEqual(self.save(sec.revision,"addendum",reason="Clarification").status_code,200)
        sec.refresh_from_db()
        self.assertEqual(self.save(sec.revision,"sign",subjective="Correction").status_code,200)
        sigs=list(sec.signatures.all())
        self.assertEqual(sigs[0].values["subjective"],"First note")
        self.assertEqual(sigs[1].previous_id,sigs[0].pk)
        self.assertEqual(sigs[1].reason,"Clarification")
    def test_pdf_and_no_private_notes(self):
        r=self.sc.get(reverse("pdf",args=[self.ca.pk]))
        self.assertEqual(r.status_code,200);self.assertEqual(r["Content-Type"],"application/pdf")
        self.assertTrue(r.content.startswith(b"%PDF"))
        # Internal case notes are also absent from student-facing HTML.
        self.assertNotContains(self.sc.get(reverse("overview",args=[self.ca.pk])),"PRIVATE_ROLEPLAY_ANSWER")
        self.assertNotContains(self.sc.get(self.url("intake")),"PRIVATE_ROLEPLAY_ANSWER")
        self.assertTrue(Audit.objects.filter(chart=self.ca,action="exported").exists())
    def test_pause_submit_reopen_and_reset(self):
        self.tc.post(reverse("chart_action",args=[self.ca.pk]),{"action":"pause"})
        self.assertEqual(self.save(0,subjective="paused").status_code,409)
        self.tc.post(reverse("chart_action",args=[self.ca.pk]),{"action":"reopen"})
        self.assertEqual(self.save(0,"sign",subjective="Saved before reset").status_code,200)
        self.sc.post(reverse("submit_chart",args=[self.ca.pk]))
        self.ca.refresh_from_db();self.assertEqual(self.ca.status,Chart.SUBMITTED)
        self.tc.post(reverse("chart_action",args=[self.ca.pk]),{"action":"reset","confirm":"RESET"})
        self.ca.refresh_from_db();self.assertEqual(self.ca.status,Chart.ARCHIVED)
        self.assertEqual(self.ca.sections.get(key="soap").signatures.count(),1)
        newest=self.a.charts.get(attempt=2)
        self.assertEqual(newest.sections.get(key="soap").values,{})
        self.assertEqual(self.sc.get(reverse("overview",args=[self.ca.pk])).status_code,404)
        self.assertEqual(self.sc.get(reverse("overview",args=[newest.pk])).status_code,200)
    def test_publish_does_not_overwrite_existing(self):
        self.case.data={"intake":{"name":"New starting name"}};self.case.save()
        self.tc.post(reverse("publish",args=[self.case.pk]),{"cohort":self.cohort.pk})
        self.assertEqual(self.a.charts.count(),1)
        self.assertEqual(self.ca.sections.get(key="intake").values["name"],"Fictional Patient")
        self.assertEqual(self.case.versions.count(),2)
    def test_revocation_and_roster(self):
        self.tc.post(reverse("student_revoke",args=[self.a.pk]))
        self.assertEqual(self.sc.get("/").status_code,302)
        csv=SimpleUploadedFile("roster.csv",b"first_name,last_name,email\nNew,Student,new@example.invalid\n")
        resp=self.tc.post(reverse("roster",args=[self.cohort.pk]),{"csv":csv})
        self.assertContains(resp,"Confirm roster import")
        self.assertEqual(self.cohort.students.count(),2)
        self.tc.post(reverse("roster",args=[self.cohort.pk]),{"action":"confirm"})
        self.assertEqual(self.cohort.students.count(),3)
    def test_class_delete_retains_case(self):
        self.tc.post(reverse("cohort_action",args=[self.cohort.pk]),{"action":"delete","confirm":"wrong"})
        self.assertTrue(Cohort.objects.filter(pk=self.cohort.pk).exists())
        self.tc.post(reverse("cohort_action",args=[self.cohort.pk]),{"action":"delete","confirm":"DELETE Demo"})
        self.assertFalse(Cohort.objects.filter(pk=self.cohort.pk).exists())
        self.assertTrue(Case.objects.filter(pk=self.case.pk).exists())
        self.assertFalse(Chart.objects.filter(pk=self.ca.pk).exists())
