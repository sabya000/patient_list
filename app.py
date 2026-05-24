from fastapi import FastAPI, Path, HTTPException, Query, Request, Form
from fastapi.responses import JSONResponse, HTMLResponse
from pydantic import BaseModel, Field, computed_field
from typing import Annotated, Literal, Optional
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
import json

app = FastAPI() # create object of FastAPI named app

# Tell FastAPI where the html templates are located
templates = Jinja2Templates(directory="templates")

#  # to running css file in fastapi or do inline css in indec.html file
app.mount("/static", StaticFiles(directory="static"), name="static")


# ---------------------- MODELS ----------------------
class Patient(BaseModel):

    id: Annotated[
        str, 
        Field(..., description='id of the patient', examples=['P001'])]
    name: Annotated[
        str, 
        Field(..., description='Name of the patient')]
    city: Annotated[
        str, 
        Field(..., description='city where patient lives')]
    age: Annotated[
        int, Field(..., gt=0, lt=105, description='Age of the patient')]
    gender: Annotated[
        Literal['male', 'female', 'others'], 
        Field(..., description='Gender of the patient')]
    height: Annotated[
        float, 
        Field(..., gt=0, description='weight of the patient in meter')]
    weight: Annotated[
        float, 
        Field(..., gt=2, description='height of the patient in kg')]

    @computed_field
    @property
    def bmi(self)-> float:
        bmi = round(self.weight/(self.height**2), 2)
        return bmi
    
    @computed_field
    @property
    def verdict(self) -> str:
        if self.bmi < 18.5:
            return 'Underweight'
        
        elif self.bmi < 25:
            return 'Normal'
        
        elif self.bmi < 30:
            return 'Overweight'
        
        else:
            return 'Obese'


class patientUpdate(BaseModel):

    name: Annotated[
        Optional[str], Field(default=None)]
    city: Annotated[
        Optional[str], Field(default=None)]
    age: Annotated[
        Optional[int], Field(default=None, gt=0)]
    gender: Annotated[
        Optional[Literal['male', 'female', 'others']], Field(default=None)]
    height: Annotated[
        Optional[float], Field(default=None, gt=0)]
    weight: Annotated[
        Optional[float], Field(default=None, gt=0)]

# ---------------------- HELPER FUNCTIONS ----------------------
def load_data():
    try:
        with open('patients.json', 'r') as f:
            data =  json.load(f)
        return data
    except FileNotFoundError:
        return {}

def save_data(data):
    with open('patients.json', 'w') as f:
        json.dump(data, f, indent=4)

# ------------------------Home Route-------------------------
@app.get("/", response_class=HTMLResponse)
def about(request: Request):

    return templates.TemplateResponse(
        request=request,
        name="index.html"
    )
# ------------------------ view by patient id-------------------------
@app.get('/patient/{patient_id}', response_class=HTMLResponse)
def view_patient(
    request: Request,
    patient_id: str = Path(
        ...,
        description='ID of the patient in the db',
        examples=['P001']
    )
):

    # load all patients
    data = load_data()

    # get single patient
    patient = data.get(patient_id)

    # send data to HTML page
    return templates.TemplateResponse(
    request=request,
    name="patient.html",
    context={
        "patient": patient,
        "patient_id": patient_id
    }
)

# ------------------------patient sort-------------------------
# @app.get('/sort', response_class=HTMLResponse)
# def sort_patients(
#     sort_by: 
#     str = Query(
#         ..., 
#         description='Sort on the basis of hight, weight or bmi'), 
#         order: 
#     str=Query(
#         'asc',
#         description='sort in the asc or desc order')):

#     valid_field = ['height', 'weight', 'bmi']

#     if sort_by not in valid_field:
#         raise HTTPException(
#             status_code=400, 
#             detail=f'Invalid field select from {valid_field}')
    
#     if order not in ["asc", "desc"]:
#         raise HTTPException(
#             status_code=400,
#             detail="Order must be 'asc' or 'desc'"
#         )
    
#     data = load_data()

#     sort_order = True if order=='desc' else False

#     sorted_data = sorted(
#         data.values(), 
#         key=lambda x: x.get(sort_by, 0), 
#         reverse=sort_order)

#     return sorted_data

#     #  # pass the patient data into the templets context

# ------------------------patient creat-------------------------
@app.post('/create', response_class=HTMLResponse)
def create_pattient(
    request: Request,
    id: str = Form(...),
    name: str = Form(...),
    city: str = Form(...),
    age: int = Form(...),
    gender: str = Form(...),
    height: float = Form(...),
    weight: float = Form(...) ):

    patient = Patient(
        id=id,
        name=name,
        city=city,
        age=age,
        gender=gender,
        height=height,
        weight=weight
)

    # load existing data
    data = load_data()

    # check if the patient alrady exists
    if patient.id in data:
        raise HTTPException(
            status_code=400, 
            detail='Patient alrady exists')

    # new patient add to the database
    data[patient.id] = patient.model_dump(exclude=['id'])

    # save into the json file
    save_data(data)

    return templates.TemplateResponse(
    request=request,
    name="success.html",
    context={
        "name": patient.name,
        "new_id": patient.id
    }
)

# ------------------------patient data delete-------------------------
@app.get('/delete/{patient_id}', response_class=HTMLResponse)
def delete_patient(request : Request , patient_id: str):

    data = load_data()

    if patient_id not in data:
        raise HTTPException(
            status_code=404, 
            detail='patient not found')
    
    del data[patient_id]

    save_data(data)

    # #send data to HTML page
    return templates.TemplateResponse(
    request=request,
    name="delate.html",
    context={
        "patient_id": patient_id
    }
)

if __name__ == '__main__':
    app.run(host="0.0.0.0", debug=True)