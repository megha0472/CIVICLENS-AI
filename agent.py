import json, re, uuid
from difflib import SequenceMatcher
from google import genai
from google.genai import types
from database import get_cases

MODEL = 'gemini-2.5-flash'

DEPARTMENTS = {
 'Road damage':'Road Construction Department',
 'Streetlight':'Electricity Department',
 'Garbage':'Municipal Sanitation Department',
 'Water supply':'Public Health Engineering Department',
 'Drainage':'Municipal Corporation / Drainage Department',
 'Other':'Relevant Municipal Department'
}

TOOLS = [
  types.Tool(function_declarations=[
    types.FunctionDeclaration(name='search_similar_cases', description='Find existing civic cases that may describe the same issue. Use before creating a new case.', parameters=types.Schema(type='OBJECT', properties={'description':types.Schema(type='STRING'), 'location':types.Schema(type='STRING')}, required=['description','location'])),
    types.FunctionDeclaration(name='recommend_department', description='Map an issue category to the responsible public department.', parameters=types.Schema(type='OBJECT', properties={'category':types.Schema(type='STRING')}, required=['category'])),
    types.FunctionDeclaration(name='create_case_record', description='Create a new civic case after analysis and duplicate review.', parameters=types.Schema(type='OBJECT', properties={'case_id':types.Schema(type='STRING'), 'description':types.Schema(type='STRING'), 'location':types.Schema(type='STRING'), 'category':types.Schema(type='STRING'), 'urgency':types.Schema(type='STRING'), 'urgency_score':types.Schema(type='INTEGER'), 'summary':types.Schema(type='STRING'), 'department':types.Schema(type='STRING'), 'action_plan':types.Schema(type='STRING'), 'duplicate_of':types.Schema(type='STRING')}, required=['case_id','description','location','category','urgency','urgency_score','summary','department','action_plan']))
  ])
]

def _normal(s):
    return re.sub(r'[^a-z0-9 ]',' ',(s or '').lower()).strip()

def _similarity(a,b):
    a,b=_normal(a),_normal(b)
    if not a or not b: return 0
    seq=SequenceMatcher(None,a,b).ratio()
    wa,wb=set(a.split()),set(b.split())
    jac=len(wa&wb)/max(1,len(wa|wb))
    return round(max(seq, jac),3)

def search_similar_cases(description, location, threshold=0.43):
    matches=[]
    for c in get_cases():
        text_score=_similarity(description,c['description'])
        loc_score=_similarity(location,c['location'])
        score=round(0.72*text_score+0.28*loc_score,3)
        if score>=threshold:
            matches.append({'case_id':c['case_id'],'similarity':score,'location':c['location'],'category':c['category'],'status':c['status']})
    return sorted(matches,key=lambda x:x['similarity'],reverse=True)[:5]

def recommend_department(category):
    return DEPARTMENTS.get(category, DEPARTMENTS['Other'])

def create_case_record(**data):
    from database import create_case
    create_case(data)
    return {'created':True,'case_id':data['case_id']}

def _fallback(description, location):
    t=(description+' '+location).lower()
    if any(x in t for x in ['pothole','road','street','crack','footpath']): category='Road damage'
    elif any(x in t for x in ['light','lamp','streetlight','dark']): category='Streetlight'
    elif any(x in t for x in ['garbage','waste','trash','rubbish']): category='Garbage'
    elif any(x in t for x in ['water leak','water supply','pipe','tap']): category='Water supply'
    elif any(x in t for x in ['drain','sewage','overflow']): category='Drainage'
    else: category='Other'
    high=any(x in t for x in ['school','accident','injury','deep','danger','open manhole','electric wire'])
    urgency='High' if high else 'Medium'
    score=85 if high else 55
    return {'category':category,'urgency':urgency,'urgency_score':score,
      'summary':f'{description[:220].strip()} (reported at {location}).',
      'action_plan':'1. Verify the reported location and inspect the issue.\n2. Secure the area if there is an immediate safety risk.\n3. Assign the appropriate maintenance team.\n4. Complete the repair and record evidence.\n5. Verify the work and update the case status.'}

def analyze_with_gemini(description, location, image_bytes=None, mime_type=None, api_key=None):
    if not api_key:
        return _fallback(description,location), 'Fallback rules used (no Gemini API key configured).'
    try:
        client=genai.Client(api_key=api_key)
        prompt='''You are CIVICLENS, a careful civic infrastructure triage assistant. Analyze the citizen report and optional photo. Return ONLY valid JSON with keys: category (one of Road damage, Streetlight, Garbage, Water supply, Drainage, Other), urgency (Low, Medium, High, Critical), urgency_score (integer 0-100), summary (one or two sentences), action_plan (array of 3-5 concise actionable steps). Be cautious: do not claim facts not visible or stated. High urgency requires plausible safety risk. A photo is supporting evidence, not proof of exact location.\nREPORT: '''+description+'\nLOCATION: '+location
        contents=[prompt]
        if image_bytes:
            contents.append(types.Part.from_bytes(data=image_bytes,mime_type=mime_type or 'image/jpeg'))
        response=client.models.generate_content(model=MODEL,contents=contents,config=types.GenerateContentConfig(response_mime_type='application/json',temperature=0.2))
        raw=json.loads(response.text)
        if raw.get('category') not in DEPARTMENTS: raw['category']='Other'
        raw['urgency']=raw.get('urgency','Medium') if raw.get('urgency') in ['Low','Medium','High','Critical'] else 'Medium'
        raw['urgency_score']=max(0,min(100,int(raw.get('urgency_score',50))))
        if isinstance(raw.get('action_plan'),list): raw['action_plan']='\n'.join(f'{i+1}. {x}' for i,x in enumerate(raw['action_plan']))
        raw['action_plan']=str(raw.get('action_plan','1. Verify the issue.\n2. Assign a team.\n3. Complete and verify repairs.'))
        return raw, 'Gemini multimodal analysis completed.'
    except Exception as e:
        return _fallback(description,location), f'Gemini unavailable; safe fallback analysis used ({type(e).__name__}).'

def run_agent(description, location, image_bytes=None, mime_type=None, api_key=None, image_name=None):
    analysis, note=analyze_with_gemini(description,location,image_bytes,mime_type,api_key)
    # Tool workflow: duplicate search -> department routing -> create case.
    possible=search_similar_cases(description,location)
    duplicate=possible[0] if possible else None
    department=recommend_department(analysis['category'])
    case_id='CIV-'+uuid.uuid4().hex[:8].upper()
    result={'case_id':case_id,'description':description,'location':location,'category':analysis['category'],
      'urgency':analysis['urgency'],'urgency_score':analysis['urgency_score'],'summary':analysis['summary'],
      'department':department,'action_plan':analysis['action_plan'],'duplicate_of':duplicate['case_id'] if duplicate else None,
      'image_name':image_name,'duplicate_candidates':possible,'analysis_note':note}
    create_case_record(**{k:v for k,v in result.items() if k not in ['duplicate_candidates','analysis_note']})
    return result
