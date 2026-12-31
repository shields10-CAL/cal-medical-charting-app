from django.urls import path
from . import views as v
urlpatterns=[
path("healthz",v.health,name="health"),path("",v.home,name="home"),path("login/",v.signin,name="signin"),path("logout/",v.signout,name="signout"),
path("classes/create/",v.cohort_create,name="cohort_create"),path("classes/<int:pk>/",v.cohort_detail,name="cohort"),path("classes/<int:pk>/roster/",v.roster,name="roster"),path("classes/<int:pk>/student/",v.student_create,name="student_create"),path("classes/<int:pk>/action/",v.cohort_action,name="cohort_action"),
path("students/<int:pk>/start/",v.student_start,name="student_start"),path("students/<int:pk>/revoke/",v.student_revoke,name="student_revoke"),
path("cases/new/",v.case_create,name="case_create"),path("cases/<int:pk>/copy/",v.case_duplicate,name="case_duplicate"),path("cases/<int:pk>/settings/",v.case_settings,name="case_settings"),path("cases/<int:pk>/publish/",v.publish,name="publish"),path("cases/<int:pk>/<slug:key>/",v.case_edit,name="case_edit"),
path("chart/<uuid:pk>/",v.chart_view,name="overview"),path("chart/<uuid:pk>/pdf/",v.pdf,name="pdf"),path("chart/<uuid:pk>/audit/",v.audit_view,name="audit"),path("chart/<uuid:pk>/action/",v.chart_action,name="chart_action"),path("chart/<uuid:pk>/submit/",v.submit_chart,name="submit_chart"),path("chart/<uuid:pk>/<slug:key>/save/",v.save_section,name="save_section"),path("chart/<uuid:pk>/<slug:key>/",v.chart_view,name="chart"),
]
