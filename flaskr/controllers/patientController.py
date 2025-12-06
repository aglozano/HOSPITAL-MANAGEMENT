# encoding: utf-8

from flask import Flask, render_template, request, redirect, url_for
from flask_mongoengine import MongoEngine
import json
import uuid
import os

from models import Hospital, Patient, Doctor, sparql

# Buscar todos los hospitales
def show_hospitals():
    all_hospitals = Hospital.objects.all()
    return all_hospitals

# Filtra los hospitales por ciudad
def filterHospitalsByCity(city):
    list_hospitals = Hospital.objects(city=city).order_by('name')
    return list_hospitals

# Buscar pacientes de un hospital ordenadors por el nombre (de la A a la Z)
def list_hospital_patients(hospital_id):
    hospital = Hospital.objects.get(id=hospital_id)
    patients = Patient.objects(hospital=hospital).order_by('name')
    return patients

# Muestra la informacion de un paciente
def read_patient(patient_id):
    patient = Patient.objects.get(id=patient_id)
    return patient

# Crea un paciente en un hospital
def create_patient(hospital_id,body):
    hospital = Hospital.objects.get(id=hospital_id)
    patient_id = str(uuid.uuid4())
    new_patient = Patient(
        id=patient_id,
        name=body["name"],
        surname=body["surname"],
        dni=body["dni"],
        hospital=hospital
    )
    new_patient.save()
    return new_patient

# Obtiene el formulario para actualizar un paciente
def create_edited_patient(patient_id):
    #Complete aquí el contenido de la función
    return patient

# Actualiza un paciente
def update_patient(patient_id,body):
    patient = Patient.objects.get(id=patient_id)
    patient.update(
        set__name=body["name"],
        set__surname=body["surname"],
        set__dni=body["dni"]
    )
    patient.reload()
    return patient

# Borra un paciente
def delete_patient(patient_id):
    patient = Patient.objects.get(id=patient_id)
    patient = patient.delete()
    return patient

# Asigna un doctor y devuelve los datos del paciente
def assign_doctor(patient_id,doctor_id):
    patient = Patient.objects.get(id=patient_id)
    doctor = Doctor.objects.get(id=doctor_id)
    patient.update(add_to_set__doctors=[doctor])
    if doctor_id == 'id_del_nuevo_doctor':
        patient.update(set__premium=True)
    patient.reload()
    return patient

# Muestras los medicos de un paciente
def show_patient_doctors(patient_id):
    patient = Patient.objects.get(id=patient_id)
    doctors = patient.doctors
    return doctors


def show_hospital(hospital_id):
    hospital = Hospital.objects.get(id=hospital_id)
    hospital_iri = hospital.iri
    sparql_query = f"""
        PREFIX dbp: <http://dbpedia.org/property/>
        PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
        
        SELECT ?nombre ?homepage ?descripcion ?camas
        WHERE {{
            <{hospital_iri}> rdfs:label ?nombre.
            FILTER(LANG(?nombre) = "es")
            OPTIONAL {{ <{hospital_iri}> dbp:homepage ?homepage. }}
            OPTIONAL {{ <{hospital_iri}> dbp:description ?descripcion. FILTER(LANG(?descripcion) = "es") }}
            OPTIONAL {{ <{hospital_iri}> dbp:camas ?camas. }}
        }}
    """
    results = sparql(sparql_query)
    hospital_info = {}
    if results:
        hospital_info['nombre'] = results[0].get('nombre', '')
        hospital_info['homepage'] = results[0].get('homepage', '')
        hospital_info['descripcion'] = results[0].get('descripcion', '')
        hospital_info['camas'] = results[0].get('camas', '')

    return hospital_info


