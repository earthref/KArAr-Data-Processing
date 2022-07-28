#!/usr/bin/env/python

"""
NAME
    osu_karar.py

DESCRIPTION

SYNTAX
    osu_karar.py [command line options]

OPTIONS
    -h  prints the help message and quits
    -ID DIRECTORY: directory for input files, default = current directory
    -WD DIRECTORY: directory for output files, default = current directory
    -f  FILE: the OSU Ar/Ar XML data file
        The file name flag may be ommited and just the file name used, if no other flags are present

    -cite CITATION: specify the citation, default = This study 
          Use "This study" unless you already have the DOI for the paper the dataset is associated 
          with

EXAMPLE
    Command line for the example dataset:
    osu_karar.py example.xml 
"""

import os
import sys
import csv
import pandas as pd
from datetime import datetime


def save_data(file_name,table_name,data_frame):
    file=open(file_name,"w")
    file.write("tab\t" + table_name + "\n")
    file.close()
    data_frame.to_csv(file_name,sep='\t',index=False,mode='a')

def getSteps(ageType):
    ageType=ageType+">"
    line = f.readline()
    steps=""
    while ageType not in line:
        parts=line.split('"')
        steps=steps+parts[1]+":"
        line = f.readline()
        print("line=",line)
    steps=steps[:-1]  # remove ending colon"
    return(steps)

def experParser(line):
    global cont
    global samp
    global speci
    global exper
    global meas_values
    global exper_num

    exper_num+=1
    print("Line in experParser:\n",line)
    splitline = line.split('" ')
    for value in splitline:
        print(value)
        if "experimentIdentifier=" in value:
            value=value.split('"')
            exper.update(experiment= [value[1]])
        elif "experimentType=" in value:
            value=value.split('"')
            exper.update(experiment_type= [value[1]])
        elif "sampleMaterial=" in value:
            value=value.split('"')
            samp.update(lithologies= [value[1]])
            print("Need to decide how to parse this into the samples and specimen tables. Put into sample.lithology for now") 
        elif "sampleMaterialType=" in value:
            value=value.split('"')
            speci.update(material= [value[1]])
        elif "mineralName=" in value:
            value=value.split('"')
            speci.update(mineral_name= [value[1]])
        elif "sampleTreatment=" in value:
            value=value.split('"')
            speci.update(treatment= [value[1]])
        elif "sampleWeight=" in value:
            value=value.split('"')
            speci.update(weight= [value[1]])
        elif "igsn=" in value:
            value=value.split('"')
            speci.update(igsn= [value[1]])
        elif "projectName=" in value:
            value=value.split('"')
            speci.update(project= [value[1]])
#        elif "extractionMethod=" in value:
#            value=value.split('"')
#            speci.update(extraction_method)= [value[1]])
        elif "massSpectrometer=" in value:
            value=value.split('"')
            meas_values.update(mass_spec= [value[1]])
        elif "laboratory=" in value:
            value=value.split('"')
            cont.update(laboratory= [value[1]])
        elif "instrumentName=" in value:
            value=value.split('"')
            meas_values.update(instrument_name= [value[1]])
        elif "acquisitionSoftware=" in value:
            value=value.split('"')
            if "software_packages" in exper.keys():
                exper.update(software_packages= [exper['software_packages'][0] + ":" + value[1]])
            else:
                exper.update(software_packages= [value[1]])
        elif "dataReductionSoftware=" in value:
            value=value.split('"')
            print(exper.keys())
            print(exper)
            print(exper['software_packages'])
            if "software_packages" in exper.keys():
                exper.update(software_packages= [exper['software_packages'][0] + ":" + value[1]])
            else:
                exper.update(software_packages= [value[1]])
        elif "sampleDescription=" in value:
            value=value.split('"')
            exper.update(description= [value[1]])
        else:
           print("Unknown value string in <Experiment>: ",value)
        line=f.readline()
    return()

def ageParser(f,line):
    global exper
   
#    row={"age_unit" : "Ma", "quality" : "g", "software_packages" : exper.get("software_packages"), "experiment" : exper.get("experiment"), "specimen" : speci.get("specimen")}
    splitline = line.split('" ')
    for phrase in splitline:
        print(phrase)
        phrase=phrase.split('="') 
        if "<Age" in phrase[0]:
            first=phrase[0].split(' ')
            print("first",first)
            key=first[-1]
            value=[phrase[1]]
        elif '">\n' in phrase[1]:
            key=phrase[0]
            second=phrase[1]
            value=[second[:-4]]
        else:
            key=phrase[0]
            value=[phrase[1]]
         
        model_key=exper_xml_karar[key]
        exper[model_key]=value
        print(key,value)
        
def measParser(f,line):
    global meas
   
    row={"age_unit" : "Ma", "quality" : "g", "software_packages" : exper.get("software_packages"), "experiment" : exper.get("experiment"), "specimen" : speci.get("specimen")}
    skip=False
    splitline = line.split('" ')
    for phrase in splitline:
        print(phrase)
        phrase=phrase.split('="') 
        if "<Measurement" in phrase[0]:
            first=phrase[0].split(' ')
            print("first",first)
            key=first[-1]
            value=[phrase[1]]
        elif 'measurementDateTime' in phrase[0]:
            key=phrase[0]
            split=phrase[1].split(':')
            value=split[0]+"-"+split[1]+"-"+split[2]+"T"+split[3]+":"+split[4]+":"+split[4]
        elif 'irradiationName' in phrase[0]:
            #not used in KArAr data model
            skip=True
        elif '"/>\n' in phrase[1]:
            key=phrase[0]
            second=phrase[1]
            value=[second[:-4]]
        else:
            key=phrase[0]
            value=[phrase[1]]
         
        print(key,value)
        if skip == False:
            model_key=meas_xml_karar[key]
            row[model_key]=value
        skip=False
        
#    print("row=",row)
    tmp_df=pd.DataFrame.from_dict(row)
    frames=[meas,tmp_df]
    meas=pd.concat(frames)
    
#    print("TEMP",tmp_df)    
    return ()

#     irradiationName in XML not used.
    
   
print("start")

if '-h' in sys.argv:
    help(__name__)
    sys.exit()
if '-ID' in sys.argv:
    ind = sys.argv.index('-ID')
    input_dir = sys.argv[ind+1]
if '-WD' in sys.argv:
    ind=sys.argv.index('-WD')
    output_dir = sys.argv[ind+1]
else:
    output_dir = './'
if '-f' in sys.argv:
    ind=sys.argv.index('-f')
    data_file = sys.argv[ind+1]
elif len(sys.argv) == 2:
    data_file = sys.argv[1]
else:
    print("You must specify the OSU XML data file name with the -f flag.")
    exit()

f=open(data_file,"r")
line = f.readline()
print(line)
if "<ArArModel " not in line:
    print("Unexpected data file format. Line:",line)
cont={}
site={}
samp={}
speci={}
exper={}
meas_values={}  # for storing values for measurement table found in other xml tags

samp_num=-1
exper_num=-1
meas_row=0

meas_xml_karar={"measurementNumber" : "measurement",  "measurementDateTime" : "timestamp",  "temperature" : "temp",  "temperatureUnit" : "temp_unit",  "isolationDuration" : "isolation_duration",  "fraction40ArRadiogenic" : "fraction_40_ar_radiogenic",  "fraction39ArPotassium" : "fraction_39_ar_k",  "measuredAge" : "age",  "measuredAgeSigma" : "age_one_sigma",  "measuredKCaRatio" : "k_ca_ratio",  "measuredKCaRatioSigma" : "k_ca_ratio_one_sigma",  "mdfValue" : "mdf_value",  "mdfValueSigma" : "mdf_value_one_sigma",  "mdfLawApplied" : "mdf_law_applied",  "mdf40Ar36ArStandardRatio" : "mdf_40_ar_36_standard_ratio",  "mdf40Ar36ArStandardRatioSigma" : "mdf_40_ar_36_ar_standard_ratio_one_sigma",  "intercept36Ar" : "intercept_36_ar",  "intercept36ArSigma" : "intercept_36_ar_one_sigma",  "intercept36ArRegressionType" : "intercept_36_ar_regression_type",  "intercept37Ar" : "intercept_37_ar",  "intercept37ArSigma" : "intercept_37_ar_one_sigma",  "intercept37ArRegressionType" : "intercept_37_ar_regression_type",  "intercept38Ar" : "intercept_38_ar",  "intercept38ArSigma" : "intercept_38_ar_one_sigma",  "intercept38ArRegressionType" : "intercept_38_ar_regression_type",  "intercept39Ar" : "intercept_39_ar",  "intercept39ArSigma" : "intercept_39_ar_sigma",  "intercept39ArRegressionType" : "intercept_39_ar_regression_type",  "intercept40Ar" : "intercept_40_ar",  "intercept40ArSigma" : "intercept_40_ar_sigma",  "intercept40ArRegressionType" : "intercept_40_ar_regression_type",  "blank36Ar" : "blank_36_ar",  "blank36ArSigma" : "blank_36_ar_one_sigma",  "blank37Ar" : "blank_37_ar",  "blank37ArSigma" : "blank_37_ar_one_sigma",  "blank38Ar" : "blank_38_ar",  "blank38ArSigma" : "blank_38_ar_one_sigma",  "blank39Ar" : "blank_39_ar",  "blank39ArSigma" : "blank_39_ar_one_sigma",  "blank40Ar" : "blank_40_ar",  "blank40ArSigma" : "blank_40_ar_one_sigma",  "correctedTotal40Ar39ArRatio" : "corrected_total_40_ar_39_ar_ratio",  "correctedTotal40Ar39ArRatioSigma" : "corrected_total_40_ar_39_ar_ratio_one_sigma",  "correctedTotal37Ar39ArRatio" : "corrected_total_37_ar_39_ar_ratio",  "correctedTotal37Ar39ArRatioSigma" : "corrected_total_37_ar_39_ar_ratio_one_sigma",  "correctedTotal36Ar39ArRatio" : "corrected_total_36_ar_39_ar_ratio",  "correctedTotal36Ar39ArRatioSigma" : "corrected_total_36_ar_39_ar_ratio_one_sigma",  "corrected40ArRad39ArKRatio" : "corrected_40_ar_rad_39_ar_k_ratio",  "corrected40ArRad39ArKRatioSigma" : "corrected_40_ar_rad_39_ar_k_ratio_one_sigma",  "corrrected39ArK36ArAtmRatio" : "corrrected_39_ar_k_36_ar_atm_ratio",  "corrrected39ArK36ArAtmRatioSigma" : "corrrected_39_ar_k_36_ar_atm_ratio_one_sigma",  "corrrected40ArRadAtm36ArAtmRatio" : "corrrected_40_ar_rad_atm_36_ar_atm_ratio",  "corrrected40ArRadAtm36ArAtmRatioSigma" : "corrected_40_ar_rad_atm_36_ar_atm_ratio_one_sigma",  "corrrected39ArK40ArRadAtmRatio" : "corrected_39_ar_k_40_ar_rad_atm_ratio",  "corrrected39ArK40ArRadAtmRatioSigma" : "corrected_39_ar_k_40_ar_rad_atm_ratio_one_sigma",  "corrrected36ArAtm40ArRadAtmRatio" : "corrected_36_ar_atm_40_ar_rad_atm_ratio",  "corrrected36ArAtm40ArRadAtmRatioSigma" : "corrected_36_ar_atm_40_ar_rad_atm_ratio_one_sigma",  "corrCoefficient4036over3936" : "corr_coefficient_40_36_over_39_36",  "corrCoefficient3640over3940" : "corr_coefficient_36_40_over_39_40",  "corrected36ArAtmospheric" : "corrected_36_ar_atmospheric",  "corrected36ArAtmosphericSigma" : "corrected_36_ar_atmospheric_one_sigma",  "corrected36ArCosmogenic" : "corrected_36_ar_cosmogenic",  "corrected36ArCosmogenicSigma" : "corrected_36_ar_cosmogenic_one_sigma",  "corrected36ArCalcium" : "corrected_36_ar_calcium",  "corrected36ArCalciumSigma" : "corrected_36_ar_calcium_sigma",  "corrected36ArChlorine" : "corrected_36_ar_chlorine",  "corrected36ArChlorineSigma" : "corrected_36_ar_chlorine_one_sigma",  "corrected37ArCalcium" : "corrected_37_ar_calcium",  "corrected37ArCalciumSigma" : "corrected_37_ar_calcium_one_sigma",  "corrected38ArAtmospheric" : "corrected_38_ar_atmospheric",  "corrected38ArAtmosphericSigma" : "corrected_38_ar_atmospheric_one_sigma",  "corrected38ArCosmogenic" : "corrected_38_ar_cosmogenic",  "corrected38ArCosmogenicSigma" : "corrected_38_ar_cosmogenic_one_sigma",  "corrected38ArPotassium" : "corrected_38_ar_potassium",  "corrected38ArPotassiumSigma" : "corrected_38_ar_potassium_one_sigma",  "corrected38ArCalcium" : "corrected_38_ar_calcium",  "corrected38ArCalciumSigma" : "corrected_38_ar_calcium_one_sigma",  "corrected38ArChlorine" : "corrected_38_ar_chlorine",  "corrected38ArChlorineSigma" : "corrected_38_ar_chlorine_one_sigma",  "corrected39ArPotassium" : "corrected_39_ar_potassium",  "corrected39ArPotassiumSigma" : "corrected_39_ar_potassium_one_sigma",  "corrected39ArCalcium" : "corrected_39_ar_calcium",  "corrected39ArCalciumSigma" : "corrected_39_ar_calcium_one_sigma",  "corrected40ArRadiogenic" : "corrected_40_ar_radiogenic",  "corrected40ArRadiogenicSigma" : "corrected_40_ar_radiogenic_one_sigma",  "corrected40ArAtmospheric" : "corrected_40_ar_atmospheric",  "corrected40ArAtmosphericSigma" : "corrected_40_ar_atmospheric_one_sigma",  "corrected40ArCosmogenic" : "corrected_40_ar_cosmogenic",  "corrected40ArCosmogenicSigma" : "corrected_40_ar_cosmogenic_one_sigma",  "corrected40ArPotassium" : "corrected_40_ar_potassium",  "corrected40ArPotassiumSigma" : "corrected_40_ar_potassium_one_sigma"}

meas_columns=[]
for key in meas_xml_karar.keys():
    meas_columns.append(meas_xml_karar.get(key))

meas=pd.DataFrame(columns=meas_columns)
print("meas=",meas)

exper_xml_karar= {"weightedPlateau40Ar39ArRatio" : "weighted_plateau_40ar_39ar_ratio", "weightedPlateau40Ar39ArRatioSigma" : "weighted_plateau_40ar_39ar_ratio_sigma", "weightedPlateauAge" : "weighted_plateau_age", "weightedPlateauAgeSigma" : "weighted_plateau_age_sigma", "weightedPlateauAgeSigmaInternal" : "weighted_plateau_age_sigma_internal", "weightedPlateauAgeSigmaExternal" : "weighted_plateau_age_sigma_external", "weightedPlateauKCaRatio" : "weighted_plateau_k_ca_ratio", "weightedPlateauKCaRatioSigma" : "weighted_plateau_k_ca_ratio_sigma", "weightedPlateauMSWD" : "weighted_plateau_mswd", "weightedPlateauErrorMagnification" : "weighted_plateau_error_magnification", "weightedPlateauWidth" : "weighted_plateau_width", "weightedPlateauN" : "weighted_plateau_n", "totalGasFusion40Ar39ArRatio" : "total_gas_fusion_40ar_39ar_ratio", "totalGasFusion40Ar39ArRatioSigma" : "total_gas_fusion_40ar_39ar_ratio_sigma", "totalGasFusionAge" : "total_gas_fusion_age", "totalGasFusionAgeSigma" : "total_gas_fusion_age_sigma", "totalGasFusionAgeSigmaInternal" : "total_gas_fusion_age_sigma_internal", "totalGasFusionAgeSigmaExternal" : "total_gas_fusion_age_sigma_external", "totalGasFusionKCaRatio" : "total_gas_fusion_k_ca_ratio", "totalGasFusionKCaRatioSigma" : "total_gas_fusion_k_ca_ratio_sigma", "totalGasFusionN" : "total_gas_fusion_n", "normalIsochron40Ar39ArRatio" : "normal_isochron_40ar_39ar_ratio", "normalIsochron40Ar39ArRatioSigma" : "normal_isochron_40ar_39ar_ratio_sigma", "normalIsochronAge" : "normal_isochron_age", "normalIsochronAgeSigma" : "normal_isochron_age_sigma", "normalIsochronAgeSigmaInternal" : "normal_isochron_age_sigma_internal", "normalIsochronAgeSigmaExternal" : "normal_isochron_age_sigma_external", "normalIsochron40Ar36ArRatio" : "normal_isochron_40ar_36ar_ratio", "normalIsochron40Ar36ArRatioSigma" : "normal_isochron_40ar_36ar_ratio_sigma", "normalIsochronMSWD" : "normal_isochron_mswd", "normalIsochronErrorMagnification" : "normal_isochron_error_magnification", "normalIsochronConvergence" : "normal_isochron_convergence", "normalIsochronIterations" : "normal_isochron_iterations", "normalIsochronN" : "normal_isochron_n", "inverseIsochron40Ar39ArRatio" : "inverse_isochron_40ar_39ar_ratio", "inverseIsochron40Ar39ArRatioSigma" : "inverse_isochron_40ar_39ar_ratio_sigma", "inverseIsochronAge" : "inverse_isochron_age", "inverseIsochronAgeSigma" : "inverse_isochron_age_sigma", "inverseIsochronAgeSigmaInternal" : "inverse_isochron_age_sigma_internal", "inverseIsochronAgeSigmaExternal" : "inverse_isochron_age_sigma_external", "inverseIsochron40Ar36ArRatio" : "inverse_isochron_40ar_36ar_ratio", "inverseIsochron40Ar36ArRatioSigma" : "inverse_isochron_40ar_36ar_ratio_sigma", "inverseIsochronMSWD" : "inverse_isochron_mswd", "inverseIsochronErrorMagnification" : "inverse_isochron_error_magnification", "inverseIsochronConvergence" : "inverse_isochron_convergence", "inverseIsochronIterations" : "inverse_isochron_iterations", "inverseIsochronN" : "inverse_isochron_n"}

while "</ArArModel>" not in line: 
    line = f.readline()
    if "<Sample " not in line:
        print("Unexpected data file format. Sample block expected.\nLine read:\n",line)
        sys.exit()
    while "</Sample>" not in line: 
        samp_num+=1
        splitline = line.split('" ')
        for value in splitline:
            print(value)
            if "sampleID=" in value:
                value=value.split('"')
                site.update(site = [value[1]])
                samp.update(sample = [value[1]])
                speci.update(specimen = [value[1]])
            elif "igsn=" in value:
                value=value.split('"')
                samp.update(igsn = [value[1]])
            elif "longitude=" in value:
                value=value.split('"')
                site.update(longitude = [value[1]])
                samp.update(longitude = [value[1]])
            elif "latitude=" in value:
                value=value.split('"')
                site.update(latitude = [value[1]])
                samp.update(latitude = [value[1]])
            elif "analystName=" in value:
                value=value.split('"')
                samp.update(analysts = [value[1]])
            else:
                continue
                # print("Unknown value string in <Sample>: ",value)

        line = f.readline()
        if "<PreferredAge " not in line:
            print("Unexpected data file format. PreferredAge block expected.\nLine read:\n",line)
            sys.exit()
        while "</PreferredAge>" not in line: 
            splitline = line.split('" ')
            for value in splitline:
                print(value)
                if "preferredAge=" in value:
                    value=value.split('"')
                    site.update(age = [value[1]])
                    samp.update(age = [value[1]])
                    speci.update(age = [value[1]])
                    site.update(age_unit = "Ma") 
                    samp.update(age_unit = "Ma") 
                    speci.update(age_unit = "Ma") 
                elif "preferredAgeSigma=" in value:
                    value=value.split('"')
                    site.update(age_one_sigma_stderr= [value[1]])
## Why perferredAgeSigma not equal to either the internal sigma or external sigma
## do we need to add columns for internal and external sigma on the site age? 
                    # samp.update(age_one_sigma= [value[1]])
                    # speci.update(age_one_sigma= [value[1]])
#                elif "preferredAgeSigmaInternal=" in value:
# Skipping for now
#                    value=value.split('"')
#                    site.update(age_one_sigma_internal= [value[1]])
#                elif "preferredAgeSigmaExternal=" in value:
# Skipping for now
#                    value=value.split('"')
#                    site.update(age_one_sigma_external= [value[1]])
                elif "preferredAgeType=" in value:
                    value=value.split('"')
                    site.update(age_method= [value[1]])
                elif "preferredAgeClassification=" in value:
                    value=value.split('"')
                    site.update(age_type= [value[1]])
                elif "preferredAgeReference=" in value:
                    value=value.split('"')
                    doi=value[1].split("doi: ")
                    doi=doi[-1]
                    print("doi=",doi)
                    site.update(citations= [doi])
                elif "preferredAgeDescription=" in value:
                    value=value.split('"')
                    site.update(age_description= [value[1]])
                else:
                    print("Unknown value string in <PreferredAge>: ",value)
            line = f.readline()
            if "<ExperimentsIncluded>" not in line:
                print("Unexpected data file format. ExperimentsIncluded block expected.\nLine read:\n",line)
                sys.exit()
            line = f.readline()
            while "</ExperimentsIncluded>" not in line: 
                if "<Experiment " not in line:
                    print("Unexpected data file format. Experiment block expected.\nLine read:\n",line)
                    sys.exit()
                splitline = line.split('"')
                if "experimentIdentifier" in splitline[0]:
                    if "experiments" in site.keys():
                        site.update(experiments= [site['experiments'][0] + ":" + splitline[1]])
                    else:
                        site.update(experiments= [splitline[1]])
                else:
                    print("Unknown string in <Experiment>: ",splitline)
                line = f.readline() # at ExperimentsIncluded level
            line = f.readline()   # at PreferredAge level

        line = f.readline()
        if "<Parameters " not in line:
            print("Unexpected data file format. Parameters block expected.\nLine read:\n",line)
            sys.exit()
        while "</Parameters>" not in line: 
            splitline = line.split('" ')
            print(line)
            for value in splitline:
                print(value)
                if "standardName=" in value:
                    value=value.split('"')
                    speci.update(stnd_name = [value[1]])
                elif "standardReference=" in value:
                    value=value.split('"')
                    doi=value[1].split("doi: ")
                    doi=doi[-1]
                    print("doi=",doi)
                    speci.update(stnd_ref = [doi])
                elif "standardMaterial=" in value:
                    value=value.split('"')
                    speci.update(stnd_material= [value[1]])
                elif "standardAge=" in value:
                    value=value.split('"')
                    speci.update(stnd_age= [value[1]])
                    speci.update(stnd_age_unit= "Ma")
                    print("Check OSU always use Ma")
                elif "standardAgeSigma=" in value:
                    value=value.split('"')
                    speci.update(stnd_age_one_sigma= [value[1]])
                    print("Need to check what sigma OSU uses")
                elif "decayConstant40ArTotal=" in value:
                    value=value.split('"')
                    speci.update(stnd_decay_con_40_ar_tot= [value[1]])
                elif "decayConstant40ArTotalSigma=" in value:
                    value=value.split('"')
                    speci.update(stnd_decay_con_40_ar_tot_one_sigma= [value[1]])
                    print("Need to check what sigma OSU uses")
                elif "decayConstant40ArBeta=" in value:
                    value=value.split('"')
                    speci.update(stnd_decay_con_40_ar_beta= [value[1]])
                elif "decayConstant40ArBetaSigma=" in value:
                    value=value.split('"')
                    speci.update(stnd_decay_con_40_ar_beta_one_sigma= [value[1]])
                    print("Need to check what sigma OSU uses")
                elif "decayConstant40ArElectron=" in value:
                    value=value.split('"')
                    speci.update(stnd_decay_con_40_ar_elect= [value[1]])
                elif "decayConstant40ArElectronSigma=" in value:
                    value=value.split('"')
                    speci.update(stnd_decay_con_40_ar_elect_one_sigma= [value[1]])
                    print("Need to check what sigma OSU uses")
                elif "jValue=" in value:
                    value=value.split('"')
                    speci.update(j_value= [value[1]])
                elif "jValueSigma=" in value:
                    value=value.split('"')
                    speci.update(j_value_one_sigma= [value[1]])
                    print("Need to check what sigma OSU uses")
                else:
                    print("Unknown value string in <Parameters>: ",value)
            line = f.readline()
            print(line)
            if "<Experiment " not in line:
                print("Unexpected data file format. Experiment block expected.\nLine read:\n",line)
                sys.exit()
            else:
                experParser(line)

            line = f.readline()
            while "<Measurement " in line:
                measParser(f,line)
                line = f.readline()

            line = f.readline()
            
            ageParser(f,line)  # put the Age paramater info into the experiments table
            
            line = f.readline()  # read "<StepsInAgePlateau>" line
            steps=getSteps("AgePlateau")
            exper.update(weighted_plateau_steps= steps)
            print("stepsageplateau=",steps)

            line = f.readline()  # read "<StepsInTotalGasFusion>" line
            steps=getSteps("TotalGasFusion")
            exper.update(total_gas_fusion_steps= steps)
            print("stepsfusion=",steps)

            line = f.readline()  # read "<StepsInNormalIsochron>" line
            steps=getSteps("NormalIsochron")
            exper.update(normal_isochron_steps= steps)
            print("stepsnormal=",steps)

            line = f.readline()  # read "<StepsInInverseIsochron>" line
            steps=getSteps("InverseIsochron")
            exper.update(inverse_isochron_steps= steps)
            print("stepsinverse=",steps)

            line = f.readline() #read "</Age>" line

            line = f.readline() #at Parameters level
        line = f.readline() #at Sample level
    line = f.readline() #at ArArModel level
print("Contribution\n",cont)
print("Sites\n",site)
print("Samples\n",samp)
print("Specimens\n",speci)
print("Experiments\n",exper)
print("Experiments\n",meas)

cont_info = pd.DataFrame(data=cont)
site_info = pd.DataFrame(data=site)
samp_info = pd.DataFrame(data=samp)
speci_info = pd.DataFrame(data=speci)
exper_info = pd.DataFrame(data=exper)

save_data("contribution.txt","contribution",cont_info)
save_data("sites.txt","sites",site_info)
save_data("samples.txt","samples",samp_info)
save_data("specimens.txt","specimens",speci_info)
save_data("experiments.txt","experiments",exper_info)
save_data("measurements.txt","measurements",meas)

now = datetime.now()
now_str= now.isoformat()
now_str=now_str.replace(":","_")
sep="sep_12341234zxs"
f_sep=open(sep,"w")
f_sep.write(">>>>>>>>>>\n")
f_sep.close()
print("sep=",sep)
command="cat sites.txt "+sep+" samples.txt "+sep+" specimens.txt "+sep+" experiments.txt "+sep+" measurements.txt > KArAr_upload_file_"+now_str+".txt"
print("command=",command)
os.system(command)
command="rm contribution.txt sites.txt samples.txt specimens.txt experiments.txt measurements.txt " + sep
os.system(command)

print("end")    

