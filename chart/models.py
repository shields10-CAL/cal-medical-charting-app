from django.conf import settings
from django.db import models
from django.utils import timezone
import uuid

class Cohort(models.Model):
    name = models.CharField(max_length=100)
    teacher = models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE,related_name="cohorts")
    archived = models.BooleanField(default=False)
    created = models.DateTimeField(auto_now_add=True)
    def __str__(self): return self.name

class Student(models.Model):
    cohort = models.ForeignKey(Cohort,on_delete=models.CASCADE,related_name="students")
    first_name = models.CharField(max_length=80)
    last_name = models.CharField(max_length=80)
    email = models.EmailField(blank=True)
    session_epoch = models.PositiveIntegerField(default=0)
    active = models.BooleanField(default=True)
    class Meta:
        ordering = ["last_name","first_name","pk"]
        constraints = [models.UniqueConstraint(fields=["cohort","email"],condition=~models.Q(email=""),name="unique_student_email_per_class")]
    @property
    def name(self): return f"{self.first_name} {self.last_name}"

class Case(models.Model):
    owner = models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.PROTECT)
    title = models.CharField(max_length=120)
    patient = models.CharField(max_length=120)
    shared = models.BooleanField(default=True)
    data = models.JSONField(default=dict,blank=True)
    private_notes = models.TextField(blank=True)
    updated = models.DateTimeField(auto_now=True)
    def __str__(self): return self.title

class CaseVersion(models.Model):
    case = models.ForeignKey(Case,on_delete=models.PROTECT,related_name="versions")
    number = models.PositiveIntegerField()
    title = models.CharField(max_length=120)
    patient = models.CharField(max_length=120)
    data = models.JSONField(default=dict)
    private_notes = models.TextField(blank=True)
    created = models.DateTimeField(auto_now_add=True)
    class Meta:
        constraints = [models.UniqueConstraint(fields=["case","number"],name="unique_case_version")]

class Chart(models.Model):
    DRAFT="active"; PAUSED="paused"; SUBMITTED="submitted"; ARCHIVED="archived"
    STATUS=[(DRAFT,"Active"),(PAUSED,"Paused"),(SUBMITTED,"Submitted"),(ARCHIVED,"Archived attempt")]
    id = models.UUIDField(primary_key=True,default=uuid.uuid4,editable=False)
    student = models.ForeignKey(Student,on_delete=models.CASCADE,related_name="charts")
    version = models.ForeignKey(CaseVersion,on_delete=models.PROTECT)
    status = models.CharField(max_length=12,choices=STATUS,default=DRAFT)
    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(default=timezone.now)
    attempt = models.PositiveIntegerField(default=1)
    class Meta:
        ordering=["-updated"]
        constraints=[models.UniqueConstraint(fields=["student","version","attempt"],name="unique_chart_attempt")]

class Section(models.Model):
    chart = models.ForeignKey(Chart,on_delete=models.CASCADE,related_name="sections")
    key = models.CharField(max_length=40)
    values = models.JSONField(default=dict,blank=True)
    revision = models.PositiveIntegerField(default=0)
    signed = models.BooleanField(default=False)
    updated = models.DateTimeField(auto_now=True)
    addendum_reason = models.TextField(blank=True)
    class Meta:
        constraints=[models.UniqueConstraint(fields=["chart","key"],name="unique_chart_section")]

class SignedEntry(models.Model):
    section=models.ForeignKey(Section,on_delete=models.CASCADE,related_name="signatures")
    previous=models.ForeignKey("self",null=True,blank=True,on_delete=models.CASCADE)
    values=models.JSONField()
    author=models.CharField(max_length=170)
    reason=models.TextField(blank=True)
    signed_at=models.DateTimeField(auto_now_add=True)
    class Meta: ordering=["signed_at","pk"]

class Audit(models.Model):
    chart=models.ForeignKey(Chart,on_delete=models.CASCADE,related_name="audit")
    actor=models.CharField(max_length=170)
    action=models.CharField(max_length=40)
    section=models.CharField(max_length=40,blank=True)
    detail=models.JSONField(default=dict,blank=True)
    at=models.DateTimeField(auto_now_add=True)
    class Meta: ordering=["-at","-pk"]

class LoginThrottle(models.Model):
    key=models.CharField(max_length=64,unique=True)
    failures=models.PositiveIntegerField(default=0)
    since=models.DateTimeField(default=timezone.now)
