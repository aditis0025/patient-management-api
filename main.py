
from fastapi import FastAPI ,Path,HTTPException,Query
from fastapi.responses import JSONResponse
from pydantic import BaseModel,Field,computed_field
from typing import Annotated,Literal,Optional
import json

app=FastAPI()

class Patient(BaseModel):
    id:Annotated[str,Field(...,description='ID of the Patient',examples=['P001'])]
    name:Annotated[str,Field(...,description='Name of the Patient')]
    city:Annotated[str,Field(...,description='city where the patient is living')]
    age:Annotated[int,Field(...,gt=0,lt=120,description='Age of the Patient')]
    gender:Annotated[str,Literal['Male','Female','Others'],Field(...,description='gender of the Patient')]
    height:Annotated[float,Field(...,gt=0,description='height of the Patient')]
    weight:Annotated[float,Field(...,gt=0,description='weight of the Patient')]
    
    @computed_field
    @property
    def bmi(self)->float:
        bmi= round(self.weight/(self.height**2))
        return bmi
    
    @computed_field
    @property
    def verdict(self)->str:
        if self.bmi<18.5:
            return "underweight"
        if 18.5<self.bmi<=24.5:
            return "normal"
        if self.bmi>24.5:
            return "obese"
#2nd model
class Patientupdate(BaseModel):
    # id:Annotated[Optional[str],Field(...,description='ID of the Patient',examples=['P001'])]
    name:Annotated[Optional[str],Field(default=None)]
    city:Annotated[Optional[str],Field(default=None)]
    age:Annotated[Optional[int],Field(gt=0,lt=120,default=None)]
    gender:Annotated[Optional[str],Literal['Male','Female','Others'],Field(default=None)]
    height:Annotated[Optional[float],Field(gt=0,default=None)]
    weight:Annotated[Optional[float],Field(gt=0,default=None)]

def load_data():
    with open("patient.json",'r') as f:
        data=json.load(f)
    return data

def save_data(data):
    with open("patient.json",'w')as f:
        json.dump(data,f)

@app.get("/") #method
def hello(): #funtion
    return {"message":"Introducing Patient Management system Api"}

@app.get('/about')
def about():
    return {"message":'A fully funtional API to manage your patients data'}

@app.get('/view')
def view():
    menu=load_data()
    return menu

@app.get('/patient/{patient_id}')
def view_patient(patient_id:str=Path(...,description='enter the patient id',example='P001')): #pass patient_id-->beacause our ids are in string
    data=load_data()
    if patient_id in data:
        return data[patient_id]
    #if not any patient id like that esist them return a error message
    # return {'message':'ERROR OCCURED'}# rhis is returning normal json
    raise HTTPException(status_code=404,detail='this patient not found')

@app.get('/sort')
def sort_patients(sort_by:str=Query(...,description="sort on the basis of height,weight and bmi"), order:str=Query('asc',description='sort in asc or desc order')):

    valid_feilds=['height','weight','bmi']

    if sort_by not in valid_feilds:
        raise HTTPException(status_code=400 , detail=f'invalid feild selected form {valid_feilds}')
    if order not in ['asc','desc']:
        raise HTTPException(status_code=400,detail='invalid order selected between asc and desc')
    
    data=load_data()

    sort_order =True if order=='desc' else False
    
    sorted_data= sorted(data.values(), key=lambda x:x.get(sort_by,0), reverse=sort_order)
    
    return sorted_data

@app.post('/create')
def create_patient(patient:Patient):
    #load existing data
    data=load_data()
    
    #check if patient already exist in db or not
    if patient.id in data:
        raise HTTPException (status_code=400,detail="Patient already exist")
    
    #new patient add to the database
    data[patient.id]=patient.model_dump(exclude=['id'])

    #save into json file 
    save_data(data)

    JSONResponse(status_code=201,content={'message':"patient data inserted successfully"})
    
@app.put('/edit/{patient_id}')
def update_patient(patient_id: str, patient_update: Patientupdate):

    data = load_data()

    if patient_id not in data:
        raise HTTPException(
            status_code=404,
            detail='patient not found'
        )

    existing_patient_info = data[patient_id]

    updated_patient_info = patient_update.model_dump(
        exclude_unset=True
    )

    for key, value in updated_patient_info.items():
        existing_patient_info[key] = value

    existing_patient_info['id'] = patient_id

    patient_pydantic_obj = Patient(**existing_patient_info)

    existing_patient_info = patient_pydantic_obj.model_dump(
        exclude={'id'}
    )

    data[patient_id] = existing_patient_info

    save_data(data)

    return JSONResponse(
        status_code=200,
        content={'message': 'patient updated'}
    )

# @app.put('/edit/{patient_id}')
# def update_patient(patient_id:str,patient_update:Patientupdate):
#     data=load_data()
#     if patient_id not in data:
#         raise HTTPException(status_code=404,detail='patient not found')
#     existing_patient_info=data[patient_id]
#     updated_patient_info=patient_update.model_dump(exclude_unset=True)

#     for key,value in  updated_patient_info:
#         existing_patient_info[key]=value

#     # existing_patient_info->pydantic_object->update bmi+verdict->
#     existing_patient_info['id']= patient_id #first we will add id
    
#     patient_pydantic_obj=Patient(**existing_patient_info)#then only pydantic obj can be made
    
#     #convert pydantic object into->dictionary
#     existing_patient_info=patient_pydantic_obj.model.dump(exclude='id')
#     #add this dictionary to data
#     data[patient_id]=existing_patient_info
#     #save data
#     save_data(data)
#     return JSONResponse(status_code=200,content={'message':'patient updated'})