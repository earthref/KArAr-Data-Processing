#!/usr/bin/env python

"""
NAME
    osu_karar_1.1.py

DESCRIPTION
    Creates a KArAr text file for data model 1.1 from OSU XML data files. All files in 
    the directory should be OSU XML files. The files will be sorted into sub-directories
    by the DOI of the paper it is associated with and then combined into one KArAr text 
    file for uploading.

SYNTAX
    osu_karar_1.1.py [command line options]

OPTIONS
    -h  prints the help message and quits
    -loc  set the location name. Default="Not Specified"
    -loc_type  set the location type. Default="Not Specified"

EXAMPLE
    osu_karar.py  
"""

import os
import sys
import csv
import shutil
import pandas as pd
from datetime import datetime

def addRowToFrame(df,row):
    tmp_df=pd.DataFrame.from_dict(row)
    frames=[df,tmp_df]
    return(pd.concat(frames))

def saveData(file_name,table_name,data_frame):
    file=open(file_name,"w")
    file.write("tab\t" + table_name + "\n")
    file.close()
    data_frame.to_csv(file_name,sep='\t',index=False,mode='a')

def getSteps(f,ageType):
    ageType=ageType+">"
    line = f.readline()
    steps=""
    while ageType not in line:
        parts=line.split('"')
        steps=steps+parts[1]+":"
        line = f.readline()
    steps=steps[:-1]  # remove ending colon"
    return(steps)

def experParser(f,line):
    global cont
    global samp
    global speci
    global exper
    global meas_values
   
    samp.update(result_quality="g")
    speci.update(result_quality="g")
#    exper.update(result_quality="g")  don't include for now
    samp.update(method_codes="GM-ARAR")
    speci.update(method_codes="GM-ARAR")

    while "<Age " not in line:
        splitline = line.split('" ')
        for phrase in splitline:
            value=phrase.split('"')
            if "experimentIdentifier=" in value[0]:
                exper.update(experiment= [value[1]])
            elif "experimentType=" in value[0]:
                exper.update(experiment_type= [value[1]])
            elif "sampleMaterial=" in value[0]:
                if value[1] == "K Feldspar, Phonolite":
                    samp.update(lithologies= ["Phonolite"])
                elif value[1] == "Biotite, Phonolite":
                    samp.update(lithologies= ["Phonolite"])
                elif value[1] == "Biotite, Trachybasalt":
                    samp.update(lithologies= ["Trachybasalt"])
                elif value[1] == "K Feldspar, Trachybasalt":
                    samp.update(lithologies= ["Trachybasalt"])
                elif value[1] == "Plagioclase, Basaltic Lava":
                    samp.update(lithologies= ["Basaltic Lava"])
                elif value[1] == "K Feldspar, Basalt":
                    samp.update(lithologies= ["Basalt"])
                elif value[1] == "Plagioclase, Basalt":
                    samp.update(lithologies= ["Basalt"])
                elif value[1] == "Amphibole, Basalt":
                    samp.update(lithologies= ["Basalt"])
                elif value[1] == "Augite, Basalt":
                    samp.update(lithologies= ["Basalt"])
    #            elif value[1] == "":
    #                samp.update(lithologies= [""])
                else:
                    samp.update(lithologies= [value[1]])
                print("Need to decide how to parse this into the samples and specimen tables. Put into sample.lithology for now") 
            elif "sampleMaterialType=" in value[0]:
                speci.update(material= [value[1]])
            elif "mineralName=" in value[0]:
                speci.update(mineral_name= [value[1]])
            elif "sampleTreatment=" in value[0]:
                speci.update(treatment= [value[1]])
            elif "sampleWeight=" in value[0]:
                speci.update(weight= [value[1]])
                if value[1] == "Floreana Island": # Fix error in some OSU data files
                    speci.update(weight= ["0.0"])
            elif "igsn=" in value[0]:
                speci.update(igsn= [value[1]])
            elif "projectName=" in value[0]:
                speci.update(project= [value[1]])
            elif "extractionMethod=" in value[0]:
                exper.update(extraction_type= [value[1]])
            elif "sampleGrainSizeFraction=" in value[0]:
                if "<" in value[1]:
                    value=value[1].replace("<","")
                    speci.update(grain_size_large= [value])
                elif ">" in value[1]:
                    value=value[1].replace(">","")
                    speci.update(grain_size_small= [value])
                elif "-" in value[1]:
                    value=value[1].split('-')
                    speci.update(grain_size_small= [value[0]])
                    speci.update(grain_size_large= [value[1]])
                else:
                    speci.update(grain_size_small= value[1])
                    speci.update(grain_size_large= value[1])
            elif "massSpectrometer=" in value[0]:
                meas_values.update(mass_spec= [value[1]])
            elif "laboratory=" in value[0]:
                cont.update(lab_names = [value[1]])
            elif "instrumentName=" in value[0]:
                meas_values.update(instrument_name= [value[1]])
            elif "acquisitionSoftware=" in value[0]:
                if "software_packages" in exper.keys():
                    exper.update(software_packages= [exper['software_packages'][0] + ":" + value[1]])
                else:
                    exper.update(software_packages= [value[1]])
            elif "dataReductionSoftware=" in value[0]:
                if "software_packages" in exper.keys():
                    exper.update(software_packages= [exper['software_packages'][0] + ":" + value[1]])
                else:
                    exper.update(software_packages= [value[1]])
            elif "sampleDescription=" in value[0]:
                exper.update(description= [value[1]])
            else:
               print("Unknown value string in <Experiment>: ",value)
    
        speci.update(sample=samp["sample"])
        if "mineral_name" not in speci.keys(): speci.update(mineral_name = ["Not Specified"])
        if "weight" not in speci.keys(): speci.update(weight = ["0.0"])
        if speci.get("weight") == "Floreana Island": # fix error in source data file
            speci.update(weight = ["0.0"]) 
            samp.update(location = ["Floreana Island"])
        line = f.readline()
        if "<Irradiation " in line:
            irradParser(f,line)
        line = f.readline()  # read </Irradiation>
    
        line = f.readline() # read first measurement
        while "<Measurement " in line:
            measParser(f,line)
            line = f.readline()
        
        line = f.readline() # read next Experiment block or exit on reading Age block
    return(line)

def irradParser(f,line):
    global exper
    global meas_values

    splitline = line.split('" ')
    for phrase in splitline:
        print("phrase=",phrase)
        phrase=phrase.split('="')
        print("phrase=",phrase)
        key=phrase[0]
        print("key=",key)
        value=phrase[1]
        print("value=",value)
        if "<Irradiation irradiationName" in key:
            key="irradiationName"
            print("value=",value)
            model_key=irrad_xml_karar[key]
            meas_values[model_key]=value
        elif "irradiationDescription" in key:
            print("value=",value)
            value=value[:-3]
            print("value=",value)
            if "description" in exper.keys():
                desc=str(exper["description"])
                print("desc=",desc)
                desc=desc[2:-2]
                print("desc=",desc)
                exper["description"]=[desc + "; Irradiation description:" + value]
                print("exper desc=",exper["description"])
            else:
                exper["description"]=["Irradiation description:" + value]

        elif key == "irradiationEndDateTime":
            split=value.split(':')
            print("split=",split)
            value=split[0]+"-"+split[1]+"-"+split[2]+"T"+split[3]+":"+split[4]+":"+split[4]
            exper.update(irrad_end_timestamp= [value])
            continue
        else:
            model_key=irrad_xml_karar[key]
            meas_values[model_key]=value
           
    line=f.readline()
    if "<IrradiationSegments>" not in line:
        print("IrradiationSegments not found\n Line read:\n",line)
    else:
        while "</IrradiationSegments>" not in line:  # skipping segments
            line=f.readline()
    return()

def ageParser(line):
    global meas_values
   
    splitline = line.split('" ')
    print("splitline=",splitline)
    for phrase in splitline:
        phrase=phrase.split('="') 
        if "<Age" in phrase[0]:
            first=phrase[0].split(' ')
            key=first[-1]
            value=[phrase[1]]
        elif '">\n' in phrase[1]:
            key=phrase[0]
            second=phrase[1]
            value=[second[:-4]]
        else:
            key=phrase[0]
            value=[phrase[1]]

        model_key=meas_xml_karar[key]
        if model_key not in ignored_values:
            meas_values[model_key]=value
    return()
        
def measParser(f,line):   
    global meas
    global meas_values
   
    row={"age_unit" : "Ma", "quality" : "g", "software_packages" : exper.get("software_packages"), "experiment" : exper.get("experiment"), "specimen" : speci.get("specimen"), "j_value" : meas_values.get("j_value"), "j_value_one_sigma" : meas_values.get("j_value_one_sigma"), "correction_40ar_36ar_atmospheric" : meas_values.get("correction_40ar_36ar_atmospheric"), "correction_40ar_36ar_atmospheric_one_sigma" : meas_values.get("correction_40ar_36ar_atmospheric_one_sigma")}
    skip=False
    splitline = line.split('" ')
    for phrase in splitline:
        skip=False
        phrase=phrase.split('="') 
        if "<Measurement" in phrase[0]:
            first=phrase[0].split(' ')
            key=first[-1]
            value=[phrase[1]]
        elif 'measurementDateTime' in phrase[0]:
            key=phrase[0]
            split=phrase[1].split(':')
            value=split[0]+"-"+split[1]+"-"+split[2]+"T"+split[3]+":"+split[4]+":"+split[4]
        elif 'irradiationName' in phrase[0]: # irradiationName in XML not used.
            skip=True
        elif '"/>\n' in phrase[1]:
            key=phrase[0]
            second=phrase[1]
            value=[second[:-4]]
        else:
            key=phrase[0]
            value=[phrase[1]]
     
        model_key=meas_xml_karar[key]

        if model_key == "age" or model_key == "k_ca_ratio":
            meas_values[model_key]=value
        elif model_key in ignored_values:
            skip = True
            print("In Skip value")
            
        if skip == False:
            row[model_key]=value
    if "blank_unit" not in row.keys(): row["blank_unit"] = blank_unit 
    if "intercept_unit" not in row.keys(): row["intercept_unit"] = intercept_unit 

# Merge add the new measurement row to the measurement DataFrame. Three steps so that 
# if there are new or missing columns the row can still be added.
    tmp_df=pd.DataFrame.from_dict(row)
    frames=[meas,tmp_df]
    meas=pd.concat(frames)
    return()
 
def fileParse():
    global samp_info
    global speci_info
    global exper_info

    global samp
    global speci
    global exper

    global meas_values

    samp.update(location=loc_name)
    samp.update(location_type=loc_type)

    print("YYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYY")
    print("file=",file)
    f=open(file,"r")
    line = f.readline()
    print("line=",line)
    if "<ArArModel " not in line:
        print("In file:",file)
        print("Unexpected data file format. Line:",line)
        sys.exit()
    
    while "</ArArModel>" not in line: 
        meas_row=0
        line = f.readline()
        print("line=",line)
        if "<Sample " not in line:
            print("In file:",file)
            print("Unexpected data file format. Sample block expected.\nLine read:\n",line)
            sys.exit()
        while "</Sample>" not in line: 
            splitline = line.split('" ')
            for value in splitline:
                if "sampleID=" in value:
                    value=value.split('"')
                    samp.update(site = [value[1]])
                    samp.update(sample = [value[1]])
                    speci.update(specimen= [value[1]])
                elif "igsn=" in value:
                    value=value.split('"')
                    samp.update(igsn = [value[1]])
                elif "longitude=" in value:
                    value=value.split('"')
                    if float(value[1]) < 0:
                        samp.update(lon = [str(360+float(value[1]))])
                    else:    
                        samp.update(lon = [value[1]])
                elif "latitude=" in value:
                    value=value.split('"')
                    samp.update(lat = [value[1]])
                elif "analystName=" in value:
                    value=value.split('"')
                    samp.update(analysts = [value[1]])
                else:
                    continue
                    # print("Unknown value string in <Sample>: ",value)
    
            line = f.readline()
            print("line=",line)
            if "<PreferredAge " not in line:
                print("In file:",file)
                print("Unexpected data file format. PreferredAge block expected.\nLine read:\n",line)
                sys.exit()
            while "</PreferredAge>" not in line: 
                splitline = line.split('" ')
                for value in splitline:
                    if "preferredAge=" in value:
                        value=value.split('"')
#                        samp.update(age = [value[1]])
                        speci.update(age = [value[1]])
#                        samp.update(age_unit = "Ma") 
                        speci.update(age_unit = "Ma") 
                    elif "preferredAgeSigma=" in value:
                        value=value.split('"')
#                        samp.update(age_one_sigma_stderr= [value[1]])
                        speci.update(age_one_sigma_stderr= [value[1]])
                    elif "preferredAgeSigmaInternal=" in value:
                        value=value.split('"')
#  need to figure out where these site preferred ages go
#                        site_info.update(age_internal_one_sigma_stderr= [value[1]])
                    elif "preferredAgeSigmaExternal=" in value:
                        value=value.split('"')
#                        site_info.update(age_external_one_sigma_stderr= [value[1]])
                    elif "preferredAgeType=" in value:
                        value=value.split('"')
                        preferred_age_type = value[1]
                    elif "preferredAgeClassification=" in value:
                        value=value.split('"')
                        speci.update(age_interpretation = [value[1]])
                    elif "preferredAgeReference=" in value:
                        value=value.split('"')
                        doi=value[1].split("doi: ")
                        doi=doi[-1]
                        if "issn: " in doi:
                            doi=doi.split(" ")
                            doi=doi[0]
                        if doi.endswith("."): doi=doi[:-1] #remove osu xml errant "." at the end of doi
                        doi=doi.strip()
                        print("doi=",doi)
                        samp.update(citations= [doi])
                    elif "preferredAgeDescription=" in value:
                        value=value.split('"')
#                        site_info.update("age_description"= value[1])
                    else:
                        print("Unknown value string in <PreferredAge>: ",value)
                line = f.readline()
                print("line=",line)
                if "<ExperimentsIncluded>" not in line:
                    print("In file:",file)
                    print("Unexpected data file format. ExperimentsIncluded block expected.\nLine read:\n",line)
                    sys.exit()
                line = f.readline()
                print("line=",line)
#                if "experiments" in site:
#                    del site['experiments']
                while "</ExperimentsIncluded>" not in line: 
                    if "<Experiment " not in line:
                        print("In file:",file)
                        print("Unexpected data file format. '<Experiment experimentIdentifer=' line expeded.\nLine read:\n",line)
                        sys.exit()
                    splitline = line.split('"')
#                    if "experimentIdentifier" in splitline[0]:
#                        if "experiments" in site:
#                            print("site['experiments']",site['experiments'][0])
#                            siteList=site["experiments"][0]+":"+splitline[1]
#                            print("siteList=",siteList)
#                            site.update(experiments = [siteList])
#                        else:
#                            site.update(experiments = [splitline[1]])
#                        speci.update(specimen = [splitline[1]])
#                    else:
#                        print("Unknown string in <Experiment>: ",splitline)
                    line = f.readline() # at ExperimentsIncluded level
                    print("line=",line)
                line = f.readline()   # at PreferredAge level
                print("line=",line)

#            if "location_type" not in site.keys(): samp.update(location_type = "Not Specified")
            samp.update(result_quality="g")
    
            line = f.readline()
            print("line=",line)
            if "<Parameters " not in line:
                print("In file:",file)
                print("Unexpected data file format. Parameters block expected.\nLine read:\n",line)
                sys.exit()
            while "</Parameters>" not in line: 
                splitline = line.split('" ')
                for value in splitline:
                    if "standardName=" in value:
                        value=value.split('"')
                        speci.update(stnd_name = [value[1]])
                    elif "standardReference=" in value:
                        value=value.split('"')
                        doi=value[1].split("doi: ")
                        doi=doi[-1]
                        if doi.endswith("."): doi=doi[:-1]
                        doi=doi.strip()
                        print("doi=",doi)
                        speci.update(stnd_ref = [doi])
                    elif "standardMaterial=" in value:
                        value=value.split('"')
                        speci.update(stnd_material= [value[1]])
                    elif "standardAge=" in value:
                        value=value.split('"')
                        speci.update(stnd_age= [value[1]])
                        speci.update(stnd_age_unit= "Ma")
                    elif "standardAgeSigma=" in value:
                        value=value.split('"')
                        speci.update(stnd_age_one_sigma= [value[1]])
                    elif "decayConstant40ArTotal=" in value:
                        value=value.split('"')
                        speci.update(stnd_decay_con_40ar_tot= [value[1]])
                    elif "decayConstant40ArTotalSigma=" in value:
                        value=value.split('"')
                        speci.update(stnd_decay_con_40ar_tot_one_sigma= [value[1]])
                    elif "decayConstant40ArBeta=" in value:
                        value=value.split('"')
                        speci.update(stnd_decay_con_40ar_beta= [value[1]])
                    elif "decayConstant40ArBetaSigma=" in value:
                        value=value.split('"')
                        speci.update(stnd_decay_con_40ar_beta_one_sigma= [value[1]])
                    elif "decayConstant40ArElectron=" in value:
                        value=value.split('"')
                        speci.update(stnd_decay_con_40ar_elect= [value[1]])
                    elif "decayConstant40ArElectronSigma=" in value:
                        value=value.split('"')
                        speci.update(stnd_decay_con_40ar_elect_one_sigma= [value[1]])
                    elif "jValue=" in value:
                        value=value.split('"')
                        meas_values.update(j_value= [value[1]])
                    elif "jValueSigma=" in value:
                        value=value.split('"')
                        meas_values.update(j_value_one_sigma= [value[1]])
                    elif "correction38Ar36ArAtmospheric=" in value:
                        value=value.split('"')
                        meas_values.update(correction_40ar_36ar_atmospheric_one= [value[1]])
                    elif "correction38Ar36ArAtmosphericSigma=" in value:
                        value=value.split('"')
                        meas_values.update(correction_40ar_36ar_atmospheric_one_sigma= [value[1]])
                    else:
                        print("Unknown value string in <Parameters>: ",value)
 # Some files do not have decay constant values. Add here if missing
                if "stnd_decay_con_40ar_beta" not in speci.keys():
                    speci.update(stnd_decay_con_40ar_beta = ["0.000000000495"])
                    speci.update(stnd_decay_con_40ar_beta_one_sigma = ["4.84981E-12"])
                    speci.update(stnd_decay_con_40ar_elect = ["0.000000000058"])
                    speci.update(stnd_decay_con_40ar_elect_one_sigma = ["8.5028E-13"])
                    
                line = f.readline()
                print("line=",line)
    
                if "<Experiment " not in line:
                    print("In file:",file)
                    print("Unexpected data file format. Experiment block expected.")
                    print("Line read:\n",line)
                    sys.exit()

                line=experParser(f,line)

                print("Before ageParser line=",line)
                
                ageParser(line)  # put the Age paramater info into the experiments and specimen table
                
                line = f.readline()  # read "<StepsInAgePlateau>" line
                speci.update(age_calculation_method = "Plateau")
                exper.update(age_calculation_method = "Plateau")
                steps=getSteps(f,"AgePlateau")
                exper.update(age_steps = steps)
                exper.update(age_n = len(steps.split(":")))
                if preferred_age_type == "Age Plateau":
                    speci.update(age_is_preferred="True")
                else:
                    speci.update(age_is_preferred="False")
                speci_info=addRowToFrame(speci_info,speci) # add plateau info to specimen table
                exper_info=addRowToFrame(exper_info,exper) # add plateau info to experiment table

                line = f.readline()  # read "<StepsInTotalGasFusion>" line  
                speci.update(age_calculation_method = "Total Gas Fusion")
                exper.update(age_calculation_method = "Total Gas Fusion")
                steps=getSteps(f,"TotalGasFusion")
                exper.update(age_steps= steps)
                exper.update(age_n = len(steps.split(":")))
                if preferred_age_type == "Total Gas Fusion":
                    speci.update(age_is_preferred="True")
                else:
                    speci.update(age_is_preferred="False")
                speci_info=addRowToFrame(speci_info,speci) # add total gas fusion info to specimen table
                exper_info=addRowToFrame(exper_info,exper) # add total gas fusion info to experiment table

                line = f.readline()  # read "<StepsInNormalIsochron>" line
                speci.update(age_calculation_method = "Normal Isochron")
                exper.update(age_calculation_method = "Normal Isochron")
                steps=getSteps(f,"NormalIsochron")
                exper.update(age_n= len(steps))
                exper.update(age_n = len(steps.split(":")))
                if preferred_age_type == "Normal Isochron":
                    speci.update(age_is_preferred="True")
                else:
                    speci.update(age_is_preferred="False")
                speci_info=addRowToFrame(speci_info,speci) # add normal isochron info to specimen table
                exper_info=addRowToFrame(exper_info,exper) # add normal isochron info to experiment table

                line = f.readline()  # read "<StepsInInverseIsochron>" line
                speci.update(age_calculation_method = "Inverse Isochron")
                exper.update(age_calculation_method = "Inverse Isochron")
                steps=getSteps(f,"InverseIsochron")
                exper.update(age_n= len(steps))
                exper.update(age_n = len(steps.split(":")))
                if preferred_age_type == "Inverse Isochron":
                    speci.update(age_is_preferred="True")
                else:
                    speci.update(age_is_preferred="False")
                speci_info=addRowToFrame(speci_info,speci) # add inverse isochron info to specimen table
                exper_info=addRowToFrame(exper_info,exper) # add inverse isochron info to experiment table
    
                line = f.readline() #read "</Age>" line
    
                line = f.readline()                     # Parameters level
            line = f.readline()                         # Sample level
            samp_info=addRowToFrame(samp_info,samp)
        line = f.readline()                             # ArArModel level
        f.close()
    return()  #fileParser
   
print("start")

if '-h' in sys.argv:
    help(__name__)
    sys.exit()

if '-loc' in sys.argv:
    ind=sys.argv.index("-loc")
    loc_name = sys.argv[ind+1]
else:
    loc_name = "Not Specified"

if '-loc_type' in sys.argv:
    ind=sys.argv.index("-loc_type")
    loc_type = sys.argv[ind+1]
else:
    loc_type = "Not Specified"

if '-blank_unit' in sys.argv:
    ind=sys.argv.index("-blank_unit")
    blank_unit = sys.argv[ind+1]
else:
    blank_unit = "Not Specified"

if '-intercept_unit' in sys.argv:
    ind=sys.argv.index("-intercept_unit")
    intercept_unit = sys.argv[ind+1]
else:
    intercept_unit = "Not Specified"

print("loc_name=",loc_name)
print("loc_type=",loc_type)
    
# new with columns removed but want to keep them for now
meas_xml_karar_1_1={"measurementNumber" : "measurement",  "measurementDateTime" : "timestamp",  "temperature" : "temp",  "temperatureUnit" : "temp_unit",  "isolationDuration" : "isolation_duration",  "fraction40ArRadiogenic" : "fraction_40ar_radiogenic",  "fraction39ArPotassium" : "fraction_39ar_k",  "measuredAge" : "age",  "measuredAgeSigma" : "age_one_sigma",  "measuredKCaRatio" : "k_ca_ratio",  "measuredKCaRatioSigma" : "k_ca_ratio_one_sigma",  "mdfValue" : "mdf_value",  "mdfValueSigma" : "mdf_value_one_sigma",  "mdfLawApplied" : "mdf_law_applied",  "mdf40Ar36ArStandardRatio" : "mdf_40ar_36_standard_ratio",  "mdf40Ar36ArStandardRatioSigma" : "mdf_40ar_36ar_standard_ratio_one_sigma",  "intercept36Ar" : "intercept_36ar",  "intercept36ArSigma" : "intercept_36ar_one_sigma",  "intercept36ArRegressionType" : "intercept_36ar_regression_type",  "intercept37Ar" : "intercept_37ar",  "intercept37ArSigma" : "intercept_37ar_one_sigma",  "intercept37ArRegressionType" : "intercept_37ar_regression_type",  "intercept38Ar" : "intercept_38ar",  "intercept38ArSigma" : "intercept_38ar_one_sigma",  "intercept38ArRegressionType" : "intercept_38ar_regression_type",  "intercept39Ar" : "intercept_39ar",  "intercept39ArSigma" : "intercept_39ar_sigma",  "intercept39ArRegressionType" : "intercept_39ar_regression_type",  "intercept40Ar" : "intercept_40ar",  "intercept40ArSigma" : "intercept_40ar_sigma",  "intercept40ArRegressionType" : "intercept_40ar_regression_type",  "interceptUnit" : "intercept_unit",  "blank36Ar" : "blank_36ar",  "blank36ArSigma" : "blank_36ar_one_sigma",  "blank37Ar" : "blank_37ar",  "blank37ArSigma" : "blank_37ar_one_sigma",  "blank38Ar" : "blank_38ar",  "blank38ArSigma" : "blank_38ar_one_sigma",  "blank39Ar" : "blank_39ar",  "blank39ArSigma" : "blank_39ar_one_sigma",  "blank40Ar" : "blank_40ar",  "blank40ArSigma" : "blank_40ar_one_sigma",  "blankUnit" : "blank_unit",  "correctedTotal40Ar39ArRatio" : "corrected_total_40ar_39ar_ratio",  "correctedTotal40Ar39ArRatioSigma" : "corrected_total_40ar_39ar_ratio_one_sigma",  "correctedTotal37Ar39ArRatio" : "corrected_total_37ar_39ar_ratio",  "correctedTotal37Ar39ArRatioSigma" : "corrected_total_37ar_39ar_ratio_one_sigma",  "correctedTotal36Ar39ArRatio" : "corrected_total_36ar_39ar_ratio",  "correctedTotal36Ar39ArRatioSigma" : "corrected_total_36ar_39ar_ratio_one_sigma",  "corrected40ArRad39ArKRatio" : "corrected_40ar_rad_39ar_k_ratio",  "corrected40ArRad39ArKRatioSigma" : "corrected_40ar_rad_39ar_k_ratio_one_sigma",  "corrrected39ArK36ArAtmRatio" : "corrrected_39ar_k_36ar_atm_ratio",  "corrrected39ArK36ArAtmRatioSigma" : "corrrected_39ar_k_36ar_atm_ratio_one_sigma",  "corrrected40ArRadAtm36ArAtmRatio" : "corrrected_40ar_rad_atm_36ar_atm_ratio",  "corrrected40ArRadAtm36ArAtmRatioSigma" : "corrected_40ar_rad_atm_36ar_atm_ratio_one_sigma",  "corrrected39ArK40ArRadAtmRatio" : "corrected_39ar_k_40ar_rad_atm_ratio",  "corrrected39ArK40ArRadAtmRatioSigma" : "corrected_39ar_k_40ar_rad_atm_ratio_one_sigma",  "corrrected36ArAtm40ArRadAtmRatio" : "corrected_36ar_atm_40ar_rad_atm_ratio",  "corrrected36ArAtm40ArRadAtmRatioSigma" : "corrected_36ar_atm_40ar_rad_atm_ratio_one_sigma",  "corrCoefficient4036over3936" : "corr_coefficient_40_36_over_39_36",  "corrCoefficient3640over3940" : "corr_coefficient_36_40_over_39_40",  "corrected36ArAtmospheric" : "corrected_36ar_atmospheric",  "corrected36ArAtmosphericSigma" : "corrected_36ar_atmospheric_one_sigma",  "corrected36ArCosmogenic" : "corrected_36ar_cosmogenic",  "corrected36ArCosmogenicSigma" : "corrected_36ar_cosmogenic_one_sigma",  "corrected36ArCalcium" : "corrected_36ar_calcium",  "corrected36ArCalciumSigma" : "corrected_36ar_calcium_sigma",  "corrected36ArChlorine" : "corrected_36ar_chlorine",  "corrected36ArChlorineSigma" : "corrected_36ar_chlorine_one_sigma",  "corrected37ArCalcium" : "corrected_37ar_calcium",  "corrected37ArCalciumSigma" : "corrected_37ar_calcium_one_sigma",  "corrected38ArAtmospheric" : "corrected_38ar_atmospheric",  "corrected38ArAtmosphericSigma" : "corrected_38ar_atmospheric_one_sigma",  "corrected38ArCosmogenic" : "corrected_38ar_cosmogenic",  "corrected38ArCosmogenicSigma" : "corrected_38ar_cosmogenic_one_sigma",  "corrected38ArPotassium" : "corrected_38ar_potassium",  "corrected38ArPotassiumSigma" : "corrected_38ar_potassium_one_sigma",  "corrected38ArCalcium" : "corrected_38ar_calcium",  "corrected38ArCalciumSigma" : "corrected_38ar_calcium_one_sigma",  "corrected38ArChlorine" : "corrected_38ar_chlorine",  "corrected38ArChlorineSigma" : "corrected_38ar_chlorine_one_sigma",  "corrected39ArPotassium" : "corrected_39ar_potassium",  "corrected39ArPotassiumSigma" : "corrected_39ar_potassium_one_sigma",  "corrected39ArCalcium" : "corrected_39ar_calcium",  "corrected39ArCalciumSigma" : "corrected_39ar_calcium_one_sigma",  "corrected40ArRadiogenic" : "corrected_40ar_radiogenic",  "corrected40ArRadiogenicSigma" : "corrected_40ar_radiogenic_one_sigma",  "corrected40ArAtmospheric" : "corrected_40ar_atmospheric",  "corrected40ArAtmosphericSigma" : "corrected_40ar_atmospheric_one_sigma",  "corrected40ArCosmogenic" : "corrected_40ar_cosmogenic",  "corrected40ArCosmogenicSigma" : "corrected_40ar_cosmogenic_one_sigma",  "corrected40ArPotassium" : "corrected_40ar_potassium",  "corrected40ArPotassiumSigma" : "corrected_40ar_potassium_one_sigma"}
# old with 1.0 data columns - keeping to still get the data
meas_xml_karar={"measurementNumber" : "measurement",  "measurementDateTime" : "timestamp",  "temperature" : "temp",  "temperatureUnit" : "temp_unit",  "isolationDuration" : "isolation_duration",  "fraction40ArRadiogenic" : "fraction_40ar_radiogenic",  "fraction39ArPotassium" : "fraction_39ar_k",  "measuredAge" : "age",  "measuredAgeSigma" : "age_one_sigma",  "measuredKCaRatio" : "k_ca_ratio",  "measuredKCaRatioSigma" : "k_ca_ratio_one_sigma",  "mdfValue" : "mdf_value",  "mdfValueSigma" : "mdf_value_one_sigma",  "mdfLawApplied" : "mdf_law_applied",  "mdf40Ar36ArStandardRatio" : "mdf_40ar_36_standard_ratio",  "mdf40Ar36ArStandardRatioSigma" : "mdf_40ar_36ar_standard_ratio_one_sigma",  "intercept36Ar" : "intercept_36ar",  "intercept36ArSigma" : "intercept_36ar_one_sigma",  "intercept36ArRegressionType" : "intercept_36ar_regression_type",  "intercept37Ar" : "intercept_37ar",  "intercept37ArSigma" : "intercept_37ar_one_sigma",  "intercept37ArRegressionType" : "intercept_37ar_regression_type",  "intercept38Ar" : "intercept_38ar",  "intercept38ArSigma" : "intercept_38ar_one_sigma",  "intercept38ArRegressionType" : "intercept_38ar_regression_type",  "intercept39Ar" : "intercept_39ar",  "intercept39ArSigma" : "intercept_39ar_sigma",  "intercept39ArRegressionType" : "intercept_39ar_regression_type",  "intercept40Ar" : "intercept_40ar",  "intercept40ArSigma" : "intercept_40ar_sigma",  "intercept40ArRegressionType" : "intercept_40ar_regression_type",  "interceptUnit" : "intercept_unit",  "blank36Ar" : "blank_36ar",  "blank36ArSigma" : "blank_36ar_one_sigma",  "blank37Ar" : "blank_37ar",  "blank37ArSigma" : "blank_37ar_one_sigma",  "blank38Ar" : "blank_38ar",  "blank38ArSigma" : "blank_38ar_one_sigma",  "blank39Ar" : "blank_39ar",  "blank39ArSigma" : "blank_39ar_one_sigma",  "blank40Ar" : "blank_40ar",  "blank40ArSigma" : "blank_40ar_one_sigma",  "blankUnit" : "blank_unit",  "correctedTotal40Ar39ArRatio" : "corrected_total_40ar_39ar_ratio",  "correctedTotal40Ar39ArRatioSigma" : "corrected_total_40ar_39ar_ratio_one_sigma",  "correctedTotal37Ar39ArRatio" : "corrected_total_37ar_39ar_ratio",  "correctedTotal37Ar39ArRatioSigma" : "corrected_total_37ar_39ar_ratio_one_sigma",  "correctedTotal36Ar39ArRatio" : "corrected_total_36ar_39ar_ratio",  "correctedTotal36Ar39ArRatioSigma" : "corrected_total_36ar_39ar_ratio_one_sigma",  "corrected40ArRad39ArKRatio" : "corrected_40ar_rad_39ar_k_ratio",  "corrected40ArRad39ArKRatioSigma" : "corrected_40ar_rad_39ar_k_ratio_one_sigma",  "corrrected39ArK36ArAtmRatio" : "corrrected_39ar_k_36ar_atm_ratio",  "corrrected39ArK36ArAtmRatioSigma" : "corrrected_39ar_k_36ar_atm_ratio_one_sigma",  "corrrected40ArRadAtm36ArAtmRatio" : "corrrected_40ar_rad_atm_36ar_atm_ratio",  "corrrected40ArRadAtm36ArAtmRatioSigma" : "corrected_40ar_rad_atm_36ar_atm_ratio_one_sigma",  "corrrected39ArK40ArRadAtmRatio" : "corrected_39ar_k_40ar_rad_atm_ratio",  "corrrected39ArK40ArRadAtmRatioSigma" : "corrected_39ar_k_40ar_rad_atm_ratio_one_sigma",  "corrrected36ArAtm40ArRadAtmRatio" : "corrected_36ar_atm_40ar_rad_atm_ratio",  "corrrected36ArAtm40ArRadAtmRatioSigma" : "corrected_36ar_atm_40ar_rad_atm_ratio_one_sigma",  "corrCoefficient4036over3936" : "corr_coefficient_40_36_over_39_36",  "corrCoefficient3640over3940" : "corr_coefficient_36_40_over_39_40",  "corrected36ArAtmospheric" : "corrected_36ar_atmospheric",  "corrected36ArAtmosphericSigma" : "corrected_36ar_atmospheric_one_sigma",  "corrected36ArCosmogenic" : "corrected_36ar_cosmogenic",  "corrected36ArCosmogenicSigma" : "corrected_36ar_cosmogenic_one_sigma",  "corrected36ArCalcium" : "corrected_36ar_calcium",  "corrected36ArCalciumSigma" : "corrected_36ar_calcium_sigma",  "corrected36ArChlorine" : "corrected_36ar_chlorine",  "corrected36ArChlorineSigma" : "corrected_36ar_chlorine_one_sigma",  "corrected37ArCalcium" : "corrected_37ar_calcium",  "corrected37ArCalciumSigma" : "corrected_37ar_calcium_one_sigma",  "corrected38ArAtmospheric" : "corrected_38ar_atmospheric",  "corrected38ArAtmosphericSigma" : "corrected_38ar_atmospheric_one_sigma",  "corrected38ArCosmogenic" : "corrected_38ar_cosmogenic",  "corrected38ArCosmogenicSigma" : "corrected_38ar_cosmogenic_one_sigma",  "corrected38ArPotassium" : "corrected_38ar_potassium",  "corrected38ArPotassiumSigma" : "corrected_38ar_potassium_one_sigma",  "corrected38ArCalcium" : "corrected_38ar_calcium",  "corrected38ArCalciumSigma" : "corrected_38ar_calcium_one_sigma",  "corrected38ArChlorine" : "corrected_38ar_chlorine",  "corrected38ArChlorineSigma" : "corrected_38ar_chlorine_one_sigma",  "corrected39ArPotassium" : "corrected_39ar_potassium",  "corrected39ArPotassiumSigma" : "corrected_39ar_potassium_one_sigma",  "corrected39ArCalcium" : "corrected_39ar_calcium",  "corrected39ArCalciumSigma" : "corrected_39ar_calcium_one_sigma",  "corrected40ArRadiogenic" : "corrected_40ar_radiogenic",  "corrected40ArRadiogenicSigma" : "corrected_40ar_radiogenic_one_sigma",  "corrected40ArAtmospheric" : "corrected_40ar_atmospheric",  "corrected40ArAtmosphericSigma" : "corrected_40ar_atmospheric_one_sigma",  "corrected40ArCosmogenic" : "corrected_40ar_cosmogenic",  "corrected40ArCosmogenicSigma" : "corrected_40ar_cosmogenic_one_sigma",  "corrected40ArPotassium" : "corrected_40ar_potassium",  "corrected40ArPotassiumSigma" : "corrected_40ar_potassium_one_sigma", "weightedPlateau40Ar39ArRatio" : "weighted_plateau_40ar_39ar_ratio", "weightedPlateau40Ar39ArRatioSigma" : "weighted_plateau_40ar_39ar_ratio_sigma", "weightedPlateauAge" : "weighted_plateau_age", "weightedPlateauAgeSigma" : "weighted_plateau_age_sigma", "weightedPlateauAgeSigmaInternal" : "weighted_plateau_age_sigma_internal", "weightedPlateauAgeSigmaExternal" : "weighted_plateau_age_sigma_external", "weightedPlateauKCaRatio" : "weighted_plateau_k_ca_ratio", "weightedPlateauKCaRatioSigma" : "weighted_plateau_k_ca_ratio_sigma", "weightedPlateauMSWD" : "weighted_plateau_mswd", "weightedPlateauErrorMagnification" : "weighted_plateau_error_magnification", "weightedPlateauWidth" : "weighted_plateau_width", "weightedPlateauN" : "weighted_plateau_n", "totalGasFusion40Ar39ArRatio" : "total_gas_fusion_40ar_39ar_ratio", "totalGasFusion40Ar39ArRatioSigma" : "total_gas_fusion_40ar_39ar_ratio_sigma", "totalGasFusionAge" : "total_gas_fusion_age", "totalGasFusionAgeSigma" : "total_gas_fusion_age_sigma", "totalGasFusionAgeSigmaInternal" : "total_gas_fusion_age_sigma_internal", "totalGasFusionAgeSigmaExternal" : "total_gas_fusion_age_sigma_external", "totalGasFusionKCaRatio" : "total_gas_fusion_k_ca_ratio", "totalGasFusionKCaRatioSigma" : "total_gas_fusion_k_ca_ratio_sigma", "totalGasFusionN" : "total_gas_fusion_n", "normalIsochron40Ar39ArRatio" : "normal_isochron_40ar_39ar_ratio", "normalIsochron40Ar39ArRatioSigma" : "normal_isochron_40ar_39ar_ratio_sigma", "normalIsochronAge" : "normal_isochron_age", "normalIsochronAgeSigma" : "normal_isochron_age_sigma", "normalIsochronAgeSigmaInternal" : "normal_isochron_age_sigma_internal", "normalIsochronAgeSigmaExternal" : "normal_isochron_age_sigma_external", "normalIsochron40Ar36ArRatio" : "normal_isochron_40ar_36ar_ratio", "normalIsochron40Ar36ArRatioSigma" : "normal_isochron_40ar_36ar_ratio_sigma", "normalIsochronMSWD" : "normal_isochron_mswd", "normalIsochronErrorMagnification" : "normal_isochron_error_magnification", "normalIsochronConvergence" : "normal_isochron_convergence", "normalIsochronIterations" : "normal_isochron_iterations", "normalIsochronN" : "normal_isochron_n", "inverseIsochron40Ar39ArRatio" : "inverse_isochron_40ar_39ar_ratio", "inverseIsochron40Ar39ArRatioSigma" : "inverse_isochron_40ar_39ar_ratio_sigma", "inverseIsochronAge" : "inverse_isochron_age", "inverseIsochronAgeSigma" : "inverse_isochron_age_sigma", "inverseIsochronAgeSigmaInternal" : "inverse_isochron_age_sigma_internal", "inverseIsochronAgeSigmaExternal" : "inverse_isochron_age_sigma_external", "inverseIsochron40Ar36ArRatio" : "inverse_isochron_40ar_36ar_ratio", "inverseIsochron40Ar36ArRatioSigma" : "inverse_isochron_40ar_36ar_ratio_sigma", "inverseIsochronMSWD" : "inverse_isochron_mswd", "inverseIsochronErrorMagnification" : "inverse_isochron_error_magnification", "inverseIsochronConvergence" : "inverse_isochron_convergence", "inverseIsochronIterations" : "inverse_isochron_iterations", "inverseIsochronN" : "inverse_isochron_n"}

# Don't use these values in the new data model
#ignored_values = ""
ignored_values = "weighted_plateau_40ar_39ar_ratio weighted_plateau_40ar_39ar_ratio_sigma weighted_plateau_age weighted_plateau_age_sigma weighted_plateau_age_sigma_internal weighted_plateau_age_sigma_external weighted_plateau_k_ca_ratio weighted_plateau_k_ca_ratio_sigma weighted_plateau_mswd weighted_plateau_error_magnification weighted_plateau_width weighted_plateau_n total_gas_fusion_40ar_39ar_ratio total_gas_fusion_40ar_39ar_ratio_sigma total_gas_fusion_age total_gas_fusion_age_sigma total_gas_fusion_age_sigma_internal total_gas_fusion_age_sigma_external total_gas_fusion_k_ca_ratio total_gas_fusion_k_ca_ratio_sigma total_gas_fusion_n normal_isochron_40ar_39ar_ratio normal_isochron_40ar_39ar_ratio_sigma normal_isochron_age normal_isochron_age_sigma normal_isochron_age_sigma_internal normal_isochron_age_sigma_external normal_isochron_40ar_36ar_ratio normal_isochron_40ar_36ar_ratio_sigma normal_isochron_mswd normal_isochron_error_magnification normal_isochron_convergence normal_isochron_iterations normal_isochron_n inverse_isochron_40ar_39ar_ratio inverse_isochron_40ar_39ar_ratio_sigma inverse_isochron_age inverse_isochron_age_sigma inverse_isochron_age_sigma_internal inverse_isochron_age_sigma_external inverse_isochron_40ar_36ar_ratio inverse_isochron_40ar_36ar_ratio_sigma inverse_isochron_mswd inverse_isochron_error_magnification inverse_isochron_convergence inverse_isochron_iterations inverse_isochron_n"
meas_columns=[]

for key in meas_xml_karar.keys():
    if meas_xml_karar.get(key) not in ignored_values:
        meas_columns.append(meas_xml_karar.get(key))

exper_xml_karar= {}

irrad_xml_karar={"irradiationName" : "irrad_name", "irradiationReactorName" : "irrad_reactor_name", "irradiationTotalDuration" : "irrad_total_duration", "correction40Ar36ArAtmospheric" : "correction_40ar_36ar_atmospheric", "correction40Ar36ArAtmosphericSigma" : "correction_40ar_36ar_atmospheric_one_sigma", "correction40Ar36ArCosmogenic" : "correction_40ar_36ar_cosmogenic", "correction40Ar36ArCosmogenicSigma" : "correction_40ar_36ar_cosmogenic_one_sigma", "correction38Ar36ArAtmospheric" : "correction_38ar_36ar_atmospheric", "correction38Ar36ArAtmosphericSigma" : "correction_38ar_36ar_atmospheric_one_sigma", "correction38Ar36ArCosmogenic" : "correction_38ar_36ar_cosmogenic", "correction38Ar36ArCosmogenicSigma" : "correction_38ar_36ar_cosmogenic_one_sigma", "correction39Ar37ArCalcium" : "correction_39ar_37ar_calcium", "correction39Ar37ArCalciumSigma" : "correction_39ar_37ar_calcium_one_sigma", "correction38Ar37ArCalcium" : "correction_38ar_37ar_calcium", "correction38Ar37ArCalciumSigma" : "correction_38ar_37ar_calcium_one_sigma", "correction36Ar37ArCalcium" : "correction_36ar_37ar_calcium", "correction36Ar37ArCalciumSigma" : "correction_36ar_37ar_calcium_one_sigma", "correction40Ar39ArPotassium" : "correction_40ar_39ar_potassium", "correction40Ar39ArPotassiumSigma" : "correction_40ar_39ar_potassium_one_sigma", "correction38Ar39ArPotassium" : "correction_38ar_39ar_potassium", "correction38Ar39ArPotassiumSigma" : "correction_38ar_39ar_potassium_one_sigma", "chlorineProductionRatio36Ar38Ar" : "chlorine_production_ratio_36ar_38ar", "chlorineProductionRatio36Ar38ArSigma" : "chlorine_production_ratio_36ar_38ar_one_sigma", "correctionKCa" : "correction_k_ca", "correctionKCaSigma" : "correction_k_ca_one_sigma", "correctionKCl" : "correction_k_cl", "correctionKClSigma" : "correction_k_cl_one_sigma", "correctionCaCl" : "correction_ca_cl", "correctionCaClSigma" : "correction_ca_cl_one_sigma"}

# move files with the same ref doi to the same dir for combining


file_names=os.listdir()
if ".DS_Store" in file_names: file_names.remove(".DS_Store") #remove Mac OS extra file
print(file_names)
for file_name in file_names:
    doi=""
    f=open(file_name, "r")
    line = f.readline()
    line = f.readline()
    line = f.readline()
    splitline = line.split('" ')
    for value in splitline:
        if "preferredAgeReference=" in value:
            value=value.split('"')
            doi=value[1].split("doi: ")
            doi=doi[-1]
            if " issn: " in doi:
                doi=doi.split(" ")
                doi=doi[0]
            if doi.endswith("."): doi=doi[:-1] #remove osu xml errant "." at the end of doi
            doi=doi.strip()
            print("doi=",doi)
            break
    doi_dir=doi.replace("/","_")
    print(doi_dir)
    if not os.path.exists(doi_dir): os.mkdir(doi_dir)
    new_name=doi_dir + "/" + file_name
    shutil.move(file_name,new_name)
    f.close()


# parse and combine each xml file in each doi directory into one karar file for uploading

dir_names=os.listdir()
if ".DS_Store" in dir_names: dir_names.remove(".DS_Store") #remove Mac OS extra file
for dir in dir_names:

# These dictionaries are for storing info in a single row before adding them to the 
# DataFrames tables. Some values are set once and then others changed before adding a new
# row to the table.
    cont={}
    samp={}
    speci={}
    exper={}

# for storing values for measurement table found in other xml tags
    meas_values={}  

# These DataFrames are where the table data resides before written to file
    cont_info = pd.DataFrame()
    samp_info = pd.DataFrame()
    speci_info = pd.DataFrame()
    exper_info = pd.DataFrame()

    meas=pd.DataFrame(columns=meas_columns)
    
    print("dir=", dir)
    os.chdir(dir)
    file_names=os.listdir()
    print("file_names=", file_names)
    for file in file_names:
        print("")
        print("XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX")
        print("file=",file)
        fileParse()      

    cont_info=addRowToFrame(cont_info,cont) # Make single row contribution table

    print("Samples\n",samp)
    print("Specimens\n",speci)
    print("Experiments\n",exper)
    print("Measurements\n",meas)
    
    saveData("contribution.txt","contribution",cont_info)
    saveData("samples.txt","samples",samp_info)
    saveData("specimens.txt","specimens",speci_info)
    saveData("experiments.txt","experiments",exper_info)
    saveData("measurements.txt","measurements",meas)

    now = datetime.now()
    now_str= now.isoformat()
    now_str=now_str.replace(":","_")
    sep="sep_12341234zxs"
    f_sep=open(sep,"w")
    f_sep.write(">>>>>>>>>>\n")
    f_sep.close()
    print("sep=",sep)
    command="cat contribution.txt "+sep+" samples.txt "+sep+" specimens.txt "+sep+" experiments.txt "+sep+" measurements.txt > KArAr_upload_file_"+now_str+".txt"
    os.system(command)
    command="rm contribution.txt samples.txt specimens.txt experiments.txt measurements.txt " + sep
    os.system(command)

    os.chdir("..")

print("end")    
