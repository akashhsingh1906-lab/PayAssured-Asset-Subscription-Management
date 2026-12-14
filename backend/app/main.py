from datetime import date
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
app=FastAPI(title='PayAssured API',version='1.0.0')
app.add_middleware(CORSMiddleware,allow_origins=['*'],allow_methods=['*'],allow_headers=['*'])
class Employee(BaseModel): name:str; email:str; department:str='General'; role:str='Employee'
class Asset(BaseModel): name:str; type:str='Laptop'; serial:str; employee_id:int|None=None; cost:float=Field(ge=0)
class Subscription(BaseModel): name:str; vendor:str; seats:int=Field(ge=1); used:int=Field(ge=0); billing:str='Monthly'; cost:float=Field(ge=0); renewal_date:date
employees={1:{'id':1,'name':'Aarav Mehta','email':'aarav@payassured.io','department':'Engineering','role':'Senior Developer'}}
assets={1:{'id':1,'name':'MacBook Pro 14','type':'Laptop','serial':'MBP-001','employee_id':1,'cost':1899}}
subscriptions={1:{'id':1,'name':'Figma Professional','vendor':'Figma','seats':12,'used':9,'billing':'Annual','cost':1800,'renewal_date':'2027-01-15'}}
def new_id(d): return max(d,default=0)+1
@app.get('/health')
def health(): return {'status':'ok','service':'PayAssured API'}
@app.get('/api/employees')
def list_employees(): return list(employees.values())
@app.post('/api/employees',status_code=201)
def create_employee(x:Employee):
 i=new_id(employees); employees[i]={'id':i,**x.model_dump()}; return employees[i]
@app.get('/api/assets')
def list_assets(): return list(assets.values())
@app.post('/api/assets',status_code=201)
def create_asset(x:Asset):
 if x.employee_id and x.employee_id not in employees: raise HTTPException(400,'Unknown employee')
 i=new_id(assets); assets[i]={'id':i,**x.model_dump()}; return assets[i]
@app.patch('/api/assets/{asset_id}/assignment')
def assign_asset(asset_id:int,employee_id:int|None=None):
 if asset_id not in assets: raise HTTPException(404,'Asset not found')
 if employee_id is not None and employee_id not in employees: raise HTTPException(400,'Unknown employee')
 assets[asset_id]['employee_id']=employee_id; return assets[asset_id]
@app.get('/api/subscriptions')
def list_subscriptions(): return list(subscriptions.values())
@app.post('/api/subscriptions',status_code=201)
def create_subscription(x:Subscription):
 if x.used>x.seats: raise HTTPException(400,'Used licenses cannot exceed seats')
 i=new_id(subscriptions); subscriptions[i]={'id':i,**x.model_dump(mode='json')}; return subscriptions[i]
@app.get('/api/dashboard')
def dashboard():
 monthly=sum(s['cost']/(12 if s['billing']=='Annual' else 1) for s in subscriptions.values())
 return {'total_assets':len(assets),'assigned_assets':sum(bool(a['employee_id']) for a in assets.values()),'employees':len(employees),'subscriptions':len(subscriptions),'monthly_spend':round(monthly,2)}
