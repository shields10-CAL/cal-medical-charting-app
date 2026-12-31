# Form definitions: intentionally no default clinical findings.
YESNO=["Yes","No","Unknown","Not asked"]
def f(key,label,kind="text",hint="",choices=None):
    return dict(key=key,label=label,kind=kind,hint=hint,choices=choices or [])
def t(key,label,hint=""): return f(key,label,"textarea",hint)
def sel(key,label,choices): return f(key,label,"select",choices=choices)
def group(key,title,fields): return dict(key=key,title=title,fields=fields)
def mod(key,title,category,description,groups): return dict(key=key,title=title,category=category,description=description,groups=groups)
SYSTEMS=[
("heent","HEENT",["Changes in vision","Blurry vision","Recent head injury","Glasses or contacts","Difficulty hearing","Difficulty swallowing"]),
("neck","Neck",["Swelling or lumps","Pain or stiffness","Difficulty moving neck"]),
("cardio","Cardiovascular",["Chest pressure or pain","Heart racing or skipping","Shortness of breath with activity","Leg swelling","Lightheadedness on standing quickly"]),
("resp","Respiratory / lungs",["Cough","Shortness of breath","Wheezing or chest tightness"]),
("gi","Gastrointestinal",["Nausea or vomiting","Abdominal or stomach pain","Changes in bowel movements","Constipation or diarrhea","Recent weight loss or gain"]),
("gu","Genitourinary",["Pain or burning with urination","Increased urinary frequency","Blood in urine","Waking at night to urinate"]),
("skin","Skin",["Rashes","Itching or irritation","New or changing moles","Sores or wounds","Slow-to-heal sores or wounds"]),
("neuro","Neurological",["Headaches, dizziness or fainting","Numbness or tingling","Memory or concentration problems","Difficulty speaking or understanding others"]),
("msk","Musculoskeletal",["Joint pain or stiffness","Muscle weakness or pain","Recent injuries","Difficulty walking or balancing","Joint swelling"]),
]
MODULES=[
mod("intake","Patient intake","Intake & history","Patient identification and baseline information.",[group("identity","Patient demographics",[f("name","Patient name"),f("dob","Date of birth","date"),sel("sex","Sex",["Female","Male","Intersex","Unknown","Not recorded"]),f("pronouns","Pronouns"),f("occupation","Occupation"),sel("marital","Marital status",["Single","Married","Partnered","Divorced","Widowed","Unknown","Not asked"])]),group("social","Social history",[f("smoking","Smoking status"),f("smoking_amount","Amount / frequency"),f("alcohol","Alcohol use"),f("alcohol_amount","Amount / frequency"),t("vaccination","Vaccination status"),t("social","Other social history")])]),
mod("hpi","Chief complaint & HPI","Intake & history","Document the presenting concern in the patient's own words and its history.",[group("hpi","Present illness",[t("chief","Chief complaint"),t("hpi","History of present illness"),f("onset","Onset / duration"),t("context","Context and associated symptoms")])]),
mod("allergies","Allergies","Intake & history","Record patient-reported allergies and reaction details.",[group("allergies","Allergy information",[sel("status","Allergy status",["Allergies reported","No known allergies (reported)","Unknown","Not assessed"]),t("details","Allergen(s), reaction(s) and other details")])]),
mod("history","Medical & surgical history","Intake & history","Distinguish known diagnoses and past history from provisional assessment.",[group("history","Previous health history",[t("diagnoses","Established / known diagnoses"),t("medical","Past medical history"),t("surgery","Previous surgeries"),t("family","Family history")])]),
mod("medications","Medication reconciliation","Intake & history","Document reported current medications; no prescriptions are issued.",[group("meds","Current medication record",[sel("status","Medication history status",["Medications reported","None reported","Unknown","Not assessed"]),t("prescriptions","Prescription medications (name, dose, route, frequency as reported)"),t("otc","OTC medications"),t("supplements","Supplements"),t("notes","Reconciliation notes")])]),
mod("vitals","Vital signs","Assessment","Record measured or supplied values; blanks are not assumed normal.",[group("vitals","Measurements",[f("taken_at","Date / time obtained","datetime-local"),sel("status","Measurement status",["Obtained","Partially obtained","Not obtained","Not assessed"]),f("temperature","Temperature (°F or °C; include unit)"),f("pulse","Pulse (beats/min)"),f("respirations","Respirations (breaths/min)"),f("systolic","Systolic BP (mmHg)"),f("diastolic","Diastolic BP (mmHg)"),f("spo2","Oxygen saturation (%)"),f("height","Height (include unit)"),f("weight","Weight (include unit)"),t("notes","Measurement notes")])]),
mod("pain","Pain assessment","Assessment","Use the worksheet's 1–10 rating or explicitly document no pain.",[group("pain","Pain assessment",[sel("rating","Patient-reported pain rating",["No pain"]+[str(i) for i in range(1,11)]+["Unknown","Not assessed"]),f("location","Location"),t("description","Description"),f("duration","Duration"),f("onset","Onset"),t("aggravating","Aggravating factors"),t("relieving","Relieving factors and comments")])]),
mod("ros","Review of systems","Assessment","Subjective patient-reported information. Do not infer objective findings.",[group(k,n,[sel(f"{k}_{i}",label,YESNO) for i,label in enumerate(qs)]+[t(k+"_comments","Additional symptoms / comments")]) for k,n,qs in SYSTEMS]),
mod("exam","Physical examination","Assessment","Objective observations or instructor-supplied findings, separate from ROS.",[group(k,n,[sel(k+"_status","Examination status",["Findings recorded","Not assessed","Not provided"]),t(k+"_findings","Objective findings")]) for k,n,qs in SYSTEMS]),
mod("adl","Activities of daily living","Assessment","Document functional status as reported or observed.",[group("adl","Function and assistance",[t("mobility","Mobility / transfers"),t("bathing","Bathing and dressing"),t("eating","Eating / feeding"),t("toileting","Toileting"),t("support","Assistance and equipment")])]),
mod("falls","Fall risk assessment","Assessment","Document relevant risk information; no automated risk score.",[group("falls","Fall risk observations",[t("history","Fall history"),t("mobility","Gait, mobility and assistance"),t("factors","Other observed / reported factors"),t("notes","Additional documentation")])]),
mod("wounds","Skin & wound assessment","Assessment","Record findings provided or observed in the simulation.",[group("wounds","Skin and wounds",[t("condition","Skin condition"),t("location","Wound location and description"),t("measurements","Measurements / appearance"),t("notes","Additional findings")])]),
mod("labs","Laboratory results","Record review","Review teacher-supplied fictional results only.",[group("labs","Laboratory report",[f("date","Report date","date"),t("results","Tests, results, units and reference ranges as supplied"),t("notes","Related documentation")])]),
mod("imaging","Diagnostic imaging","Record review","Document supplied fictional reports; image attachment support is deferred in this pilot.",[group("imaging","Imaging report",[f("date","Report date","date"),f("study","Study / modality"),t("report","Reported findings"),t("notes","Additional documentation")])]),
mod("soap","Clinical notes / SOAP","Documentation","Write your own synthesis. The system does not generate diagnoses or plans.",[group("soap","SOAP note",[t("subjective","S — Subjective","Patient report and relevant history"),t("objective","O — Objective","Measured and supplied findings"),t("assessment","A — Assessment","Student-authored provisional assessment"),t("plan","P — Plan","Hypothetical educational plan")])]),
mod("care","Care plan","Documentation","Student-authored simulation documentation.",[group("care","Care plan",[t("needs","Identified needs"),t("goals","Goals"),t("plan","Hypothetical actions and evaluation")])]),
mod("orders","Provider orders","Documentation","Record fictional orders supplied or assigned in class; no real orders are sent.",[group("orders","Simulated order record",[t("orders","Provided / hypothetical orders"),t("notes","Order documentation")])]),
mod("education","Patient education","Documentation","Record education discussed in the fictional scenario.",[group("education","Education documentation",[t("topics","Topics discussed"),t("response","Patient response / understanding"),t("followup","Follow-up education")])]),
mod("discharge","Discharge documentation","Documentation","Record simulated disposition and documentation.",[group("discharge","Discharge record",[t("summary","Encounter summary"),t("instructions","Simulated instructions"),t("followup","Follow-up and disposition")])]),
]
LOOKUP={m["key"]:m for m in MODULES}
CATEGORIES=list(dict.fromkeys(m["category"] for m in MODULES))
def fields(m): return [f for g in m["groups"] for f in g["fields"]]
def cleaned(module, payload):
    from django.core.exceptions import ValidationError
    from django.utils.dateparse import parse_date,parse_datetime
    out={}
    for field in fields(module):
        val=payload.get(field["key"],"")
        if not isinstance(val,str): raise ValidationError("Invalid field value.")
        val=val.strip()
        if len(val)>12000 or (field["kind"]!="textarea" and len(val)>500): raise ValidationError("Field exceeds character limit.")
        if val and field["kind"]=="select" and val not in field["choices"]: raise ValidationError("Invalid selection.")
        if val and field["kind"]=="date" and not parse_date(val): raise ValidationError("Invalid date.")
        if val and field["kind"]=="datetime-local" and not parse_datetime(val): raise ValidationError("Invalid date/time.")
        if val: out[field["key"]]=val
    return out
def nav():
    return [(category,[m for m in MODULES if m["category"]==category]) for category in CATEGORIES]
